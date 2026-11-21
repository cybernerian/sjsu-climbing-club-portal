from datetime import date
from decimal import Decimal
from typing import Any, TypedDict, cast

from db import get_connection


def _validate_routesetters(cursor, routesetter_ids):
    """
    Confirm that every routesetter ID exists.
    A climb must have at least one routesetter.
    """

    if not routesetter_ids:
        raise ValueError("Every climb must have at least one routesetter.")

    # Remove duplicate IDs while preserving order
    routesetter_ids = list(dict.fromkeys(routesetter_ids))

    placeholders = ", ".join(["%s"] * len(routesetter_ids))

    cursor.execute(
        f"""
        SELECT routesetter_id
        FROM Routesetters
        WHERE routesetter_id IN ({placeholders})
        """,
        tuple(routesetter_ids)
    )

    existing_ids = {
        row["routesetter_id"]
        for row in cursor.fetchall()
    }

    missing_ids = set(routesetter_ids) - existing_ids

    if missing_ids:
        raise ValueError(
            f"Routesetter IDs do not exist: {missing_ids}"
        )

    return routesetter_ids

class ClimbSummary(TypedDict):
    """A climb with its routesetters and the ascents logged on it."""

    climb_id: int
    name: str | None
    grade: str | None
    begin_date: date | None
    end_date: date | None
    x_position: Decimal
    y_position: Decimal
    routesetter_ids: list[int]
    routesetter_names: str
    ascent_count: int
    community_grade: str | None


def get_all_climbs() -> list[ClimbSummary]:
    """Return every climb, newest first, with its routesetters and ascent stats.

    Returns:
        One summary per climb. `routesetter_names` is a comma-separated list
        of full names. `community_grade` is the average of the logged
        `V<number>` grades, rounded, or None when no one has logged an ascent.
    """
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                c.climb_id,
                c.name,
                c.grade,
                c.begin_date,
                c.end_date,
                c.x_position,
                c.y_position,
                GROUP_CONCAT(
                    DISTINCT CAST(rs.routesetter_id AS CHAR)
                ) AS routesetter_ids,
                GROUP_CONCAT(
                    DISTINCT CONCAT(
                        m.first_name,
                        ' ',
                        m.last_name
                    )
                    ORDER BY m.last_name, m.first_name
                    SEPARATOR ', '
                ) AS routesetter_names,
                COALESCE(ascent_stats.ascent_count, 0) AS ascent_count,
                ascent_stats.community_grade
            FROM Climbs c
            INNER JOIN RoutesetterSetsClimb rsc
                ON c.climb_id = rsc.climb_id
            INNER JOIN Routesetters rs
                ON rsc.routesetter_id = rs.routesetter_id
            INNER JOIN Members m
                ON rs.member_id = m.member_id
            LEFT JOIN (
                SELECT
                    climb_id,
                    COUNT(*) AS ascent_count,
                    CONCAT(
                        'V',
                        ROUND(AVG(CAST(SUBSTRING(ascent_grade, 2) AS UNSIGNED)))
                    ) AS community_grade
                FROM Ascents
                GROUP BY climb_id
            ) AS ascent_stats
                ON c.climb_id = ascent_stats.climb_id
            GROUP BY
                c.climb_id,
                c.name,
                c.grade,
                c.begin_date,
                c.end_date,
                c.x_position,
                c.y_position,
                ascent_stats.ascent_count,
                ascent_stats.community_grade
            ORDER BY c.begin_date DESC, c.name
        """)

        # Any: mysql-connector types dictionary rows as tuples or dicts of any column type.
        rows = cast(list[dict[str, Any]], cursor.fetchall())

        climbs: list[ClimbSummary] = []
        for row in rows:
            row["routesetter_ids"] = [
                int(routesetter_id)
                for routesetter_id in row["routesetter_ids"].split(",")
            ]
            climbs.append(cast(ClimbSummary, row))

        return climbs

    finally:
        cursor.close()
        connection.close()

def add_climb(
    name,
    grade,
    begin_date,
    end_date,
    x_position,
    y_position,
    routesetter_ids # List of routesetter IDs
):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        connection.start_transaction()

        routesetter_ids = _validate_routesetters(
            cursor,
            routesetter_ids
        )

        cursor.execute("""
            INSERT INTO Climbs
                (
                    name,
                    grade,
                    begin_date,
                    end_date,
                    x_position,
                    y_position
                )
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            name,
            grade,
            begin_date,
            end_date,
            x_position,
            y_position
        ))

        climb_id = cursor.lastrowid

        cursor.executemany("""
            INSERT INTO RoutesetterSetsClimb
                (routesetter_id, climb_id)
            VALUES (%s, %s)
        """, [
            (routesetter_id, climb_id)
            for routesetter_id in routesetter_ids
        ])

        connection.commit()

        return climb_id

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

def update_climb(
    climb_id,
    name,
    grade,
    begin_date,
    end_date,
    x_position,
    y_position,
    routesetter_ids
):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        connection.start_transaction()

        routesetter_ids = _validate_routesetters(
            cursor,
            routesetter_ids
        )

        cursor.execute("""
            UPDATE Climbs
            SET
                name = %s,
                grade = %s,
                begin_date = %s,
                end_date = %s,
                x_position = %s,
                y_position = %s
            WHERE climb_id = %s
        """, (
            name,
            grade,
            begin_date,
            end_date,
            x_position,
            y_position,
            climb_id
        ))

        if cursor.rowcount == 0:
            raise ValueError("Climb does not exist.")

        # Delete old routesetter climbs and add new ones
        cursor.execute("""
            DELETE FROM RoutesetterSetsClimb
            WHERE climb_id = %s
        """, (climb_id,))

        cursor.executemany("""
            INSERT INTO RoutesetterSetsClimb
                (routesetter_id, climb_id)
            VALUES (%s, %s)
        """, [
            (routesetter_id, climb_id)
            for routesetter_id in routesetter_ids
        ])

        connection.commit()

        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def delete_climb(climb_id):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        connection.start_transaction()

        cursor.execute("""
            DELETE FROM Climbs
            WHERE climb_id = %s
        """, (climb_id,))

        rows_deleted = cursor.rowcount

        connection.commit()

        return rows_deleted

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()