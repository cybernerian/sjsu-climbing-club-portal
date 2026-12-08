"""Photos for events, officers, and routesetters.

The files live in static/uploads. When the database user is allowed to change
the tables, the same relative path is stored in image_path.
"""

from pathlib import Path

from mysql.connector import Error

from src.connection import get_connection

UPLOADS = Path(__file__).resolve().parents[2] / "static" / "uploads"
MAX_IMAGE_BYTES = 5 * 1024 * 1024
TABLES = {
    "events": ("Events", "event_id"),
    "officers": ("Officers", "officer_id"),
    "routesetters": ("Routesetters", "routesetter_id"),
}
# Duplicate column, or ALTER denied to the application user.
SKIPPED_ALTER = {1060, 1142}

_has_image_column: dict[str, bool] = {}


def image_column_sql(table: str, qualifier: str = "") -> str:
    """SQL for the photo path, or NULL when that table has no image column."""
    if _has_image_column.get(table):
        prefix = f"{qualifier}." if qualifier else ""
        return f"{prefix}image_path"
    return "NULL AS image_path"


def ensure_image_columns() -> None:
    """Add image_path where the database user is allowed to change the table."""
    connection = get_connection()
    cursor = connection.cursor()
    try:
        for table, _id_column in TABLES.values():
            try:
                cursor.execute(f"ALTER TABLE {table} ADD COLUMN image_path VARCHAR(255) NULL")
                connection.commit()
            except Error as error:
                if error.errno not in SKIPPED_ALTER:
                    raise
            cursor.execute(
                """
                SELECT COUNT(*)
                FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = DATABASE()
                    AND TABLE_NAME = %s
                    AND COLUMN_NAME = 'image_path'
                """,
                (table,),
            )
            _has_image_column[table] = cursor.fetchone()[0] > 0
    finally:
        cursor.close()
        connection.close()


def _extension(data: bytes) -> str | None:
    if data.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if data.startswith((b"GIF87a", b"GIF89a")):
        return ".gif"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return ".webp"
    return None


def row_exists(kind: str, row_id: int) -> bool:
    table, id_column = TABLES[kind]
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(f"SELECT 1 FROM {table} WHERE {id_column} = %s", (row_id,))
        return cursor.fetchone() is not None
    finally:
        cursor.close()
        connection.close()


def image_url_for(kind: str, row_id: int, image_path: str | None) -> str | None:
    """Public URL for a stored photo, or None when this row has no photo."""
    if image_path and image_path.startswith((f"uploads/{kind}/", "images/")):
        return f"/static/{image_path}"
    folder = UPLOADS / kind
    if not folder.is_dir():
        return None
    matches = sorted(folder.glob(f"{int(row_id)}.*"))
    if not matches:
        return None
    return f"/static/uploads/{kind}/{matches[0].name}"


def store_image(kind: str, row_id: int, data: bytes) -> str:
    """Save a photo for one row and return its public URL."""
    if len(data) > MAX_IMAGE_BYTES:
        raise ValueError("Image must be 5 MB or smaller.")
    extension = _extension(data)
    if extension is None:
        raise ValueError("Use a JPEG, PNG, WEBP, or GIF image.")

    folder = UPLOADS / kind
    folder.mkdir(parents=True, exist_ok=True)
    for old_file in folder.glob(f"{int(row_id)}.*"):
        old_file.unlink()
    filename = f"{int(row_id)}{extension}"
    (folder / filename).write_bytes(data)

    relative_path = f"uploads/{kind}/{filename}"
    table, id_column = TABLES[kind]
    if _has_image_column.get(table):
        connection = get_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(
                f"UPDATE {table} SET image_path = %s WHERE {id_column} = %s",
                (relative_path, row_id),
            )
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
            connection.close()
    return f"/static/{relative_path}"


def remove_image(kind: str, row_id: int) -> None:
    folder = UPLOADS / kind
    if not folder.is_dir():
        return
    for old_file in folder.glob(f"{int(row_id)}.*"):
        old_file.unlink()
