from pathlib import Path
from db import get_connection
from flask import Flask, abort, jsonify, render_template, send_from_directory
from database.members import *
from database.events import *
from database.officers import *
from database.routesetters import *

ROOT = Path(__file__).resolve().parent
app = Flask(__name__, static_folder=None)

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
