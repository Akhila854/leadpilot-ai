import json

import sqlite3
from datetime import datetime, timezone

from .config import DATABASE_PATH


def connect():
    c = sqlite3.connect(DATABASE_PATH, timeout=15)
    c.row_factory = sqlite3.Row
    return c


def init_db():
    with connect() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS leads (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          email TEXT,
          phone TEXT,
          name TEXT,
          source TEXT NOT NULL,
          external_id TEXT,
          consent INTEGER NOT NULL DEFAULT 0,
          qualification_json TEXT NOT NULL,
          score_json TEXT NOT NULL,
          action TEXT NOT NULL,
          status TEXT NOT NULL,
          raw_json TEXT NOT NULL,
          created_at TEXT NOT NULL,
          updated_at TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_lead_email ON leads(email);
        CREATE INDEX IF NOT EXISTS idx_lead_phone ON leads(phone);
        CREATE INDEX IF NOT EXISTS idx_lead_external
          ON leads(source, external_id);

        CREATE TABLE IF NOT EXISTS events (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          lead_id INTEGER,
          event_type TEXT,
          detail TEXT,
          created_at TEXT
        );

        CREATE TABLE IF NOT EXISTS activity (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          lead_id INTEGER,
          action TEXT,
          detail TEXT,
          created_at TEXT
        );

        CREATE TABLE IF NOT EXISTS error_queue (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          lead_id INTEGER,
          error TEXT,
          created_at TEXT
        );
        """)


def save_lead(lead, q, score, action, status):
    """Insert a lead or update an existing lead while preserving its audit trail."""
    now = datetime.now(timezone.utc).isoformat()

    email = lead.email.lower().strip() if lead.email else None
    phone = "".join(x for x in (lead.phone or "") if x.isdigit()) or None

    with connect() as c:
        row = None
        identity_conflict = False

        # 1. Source-specific external ID is the strongest idempotency key.
        if lead.external_id:
            row = c.execute(
                """
                SELECT id FROM leads
                WHERE source = ? AND external_id = ?
                """,
                (lead.source, lead.external_id)
            ).fetchone()

        # 2. Otherwise try exact email and phone matches.
        email_row = None
        phone_row = None

        if email:
            email_row = c.execute(
                "SELECT id FROM leads WHERE email = ? ORDER BY id LIMIT 1",
                (email,)
            ).fetchone()

        if phone:
            phone_row = c.execute(
                "SELECT id FROM leads WHERE phone = ? ORDER BY id LIMIT 1",
                (phone,)
            ).fetchone()

        if row is None:
            if email_row and phone_row and email_row["id"] != phone_row["id"]:
                # Do not merge two different CRM records on conflicting identifiers.
                row = email_row
                identity_conflict = True
                phone = None
            else:
                row = email_row or phone_row

        if row:
            lid = row["id"]

            # The latest explicit opt-out always overrides previous consent.
            # Otherwise, use the latest webhook's consent value.
            effective_consent = 0 if q.opt_out else int(lead.consent)

            c.execute(
                """
                UPDATE leads
                SET email = COALESCE(?, email),
                    phone = COALESCE(?, phone),
                    name = COALESCE(?, name),
                    consent = ?,
                    qualification_json = ?,
                    score_json = ?,
                    action = ?,
                    status = ?,
                    raw_json = ?,
                    updated_at = ?
                WHERE id = ?
                """,
                (
                    email, phone, lead.name, effective_consent,
                    q.model_dump_json(), score.model_dump_json(),
                    action, status, lead.model_dump_json(), now, lid
                )
            )

            detail = f"Repeat interaction from {lead.source}"
            if identity_conflict:
                detail += "; conflicting email/phone identity detected"

            c.execute(
                """
                INSERT INTO events(lead_id, event_type, detail, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (lid, "repeat_interaction", detail, now)
            )

            c.execute(
                """
                INSERT INTO activity(lead_id, action, detail, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (lid, action, status, now)
            )

            return lid, True

        # New CRM record.
        effective_consent = 0 if q.opt_out else int(lead.consent)

        cur = c.execute(
            """
            INSERT INTO leads(
                email, phone, name, source, external_id, consent,
                qualification_json, score_json, action, status,
                raw_json, created_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                email, phone, lead.name, lead.source, lead.external_id,
                effective_consent, q.model_dump_json(),
                score.model_dump_json(), action, status,
                lead.model_dump_json(), now, now
            )
        )

        lid = cur.lastrowid

        c.execute(
            """
            INSERT INTO events(lead_id, event_type, detail, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (lid, "lead_captured", f"Captured from {lead.source}", now)
        )

        c.execute(
            """
            INSERT INTO activity(lead_id, action, detail, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (lid, action, status, now)
        )

        return lid, False


def list_leads(limit=200):
    with connect() as c:
        return [
            dict(r) for r in c.execute(
                "SELECT * FROM leads ORDER BY updated_at DESC LIMIT ?",
                (limit,)
            ).fetchall()
        ]


def stats():
    import json

    with connect() as c:
        total = c.execute(
            "SELECT COUNT(*) FROM leads"
        ).fetchone()[0]

        result = {"total": total, "Hot": 0, "Warm": 0, "Cold": 0}

        for row in c.execute("SELECT score_json FROM leads"):
            try:
                cat = json.loads(row[0])["category"]
                if cat in result:
                    result[cat] += 1
            except (ValueError, TypeError, KeyError):
                pass

        return result


def has_opted_out(lead):
    """Return True if this contact previously requested no further contact."""
    email = lead.email.lower().strip() if lead.email else None
    phone = "".join(x for x in (lead.phone or "") if x.isdigit()) or None

    clauses = []
    params = []

    if email:
        clauses.append("email = ?")
        params.append(email)

    if phone:
        clauses.append("phone = ?")
        params.append(phone)

    if not clauses:
        return False

    with connect() as c:
        rows = c.execute(
            "SELECT qualification_json FROM leads WHERE "
            + " OR ".join(clauses),
            params
        ).fetchall()

    for row in rows:
        try:
            if json.loads(row["qualification_json"]).get("opt_out"):
                return True
        except (ValueError, TypeError):
            continue

    return False


def log_error(error, lead_id=None):
    """Record a workflow/API failure without hiding the original exception."""
    now = datetime.now(timezone.utc).isoformat()

    with connect() as c:
        c.execute(
            """
            INSERT INTO error_queue(lead_id, error, created_at)
            VALUES (?, ?, ?)
            """,
            (lead_id, str(error)[:2000], now)
        )

