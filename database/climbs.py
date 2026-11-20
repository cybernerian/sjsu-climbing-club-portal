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

def get_all_climbs():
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
                    DISTINCT CONCAT(
                        m.first_name,
                        ' ',
                        m.last_name
                    )
                    ORDER BY m.last_name, m.first_name
                    SEPARATOR ', '
                ) AS routesetter_names
            FROM Climbs c
            INNER JOIN RoutesetterSetsClimb rsc
                ON c.climb_id = rsc.climb_id
            INNER JOIN Routesetters rs
                ON rsc.routesetter_id = rs.routesetter_id
            INNER JOIN Members m
                ON rs.member_id = m.member_id
            GROUP BY
                c.climb_id,
                c.name,
                c.grade,
                c.begin_date,
                c.end_date,
                c.x_position,
                c.y_position
            ORDER BY c.begin_date DESC, c.name
        """)

        return cursor.fetchall()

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