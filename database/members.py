from db import get_connection


def get_all_members():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                member_id,
                sjsu_id,
                discord_name,
                school_year,
                first_name,
                last_name,
                email,
                join_date
            FROM Members
            ORDER BY last_name, first_name
        """)

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()

def add_member(
    sjsu_id,
    discord_name,
    school_year,
    first_name,
    last_name,
    email,
    join_date
):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO Members
                (
                    sjsu_id,
                    discord_name,
                    school_year,
                    first_name,
                    last_name,
                    email,
                    join_date
                )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            sjsu_id,
            discord_name,
            school_year,
            first_name,
            last_name,
            email,
            join_date
        ))

        connection.commit()
        return cursor.lastrowid

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

def update_member(
    member_id,
    sjsu_id,
    discord_name,
    school_year,
    first_name,
    last_name,
    email,
    join_date
):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE Members
            SET
                sjsu_id = %s,
                discord_name = %s,
                school_year = %s,
                first_name = %s,
                last_name = %s,
                email = %s,
                join_date = %s
            WHERE member_id = %s
        """, (
            sjsu_id,
            discord_name,
            school_year,
            first_name,
            last_name,
            email,
            join_date,
            member_id
        ))

        connection.commit()
        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

def delete_member(member_id):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            DELETE FROM Members
            WHERE member_id = %s
        """, (member_id,))

        connection.commit()
        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()