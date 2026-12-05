from src.queries.images import image_column_sql
from src.connection import get_connection


def get_all_events():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(f"""
            SELECT
                event_id,
                event_name,
                event_date,
                location,
                description,
                Price AS price,
                {image_column_sql("Events")}
            FROM Events
            ORDER BY event_date
        """)

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


def add_event(event_name, event_date, location, description, price):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO Events
                (event_name, event_date, location, description, Price)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            event_name,
            event_date,
            location,
            description,
            price
        ))

        connection.commit()
        return cursor.lastrowid

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def update_event(
    event_id,
    event_name,
    event_date,
    location,
    description,
    price
):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE Events
            SET
                event_name = %s,
                event_date = %s,
                location = %s,
                description = %s,
                Price = %s
            WHERE event_id = %s
        """, (
            event_name,
            event_date,
            location,
            description,
            price,
            event_id
        ))

        connection.commit()
        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def delete_event(event_id):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            DELETE FROM Events
            WHERE event_id = %s
        """, (event_id,))

        connection.commit()
        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()