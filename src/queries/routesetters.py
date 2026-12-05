from src.queries.images import image_column_sql
from src.connection import get_connection


def get_all_routesetters():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(f"""
            SELECT
                Routesetters.routesetter_id,
                Routesetters.member_id,
                Routesetters.routesetting_name,
                Members.first_name,
                Members.last_name,
                Members.email,
                {image_column_sql("Routesetters", "Routesetters")}
            FROM Routesetters
            INNER JOIN Members
                ON Routesetters.member_id = Members.member_id
            ORDER BY Members.last_name, Members.first_name
        """)

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


def add_routesetter(member_id, routesetting_name):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO Routesetters
                (member_id, routesetting_name)
            VALUES (%s, %s)
        """, (
            member_id,
            routesetting_name
        ))

        connection.commit()
        return cursor.lastrowid

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def update_routesetter(
    routesetter_id,
    member_id,
    routesetting_name
):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE Routesetters
            SET
                member_id = %s,
                routesetting_name = %s
            WHERE routesetter_id = %s
        """, (
            member_id,
            routesetting_name,
            routesetter_id
        ))

        connection.commit()
        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

def can_delete_routesetter(routesetter_id):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT climb_id
            FROM RoutesetterSetsClimb
            WHERE routesetter_id = %s
            GROUP BY climb_id
            HAVING COUNT(*) = 1
        """, (routesetter_id,))

        return cursor.fetchall() == []

    finally:
        cursor.close()
        connection.close()

def delete_routesetter(routesetter_id):
    if not can_delete_routesetter(routesetter_id):
        raise ValueError(
            "Cannot delete this routesetter because they are "
            "the only routesetter assigned to a climb."
        )
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            DELETE FROM Routesetters
            WHERE routesetter_id = %s
        """, (routesetter_id,))

        connection.commit()
        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()