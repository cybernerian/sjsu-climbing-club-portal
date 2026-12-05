from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from src.clerk_auth import clerk_identity
from flask import Flask, Response, abort, jsonify, render_template, request, send_from_directory
from flask.json.provider import DefaultJSONProvider
from src.queries.accounts import ensure_member
from src.queries.ascents import add_ascent, delete_ascent, get_all_ascents, update_ascent
from src.queries.climbs import CLIMB_COLORS, add_climb, delete_climb, ensure_color_column, get_all_climbs, update_climb
from src.queries.events import add_event, delete_event, get_all_events, update_event
from src.queries.images import ensure_image_columns, image_url_for, remove_image, row_exists, store_image
from src.queries.members import (
    add_member,
    delete_member,
    get_all_members,
    search_members_by_name,
    update_member,
)
from src.queries.officers import add_officer, delete_officer, get_all_officers, update_officer
from src.queries.routesetters import (
    add_routesetter,
    delete_routesetter,
    get_all_routesetters,
    update_routesetter,
)
from mysql.connector import DataError, IntegrityError, errorcode


class IsoDateJSONProvider(DefaultJSONProvider):
    """Sends dates as ISO 8601 (2026-10-20), which date inputs and JavaScript read directly."""

    @staticmethod
    def default(value: object) -> object:
        """Convert a value the standard JSON encoder can't handle.

        Flask's default turns dates into HTTP-date text like
        "Tue, 20 Oct 2026 00:00:00 GMT"; this keeps them as ISO 8601.
        """
        if isinstance(value, datetime):
            return value.isoformat(timespec="minutes")
        if isinstance(value, date):
            return value.isoformat()
        if isinstance(value, Decimal):
            return format(value, "f")
        return DefaultJSONProvider.default(value)


ROOT = Path(__file__).resolve().parent
app = Flask(__name__, static_folder=None)
app.json = IsoDateJSONProvider(app)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
ensure_image_columns()
ensure_color_column()

CLIMB_FIELDS: tuple[str, ...] = (
    "name",
    "grade",
    "begin_date",
    "end_date",
    "x_position",
    "y_position",
    "color",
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


MEMBER_FIELDS: tuple[str, ...] = (
    "sjsu_id",
    "discord_name",
    "school_year",
    "first_name",
    "last_name",
    "email",
    "join_date",
)
EVENT_FIELDS: tuple[str, ...] = (
    "event_name",
    "event_date",
    "location",
    "description",
    "price",
)
OFFICER_FIELDS: tuple[str, ...] = ("member_id", "position")
ROUTESETTER_FIELDS: tuple[str, ...] = ("member_id", "routesetting_name")
# Must match the Officers.position ENUM in db/create_schema.sql. The live database isn't in strict mode,
# so it would silently store any other value as an empty string.
OFFICER_POSITIONS: frozenset[str] = frozenset({
    "President",
    "Vice President",
    "Treasurer",
    "Events Team",
    "Marketing Team",
})
SCHOOL_YEARS: frozenset[str] = frozenset({
    "Freshman",
    "Sophomore",
    "Junior",
    "Senior",
    "Graduate",
    "Other",
})


def session_token() -> str:
    """Return the Clerk session token sent by the browser.

    Same-origin pages also carry it in the __session cookie. The Authorization
    header is the copy the page script attaches when that cookie is missing.
    """
    header = request.headers.get("Authorization", "")
    if header.startswith("Bearer "):
        token = header.removeprefix("Bearer ").strip()
        if token:
            return token
    return request.cookies.get("__session", "")


def reported_profile() -> dict[str, str]:
    """Name and email the browser read from the signed-in Clerk user.

    Every request sends these as X-Clerk-* headers along with the session token.
    They are never read from the JSON body, because club forms send the email
    of the member being saved there, which would be mistaken for the user's.
    """
    headers = {
        "userId": "X-Clerk-User-Id",
        "email": "X-Clerk-Email",
        "firstName": "X-Clerk-First-Name",
        "lastName": "X-Clerk-Last-Name",
    }
    return {field: request.headers.get(header, "").strip() for field, header in headers.items()}


def current_account() -> dict[str, object] | None:
    """Match the signed-in Clerk user to a member, creating that member on first sign-in.

    Officer and routesetter permissions still come from those tables. Until the
    Officers table has anyone, a signed-in member can open club management
    so the first officer can be assigned.
    """
    token = session_token()
    identity = clerk_identity(token)
    if identity is None:
        return None

    reported = reported_profile()
    same_user = reported["userId"] == identity["user_id"]
    email = identity["email"] or (reported["email"] if same_user else "")
    if "@" not in email:
        return None

    first_name = reported["firstName"] if same_user else ""
    last_name = reported["lastName"] if same_user else ""
    account = ensure_member(email, first_name, last_name)
    if account is None:
        return None

    is_officer = bool(account["is_officer"]) or account["officer_count"] == 0
    return {
        "signed_in": True,
        "email": account["email"],
        "member_id": account["member_id"],
        "first_name": account["first_name"],
        "last_name": account["last_name"],
        "is_officer": is_officer,
        "is_routesetter": bool(account["is_routesetter"]),
    }


def account_response(account: dict[str, object] | None) -> Response:
    """The shape the header and club page read."""
    if account is None:
        return jsonify(
            signedIn=False,
            email=None,
            memberId=None,
            name=None,
            isOfficer=False,
            isRoutesetter=False,
        )
    name = None
    if account["first_name"] and account["last_name"]:
        name = f"{account['first_name']} {account['last_name']}"
    return jsonify(
        signedIn=True,
        email=account["email"],
        memberId=account["member_id"],
        name=name,
        isOfficer=account["is_officer"],
        isRoutesetter=account["is_routesetter"],
    )


def require_role(role: str) -> dict[str, object]:
    """Stop the request unless the signed-in member has this permission."""
    account = current_account()
    if account is None or not account["signed_in"]:
        abort(error_response("Sign in to continue.", 401))
    if not account[role]:
        message = "Officer access is required." if role == "is_officer" else "Routesetter access is required."
        abort(error_response(message, 403))
    return account


def blank_to_none(value: object) -> object:
    """Store an empty optional field as NULL so unique columns allow more than one."""
    if isinstance(value, str) and value.strip() == "":
        return None
    return value


def integrity_message(error: IntegrityError | DataError) -> str:
    """Turn a constraint failure into a sentence the form can show."""
    if error.errno == errorcode.ER_DUP_ENTRY:
        return "That email, SJSU ID, or Discord name is already in use."
    if error.errno == errorcode.ER_NO_REFERENCED_ROW_2:
        return "That member does not exist."
    if error.errno in (errorcode.ER_WARN_DATA_OUT_OF_RANGE, errorcode.ER_DATA_OUT_OF_RANGE):
        return "Price must be from $0.00 to $9.99."
    return "Could not save that change."


@app.get("/api/account")
@app.post("/api/account")
def account_status():
    """Who is signed in, which member that login belongs to, and their roles.

    The first sign-in creates the member. Later sign-ins use that same record.
    """
    return account_response(current_account())


@app.get("/api/officer")
def officer_status():
    account = current_account()
    return jsonify(isOfficer=bool(account and account["is_officer"]))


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
    require_role("is_routesetter")
    fields = read_json_fields(CLIMB_FIELDS)
    if fields["color"] not in CLIMB_COLORS:
        return error_response("Choose a hold color.", 400)
    try:
        climb_id = add_climb(**fields)
    except ValueError as error:
        return error_response(str(error), 400)

    return jsonify(climb_id=climb_id), 201


@app.put("/api/climbs/<int:climb_id>")
def edit_climb(climb_id: int) -> Response:
    """Replace a climb's fields and routesetters with the JSON body."""
    require_role("is_routesetter")
    fields = read_json_fields(CLIMB_FIELDS)
    if not fields["color"]:
        fields["color"] = "#3cbe55"
    if fields["color"] not in CLIMB_COLORS:
        return error_response("Choose a hold color.", 400)
    try:
        update_climb(climb_id, **fields)
    except ValueError as error:
        return error_response(str(error), 400)

    return jsonify(climb_id=climb_id)


@app.delete("/api/climbs/<int:climb_id>")
def remove_climb(climb_id: int) -> Response | tuple[str, int]:
    """Delete a climb; its logged ascents are deleted with it."""
    require_role("is_routesetter")
    if delete_climb(climb_id) == 0:
        return error_response("Climb does not exist.", 404)
    return "", 204


@app.get("/api/routesetters")
def list_routesetters() -> Response:
    """List routesetters for the climb form and home page, without member emails."""
    routesetters = [
        {
            "routesetter_id": routesetter["routesetter_id"],
            "name": routesetter["routesetting_name"],
            "image_url": image_url_for(
                "routesetters",
                routesetter["routesetter_id"],
                routesetter.get("image_path"),
            ),
        }
        for routesetter in get_all_routesetters()
    ]
    return jsonify(routesetters)


@app.get("/api/events")
def list_events() -> Response:
    """List events for the home page."""
    events = [
        with_image_url(event, "events", "event_id")
        for event in get_all_events()
    ]
    return jsonify(events)


@app.get("/api/officers")
def list_officers() -> Response:
    """List officers for the home page, without member emails."""
    officers = []
    for officer in get_all_officers():
        record = with_image_url(officer, "officers", "officer_id")
        record.pop("email", None)
        record.pop("member_id", None)
        officers.append(record)
    return jsonify(officers)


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


def with_image_url(row: dict, kind: str, id_field: str) -> dict:
    """Replace the stored path with the public photo URL."""
    record = {key: value for key, value in row.items() if key != "image_path"}
    record["image_url"] = image_url_for(kind, row[id_field], row.get("image_path"))
    return record


def save_club_image(kind: str, row_id: int) -> Response:
    """Store the uploaded photo for one club record."""
    require_role("is_officer")
    uploaded = request.files.get("image")
    if uploaded is None or not uploaded.filename:
        return error_response("Choose an image to upload.", 400)
    if not row_exists(kind, row_id):
        return error_response("That record does not exist.", 404)
    try:
        image_url = store_image(kind, row_id, uploaded.read())
    except ValueError as error:
        return error_response(str(error), 400)
    return jsonify(image_url=image_url)


def saved_or_missing(rowcount: int, message: str) -> Response | None:
    """404 when an update or delete did not match a row."""
    if rowcount == 0:
        return error_response(message, 404)
    return None


@app.get("/api/club/members")
def list_club_members() -> Response:
    """Full member records for the club page. Names-only stays on /api/members.

    With ?search=text, only members whose full name contains that text.
    """
    require_role("is_officer")
    search_text = request.args.get("search", "").strip()
    if search_text:
        return jsonify(search_members_by_name(search_text))
    return jsonify(get_all_members())


@app.post("/api/club/members")
def create_member() -> Response | tuple[Response, int]:
    """Add a member. Their email is what a later Clerk login matches."""
    require_role("is_officer")
    fields = read_json_fields(MEMBER_FIELDS)
    if fields["school_year"] not in SCHOOL_YEARS:
        return error_response("Choose a school year from the list.", 400)
    fields["discord_name"] = blank_to_none(fields["discord_name"])
    try:
        member_id = add_member(**fields)
    except (IntegrityError, DataError) as error:
        return error_response(integrity_message(error), 409)
    return jsonify(member_id=member_id), 201


@app.put("/api/club/members/<int:member_id>")
def edit_member(member_id: int) -> Response:
    """Replace a member's record, including the email their login matches."""
    require_role("is_officer")
    fields = read_json_fields(MEMBER_FIELDS)
    if fields["school_year"] not in SCHOOL_YEARS:
        return error_response("Choose a school year from the list.", 400)
    fields["discord_name"] = blank_to_none(fields["discord_name"])
    try:
        rowcount = update_member(member_id, **fields)
    except (IntegrityError, DataError) as error:
        return error_response(integrity_message(error), 409)
    missing = saved_or_missing(rowcount, "Member does not exist.")
    if missing:
        return missing
    return jsonify(member_id=member_id)


@app.delete("/api/club/members/<int:member_id>")
def remove_member(member_id: int) -> Response | tuple[str, int]:
    """Delete a member. Their ascents, officer role, and routesetter role go with them."""
    require_role("is_officer")
    if delete_member(member_id) == 0:
        return error_response("Member does not exist.", 404)
    return "", 204


@app.get("/api/club/events")
def list_club_events() -> Response:
    require_role("is_officer")
    return jsonify([with_image_url(event, "events", "event_id") for event in get_all_events()])


@app.post("/api/club/events")
def create_event() -> Response | tuple[Response, int]:
    require_role("is_officer")
    try:
        event_id = add_event(**read_json_fields(EVENT_FIELDS))
    except (IntegrityError, DataError) as error:
        return error_response(integrity_message(error), 400)
    return jsonify(event_id=event_id), 201


@app.put("/api/club/events/<int:event_id>")
def edit_event(event_id: int) -> Response:
    require_role("is_officer")
    try:
        rowcount = update_event(event_id, **read_json_fields(EVENT_FIELDS))
    except (IntegrityError, DataError) as error:
        return error_response(integrity_message(error), 400)
    missing = saved_or_missing(rowcount, "Event does not exist.")
    if missing:
        return missing
    return jsonify(event_id=event_id)


@app.delete("/api/club/events/<int:event_id>")
def remove_event(event_id: int) -> Response | tuple[str, int]:
    require_role("is_officer")
    if delete_event(event_id) == 0:
        return error_response("Event does not exist.", 404)
    remove_image("events", event_id)
    return "", 204


@app.post("/api/club/events/<int:event_id>/image")
def upload_event_image(event_id: int) -> Response:
    return save_club_image("events", event_id)


@app.get("/api/club/officers")
def list_club_officers() -> Response:
    require_role("is_officer")
    return jsonify([with_image_url(officer, "officers", "officer_id") for officer in get_all_officers()])


@app.post("/api/club/officers")
def create_officer() -> Response | tuple[Response, int]:
    require_role("is_officer")
    fields = read_json_fields(OFFICER_FIELDS)
    if fields["position"] not in OFFICER_POSITIONS:
        return error_response("Choose a position from the list.", 400)
    try:
        officer_id = add_officer(**fields)
    except IntegrityError as error:
        return error_response(integrity_message(error), 400)
    return jsonify(officer_id=officer_id), 201


@app.put("/api/club/officers/<int:officer_id>")
def edit_officer(officer_id: int) -> Response:
    require_role("is_officer")
    fields = read_json_fields(OFFICER_FIELDS)
    if fields["position"] not in OFFICER_POSITIONS:
        return error_response("Choose a position from the list.", 400)
    try:
        rowcount = update_officer(officer_id, **fields)
    except IntegrityError as error:
        return error_response(integrity_message(error), 400)
    missing = saved_or_missing(rowcount, "Officer does not exist.")
    if missing:
        return missing
    return jsonify(officer_id=officer_id)


@app.delete("/api/club/officers/<int:officer_id>")
def remove_officer(officer_id: int) -> Response | tuple[str, int]:
    require_role("is_officer")
    if delete_officer(officer_id) == 0:
        return error_response("Officer does not exist.", 404)
    remove_image("officers", officer_id)
    return "", 204


@app.post("/api/club/officers/<int:officer_id>/image")
def upload_officer_image(officer_id: int) -> Response:
    return save_club_image("officers", officer_id)


@app.get("/api/club/routesetters")
def list_club_routesetters() -> Response:
    require_role("is_officer")
    return jsonify([
        with_image_url(routesetter, "routesetters", "routesetter_id")
        for routesetter in get_all_routesetters()
    ])


@app.post("/api/club/routesetters")
def create_routesetter() -> Response | tuple[Response, int]:
    require_role("is_officer")
    try:
        routesetter_id = add_routesetter(**read_json_fields(ROUTESETTER_FIELDS))
    except IntegrityError as error:
        return error_response(integrity_message(error), 400)
    return jsonify(routesetter_id=routesetter_id), 201


@app.put("/api/club/routesetters/<int:routesetter_id>")
def edit_routesetter(routesetter_id: int) -> Response:
    require_role("is_officer")
    try:
        rowcount = update_routesetter(routesetter_id, **read_json_fields(ROUTESETTER_FIELDS))
    except IntegrityError as error:
        return error_response(integrity_message(error), 400)
    missing = saved_or_missing(rowcount, "Routesetter does not exist.")
    if missing:
        return missing
    return jsonify(routesetter_id=routesetter_id)


@app.delete("/api/club/routesetters/<int:routesetter_id>")
def remove_routesetter(routesetter_id: int) -> Response | tuple[str, int]:
    require_role("is_officer")
    try:
        rowcount = delete_routesetter(routesetter_id)
    except ValueError as error:
        return error_response(str(error), 400)
    if rowcount == 0:
        return error_response("Routesetter does not exist.", 404)
    remove_image("routesetters", routesetter_id)
    return "", 204


@app.post("/api/club/routesetters/<int:routesetter_id>/image")
def upload_routesetter_image(routesetter_id: int) -> Response:
    return save_club_image("routesetters", routesetter_id)


@app.errorhandler(413)
def uploaded_file_too_large(_error: Exception) -> Response:
    return error_response("Image must be 5 MB or smaller.", 413)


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
