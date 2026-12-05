from src.connection import get_connection


def get_all_ascents():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                a.member_id,
                a.climb_id,
                a.ascent_date,
                a.ascent_grade,

                m.first_name,
                m.last_name,

                c.name AS climb_name,
                c.grade AS climb_grade

            FROM Ascents a
            INNER JOIN Members m
                ON a.member_id = m.member_id
            INNER JOIN Climbs c
                ON a.climb_id = c.climb_id

            ORDER BY a.ascent_date DESC
        """)

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()

def add_ascent(
    member_id,
    climb_id,
    ascent_date,
    ascent_grade
):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO Ascents
                (member_id, climb_id, ascent_date, ascent_grade)
            VALUES (%s, %s, %s, %s)
        """, (
            member_id,
            climb_id,
            ascent_date,
            ascent_grade
        ))

        connection.commit()
        return cursor.lastrowid

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

def update_ascent(
    member_id,
    climb_id,
    ascent_date,
    ascent_grade
):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE Ascents
            SET ascent_date = %s, ascent_grade = %s
            WHERE member_id = %s AND climb_id = %s
        """, (
            ascent_date,
            ascent_grade,
            member_id,
            climb_id
        ))

        connection.commit()
        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

def delete_ascent(member_id, climb_id):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            DELETE FROM Ascents
            WHERE member_id = %s AND climb_id = %s
        """, (
            member_id,
            climb_id
        ))

        connection.commit()
        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()