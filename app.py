from datetime import date
from pathlib import Path
from db import get_connection
from flask import Flask, Response, abort, jsonify, render_template, request, send_from_directory
from flask.json.provider import DefaultJSONProvider
from database.members import *
from database.events import *
from database.officers import *
from database.routesetters import *
from database.ascents import add_ascent, delete_ascent, get_all_ascents, update_ascent
from database.climbs import add_climb, delete_climb, get_all_climbs, update_climb
from database.members import get_all_members
from database.routesetters import get_all_routesetters
from mysql.connector import IntegrityError, errorcode


class IsoDateJSONProvider(DefaultJSONProvider):
    """Sends dates as ISO 8601 (2026-10-20), which date inputs and JavaScript read directly."""

    @staticmethod
    def default(value: object) -> object:
        """Convert a value the standard JSON encoder can't handle.

        Flask's default turns dates into HTTP-date text like
        "Tue, 20 Oct 2026 00:00:00 GMT"; this keeps them as ISO 8601.
        """
        if isinstance(value, date):
            return value.isoformat()
        return DefaultJSONProvider.default(value)


ROOT = Path(__file__).resolve().parent
app = Flask(__name__, static_folder=None)
app.json = IsoDateJSONProvider(app)

CLIMB_FIELDS: tuple[str, ...] = (
    "name",
    "grade",
    "begin_date",
    "end_date",
    "x_position",
    "y_position",
    "routesetter_ids",
)
ASCENT_FIELDS: tuple[str, ...] = ("member_id", "climb_id", "ascent_date", "ascent_grade")
ASCENT_EDIT_FIELDS: tuple[str, ...] = ("ascent_date", "ascent_grade")
# The community grade averages ascent grades, so they must be V<number>.
VALID_GRADES: frozenset[str] = frozenset(f"V{number}" for number in range(11))

PAGES = {
    "index.html",
    "ascents.html",
    "login.html",
    "club-management.html",
}


def is_officer(user_id=None):
    """Return whether this account can manage the club.

    Officer roles are not stored yet, so every account is treated as an officer.
    """
    return True


@app.get("/api/officer")
def officer_status():
    return jsonify(isOfficer=is_officer())


def error_response(message: str, status_code: int) -> Response:
    """Build the JSON error body the frontend shows to the user."""
    response = jsonify(error=message)
    response.status_code = status_code
    return response


def read_json_fields(field_names: tuple[str, ...]) -> dict[str, object]:
    """Return the named fields from the JSON request body.

    Stops the request with a 400 error listing any missing fields.
    """
    request_body = request.get_json()
    missing_fields = [field for field in field_names if field not in request_body]
    if missing_fields:
        abort(error_response(f"Missing fields: {', '.join(missing_fields)}.", 400))
    return {field: request_body[field] for field in field_names}


@app.get("/api/climbs")
def list_climbs() -> Response:
    """List every climb, including archived ones, newest first."""
    return jsonify(get_all_climbs())


@app.post("/api/climbs")
def create_climb() -> Response | tuple[Response, int]:
    """Add a climb from the JSON body and return its new ID."""
    try:
        climb_id = add_climb(**read_json_fields(CLIMB_FIELDS))
    except ValueError as error:
        return error_response(str(error), 400)

    return jsonify(climb_id=climb_id), 201


@app.put("/api/climbs/<int:climb_id>")
def edit_climb(climb_id: int) -> Response:
    """Replace a climb's fields and routesetters with the JSON body."""
    try:
        update_climb(climb_id, **read_json_fields(CLIMB_FIELDS))
    except ValueError as error:
        return error_response(str(error), 400)

    return jsonify(climb_id=climb_id)


@app.delete("/api/climbs/<int:climb_id>")
def remove_climb(climb_id: int) -> Response | tuple[str, int]:
    """Delete a climb; its logged ascents are deleted with it."""
    if delete_climb(climb_id) == 0:
        return error_response("Climb does not exist.", 404)
    return "", 204


@app.get("/api/routesetters")
def list_routesetters() -> Response:
    """List routesetters for the climb form, without member emails, since this route is public."""
    routesetters = [
        {
            "routesetter_id": routesetter["routesetter_id"],
            "name": f"{routesetter['first_name']} {routesetter['last_name']}",
        }
        for routesetter in get_all_routesetters()
    ]
    return jsonify(routesetters)


@app.get("/api/members")
def list_member_names() -> Response:
    """List members for the climber picker, with names only, since this route is public."""
    members = [
        {"member_id": member["member_id"], "name": f"{member['first_name']} {member['last_name']}"}
        for member in get_all_members()
    ]
    return jsonify(members)


@app.get("/api/ascents")
def list_ascents() -> Response:
    """List every logged ascent, newest first, with climber and climb names."""
    return jsonify(get_all_ascents())


@app.post("/api/ascents")
def log_ascent() -> Response | tuple[Response, int]:
    """Log an ascent from the JSON body."""
    ascent_fields = read_json_fields(ASCENT_FIELDS)
    if ascent_fields["ascent_grade"] not in VALID_GRADES:
        return error_response("Grade must be between V0 and V10.", 400)

    try:
        add_ascent(**ascent_fields)
    except IntegrityError as error:
        if error.errno == errorcode.ER_DUP_ENTRY:
            return error_response("This climber has already logged this climb.", 409)
        if error.errno == errorcode.ER_NO_REFERENCED_ROW_2:
            return error_response("That climber or climb does not exist.", 400)
        raise

    return jsonify(member_id=ascent_fields["member_id"], climb_id=ascent_fields["climb_id"]), 201


@app.put("/api/ascents/<int:member_id>/<int:climb_id>")
def edit_ascent(member_id: int, climb_id: int) -> Response:
    """Change an ascent's date and grade; its climber and climb identify it and can't change."""
    ascent_fields = read_json_fields(ASCENT_EDIT_FIELDS)
    if ascent_fields["ascent_grade"] not in VALID_GRADES:
        return error_response("Grade must be between V0 and V10.", 400)

    if update_ascent(member_id, climb_id, **ascent_fields) == 0:
        return error_response("Ascent does not exist.", 404)
    return jsonify(member_id=member_id, climb_id=climb_id)


@app.delete("/api/ascents/<int:member_id>/<int:climb_id>")
def remove_ascent(member_id: int, climb_id: int) -> Response | tuple[str, int]:
    """Delete one logged ascent."""
    if delete_ascent(member_id, climb_id) == 0:
        return error_response("Ascent does not exist.", 404)
    return "", 204


@app.get("/")
@app.get("/index.html")
def root_index():
    return send_from_directory(ROOT, "index.html")


@app.get("/templates/<path:filename>")
def templates(filename):
    if filename not in PAGES:
        abort(404)
    return render_template(filename)


@app.get("/static/<path:filename>")
def static_files(filename):
    return send_from_directory(ROOT / "static", filename)

if __name__ == "__main__":
    app.run(port=8000)
