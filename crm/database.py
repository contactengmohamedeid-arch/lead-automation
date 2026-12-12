
import os
import sqlite3
from pathlib import Path
from contextlib import contextmanager

from dotenv import load_dotenv

from schemas.lead import LeadRecord

load_dotenv()

DATABASE_PATH = os.getenv("DATABASE_PATH", "data/leads.db")

@contextmanager
def get_connection(db_path: str = DATABASE_PATH):
    """
    Create a SQLite connection and guarantee it is closed.
    """
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def initialize_db(db_path: str = DATABASE_PATH): 
    """
    Create the leads table if it does not already exist.
    """

    with get_connection(db_path) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS leads (
                id TEXT PRIMARY KEY,
                source TEXT NOT NULL,
                source_event_id TEXT NOT NULL,
                contact_email TEXT,
                contact_phone TEXT,
                score TEXT,
                status TEXT NOT NULL,
                record_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,

                UNIQUE(source, source_event_id)
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_lead_email
            ON leads(contact_email)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_lead_phone
            ON leads(contact_phone)
        """)


def save_lead(lead: LeadRecord, db_path: str = DATABASE_PATH) -> bool:
    """
    Save a lead to the database.

    Returns:
        True: lead was inserted.
        False: a duplicate lead was detected.
    """

    initialize_db(db_path)

    email = lead.contact.email
    phone = lead.contact.phone

    # Normalize email
    contact_email = (
        email.strip().lower()
        if email
        else None
    )

    # Normalize phone
    contact_phone = (
        "".join(char for char in phone if char.isdigit())
        if phone
        else None
    )

    score = (
        lead.scoring.score.value
        if lead.scoring is not None
        else None
    )

    with get_connection(db_path) as connection:

        # Check for an existing lead using email or phone
        existing_lead = connection.execute(
            """
            SELECT id
            FROM leads
            WHERE
                (? IS NOT NULL AND LOWER(contact_email) = ?)
                OR
                (? IS NOT NULL AND contact_phone = ?)
            LIMIT 1
            """,
            (
                contact_email,
                contact_email,
                contact_phone,
                contact_phone,
            ),
        ).fetchone()

        if existing_lead:
            return False

        # Insert the new lead
        cursor = connection.execute(
            """
            INSERT INTO leads (
                id,
                source,
                source_event_id,
                contact_email,
                contact_phone,
                score,
                status,
                record_json,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(source, source_event_id) DO NOTHING
            """,
            (
                lead.id,
                lead.source.value,
                lead.source_event_id,
                contact_email,
                contact_phone,
                score,
                lead.status.value,
                lead.model_dump_json(),
                lead.created_at.isoformat(),
                lead.updated_at.isoformat(),
            ),
        )

        return cursor.rowcount == 1

def get_lead(lead_id: str, db_path: str = DATABASE_PATH):
    """
    Retrieve a lead by its unique ID.
    """

    initialize_db(db_path)

    with get_connection(db_path) as connection:
        row = connection.execute(
            "SELECT record_json FROM leads WHERE id = ?",
            (lead_id,),
        ).fetchone()

    if row is None:
        return None

    return LeadRecord.model_validate_json(row["record_json"])


def get_all_leads(db_path: str = DATABASE_PATH) -> list[LeadRecord]:
    """
    Retrieve all saved leads.
    """

    initialize_db(db_path)

    with get_connection(db_path) as connection:
        rows = connection.execute(
            "SELECT record_json FROM leads ORDER BY created_at DESC"
        ).fetchall()

    return [
        LeadRecord.model_validate_json(row["record_json"])
        for row in rows
    ]


def update_lead(lead: LeadRecord, db_path: str = DATABASE_PATH) -> bool:
    """
    Update an existing CRM record.
    """

    initialize_db(db_path)

    score = (
        lead.scoring.score.value
        if lead.scoring is not None
        else None
    )

    with get_connection(db_path) as connection:
        cursor = connection.execute("""
            UPDATE leads
            SET contact_email = ?,
                contact_phone = ?,
                score = ?,
                status = ?,
                record_json = ?,
                updated_at = ?
            WHERE id = ?
        """, (
            lead.contact.email.lower() if lead.contact.email else None,
            lead.contact.phone,
            score,
            lead.status.value,
            lead.model_dump_json(),
            lead.updated_at.isoformat(),
            lead.id,
        ))

        return cursor.rowcount == 1