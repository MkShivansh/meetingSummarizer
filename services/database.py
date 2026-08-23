"""
SQLite database service for the Meeting Summarizer.

This module is responsible only for storing and retrieving meeting
information.

We use SQLite because:

- It is built into Python.
- It does not require a separate database server.
- It keeps the project simple and portable.
- Each user can run the application locally without installing
  MySQL or PostgreSQL.

The database file itself is created automatically inside the data/
folder and is ignored by Git.
"""

import json
import sqlite3
from datetime import datetime
from pathlib import Path


# -------------------------------------------------------------
# Database location
# -------------------------------------------------------------
#
# Path(__file__) gives us the location of this file:
#
#     services/database.py
#
# .parent gives us:
#
#     services/
#
# .parent again gives us:
#
#     meetingSummarizer/
#
# We then place the database inside:
#
#     meetingSummarizer/data/meetings.db
#
# Using Path instead of a hardcoded Windows path makes this work
# on Windows, macOS, and Linux.
# -------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIRECTORY = PROJECT_ROOT / "data"
DATABASE_PATH = DATA_DIRECTORY / "meetings.db"


def get_connection() -> sqlite3.Connection:
    """
    Create and return a connection to the SQLite database.

    The data directory is created automatically if it doesn't
    already exist. This means a new user cloning the project
    doesn't have to manually create database folders.
    """

    # Create data/ if it doesn't exist.
    DATA_DIRECTORY.mkdir(parents=True, exist_ok=True)

    # Connect to the SQLite database.
    #
    # SQLite creates the database file automatically the first
    # time it is opened.
    connection = sqlite3.connect(DATABASE_PATH)

    # sqlite3.Row allows us to access database columns by name
    # instead of relying only on numeric column positions.
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database() -> None:
    """
    Create the meetings table if it doesn't already exist.

    Running this function multiple times is safe because we use
    CREATE TABLE IF NOT EXISTS.
    """

    connection = get_connection()

    try:
        # The database contains one record for each processed meeting.
        #
        # key_decisions and action_items are stored as JSON strings.
        # This keeps the database design simple while allowing us
        # to store lists of structured information.
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS meetings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                meeting_name TEXT NOT NULL,
                created_at TEXT NOT NULL,
                transcript TEXT NOT NULL,
                summary TEXT NOT NULL,
                key_decisions TEXT NOT NULL,
                action_items TEXT NOT NULL
            )
            """
        )

        # Save the table creation.
        connection.commit()

    finally:
        # Always close the connection after the database operation.
        connection.close()


def save_meeting(
    meeting_name: str,
    transcript: str,
    summary: str,
    key_decisions: list,
    action_items: list,
) -> int:
    """
    Save a processed meeting in the database.

    Returns
    -------
    int
        The ID assigned to the newly saved meeting.
    """

    # Make sure the database structure exists before inserting data.
    initialize_database()

    connection = get_connection()

    try:
        # Store the current date/time as an ISO-formatted string.
        #
        # This format is easy to store, read, sort, and display later.
        created_at = datetime.now().isoformat(timespec="seconds")

        # Convert the Python lists into JSON strings before storing
        # them in SQLite.
        decisions_json = json.dumps(
            key_decisions,
            ensure_ascii=False,
        )

        actions_json = json.dumps(
            action_items,
            ensure_ascii=False,
        )

        cursor = connection.execute(
            """
            INSERT INTO meetings (
                meeting_name,
                created_at,
                transcript,
                summary,
                key_decisions,
                action_items
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                meeting_name,
                created_at,
                transcript,
                summary,
                decisions_json,
                actions_json,
            ),
        )

        # Save the newly inserted record.
        connection.commit()

        # SQLite gives the new row an automatically generated ID.
        return cursor.lastrowid

    finally:
        connection.close()


def get_all_meetings() -> list:
    """
    Retrieve all saved meetings.

    Meetings are returned with the newest meeting first.
    """

    # Make sure the table exists before querying it.
    initialize_database()

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT
                id,
                meeting_name,
                created_at,
                transcript,
                summary,
                key_decisions,
                action_items
            FROM meetings
            ORDER BY created_at DESC
            """
        )

        rows = cursor.fetchall()

        meetings = []

        for row in rows:
            # Convert the SQLite row into a normal Python dictionary.
            meeting = dict(row)

            # Convert JSON strings back into Python lists so the
            # Streamlit interface can work with them naturally.
            meeting["key_decisions"] = json.loads(
                meeting["key_decisions"]
            )

            meeting["action_items"] = json.loads(
                meeting["action_items"]
            )

            meetings.append(meeting)

        return meetings

    finally:
        connection.close()


def get_meeting(meeting_id: int) -> dict | None:
    """
    Retrieve one specific meeting using its database ID.

    Returns None if the requested meeting doesn't exist.
    """

    initialize_database()

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT
                id,
                meeting_name,
                created_at,
                transcript,
                summary,
                key_decisions,
                action_items
            FROM meetings
            WHERE id = ?
            """,
            (meeting_id,),
        )

        row = cursor.fetchone()

        if row is None:
            return None

        meeting = dict(row)

        meeting["key_decisions"] = json.loads(
            meeting["key_decisions"]
        )

        meeting["action_items"] = json.loads(
            meeting["action_items"]
        )

        return meeting

    finally:
        connection.close()


if __name__ == "__main__":
    """
    Small standalone database test.

    This does not insert fake meeting information.

    It simply initializes the database and confirms that the
    meetings table can be accessed successfully.
    """

    initialize_database()

    print("SQLite database initialized successfully.")
    print(f"Database location: {DATABASE_PATH}")

    meetings = get_all_meetings()

    print(f"Saved meetings: {len(meetings)}")