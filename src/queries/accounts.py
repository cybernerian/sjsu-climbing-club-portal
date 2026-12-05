import hashlib
from datetime import date

from mysql.connector import IntegrityError

from src.queries.members import add_member
from src.connection import get_connection


def get_account_by_email(email):
    """Return the member, and whether that member is an officer or routesetter."""
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                Members.member_id,
                Members.email,
                Members.first_name,
                Members.last_name,
                EXISTS (
                    SELECT 1
                    FROM Officers
                    WHERE Officers.member_id = Members.member_id
                ) AS is_officer,
                EXISTS (
                    SELECT 1
                    FROM Routesetters
                    WHERE Routesetters.member_id = Members.member_id
                ) AS is_routesetter,
                (
                    SELECT COUNT(*)
                    FROM Officers
                ) AS officer_count
            FROM Members
            WHERE LOWER(Members.email) = LOWER(%s)
        """, (email,))
        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


def placeholder_sjsu_id(email, attempt):
    """A unique 9-digit stand-in until the real SJSU ID is entered."""
    digest = hashlib.sha256(f"{email.lower()}:{attempt}".encode()).digest()
    number = int.from_bytes(digest[:4], "big") % 900000000 + 100000000
    return f"{number:09d}"


def ensure_member(email, first_name, last_name):
    """Return the member for this email, creating one the first time they sign in.

    Sign-in knows the person's name and email. The SJSU ID is a placeholder
    until someone corrects it in club management.
    """
    existing = get_account_by_email(email)
    if existing:
        return existing

    safe_first = (first_name or "").strip()[:50] or "New"
    safe_last = (last_name or "").strip()[:50] or "Member"
    for attempt in range(5):
        try:
            add_member(
                placeholder_sjsu_id(email, attempt),
                None,
                "Other",
                safe_first,
                safe_last,
                email.strip(),
                date.today().isoformat(),
            )
            break
        except IntegrityError as error:
            # The email was created by a parallel sign-in, or the stand-in ID collided.
            if "sjsu_id" not in str(error).lower():
                break
    return get_account_by_email(email)
