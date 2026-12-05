import os
import mysql.connector
from dotenv import load_dotenv
from mysql.connector.constants import ClientFlag

load_dotenv()

def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        # UPDATE reports matched rows, not changed rows, so saving unchanged
        # values isn't mistaken for a missing row.
        client_flags=[ClientFlag.FOUND_ROWS]
    )
