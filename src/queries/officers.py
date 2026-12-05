from src.queries.images import image_column_sql
from src.connection import get_connection


def get_all_officers():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(f"""
            SELECT
                Officers.officer_id,
                Officers.member_id,
                Officers.position,
                Members.first_name,
                Members.last_name,
                Members.email,
                {image_column_sql("Officers", "Officers")}
            FROM Officers
            INNER JOIN Members
                ON Officers.member_id = Members.member_id
            ORDER BY Members.last_name, Members.first_name
        """)

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


def add_officer(member_id, position):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO Officers
                (member_id, position)
            VALUES (%s, %s)
        """, (member_id, position))

        connection.commit()
        return cursor.lastrowid

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def update_officer(officer_id, member_id, position):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE Officers
            SET
                member_id = %s,
                position = %s
            WHERE officer_id = %s
        """, (
            member_id,
            position,
            officer_id
        ))

        connection.commit()
        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def delete_officer(officer_id):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            DELETE FROM Officers
            WHERE officer_id = %s
        """, (officer_id,))

        connection.commit()
        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()