from pathlib import Path

from flask import Flask, jsonify, send_from_directory

ROOT = Path(__file__).resolve().parent
app = Flask(__name__, static_folder=None)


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
    return send_from_directory(ROOT / "templates", filename)


@app.get("/static/<path:filename>")
def static_files(filename):
    return send_from_directory(ROOT / "static", filename)


if __name__ == "__main__":
    app.run(port=8000)
