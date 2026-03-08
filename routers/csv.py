from fastapi import APIRouter, UploadFile, HTTPException
from io import StringIO
import csv
from db import get_db

router = APIRouter(prefix="/csv")


@router.post("/upload")
async def upload_csv(user_id: int, file: UploadFile):
    raw = (await file.read()).decode("utf-8")
    reader = csv.DictReader(StringIO(raw))

    if not reader.fieldnames:
        raise HTTPException(400, "Invalid CSV headers")

    rows = list(reader)
    if not rows:
        raise HTTPException(400, "CSV has no data")

    db = get_db()
    db.execute("PRAGMA foreign_keys = ON")

    try:
        # ---------------- CREATE CSV SESSION ----------------
        db.execute(
            "INSERT INTO csv (user_id, filename, current_index) VALUES (?,?,?)",
            (user_id, file.filename, -1),
        )
        csv_id = db.execute(
            "SELECT last_insert_rowid() AS id"
        ).fetchone()["id"]

        # ---------------- FK HELPER (FIXED) ----------------
        def get_or_create_fk(db, table: str, value: str):
            if not value:
                return None

            value = value.strip()

            if table == "type":
                select_q = "SELECT id FROM type WHERE type=?"
                insert_q = "INSERT INTO type (type) VALUES (?)"
            elif table == "domain":
                select_q = "SELECT id FROM domain WHERE name=?"
                insert_q = "INSERT INTO domain (name) VALUES (?)"
            elif table == "language":
                select_q = "SELECT id FROM language WHERE name=?"
                insert_q = "INSERT INTO language (name) VALUES (?)"
            else:
                raise ValueError("Invalid FK table")

            row = db.execute(select_q, (value,)).fetchone()
            if row:
                return row["id"]

            cur = db.execute(insert_q, (value,))
            return cur.lastrowid

        # ---------------- INSERT DATA ----------------
        for r in rows:
            if not r.get("sourcetext"):
                raise HTTPException(400, "Missing sourcetext column")

            db.execute(
                """
                INSERT INTO data (
                    csv_id,
                    sno,
                    type_id,
                    domain_id,
                    language_id,
                    sourcetext,
                    giventranslation
                )
                VALUES (?,?,?,?,?,?,?)
                """,
                (
                    csv_id,
                    int(r["sno"]),
                    get_or_create_fk(db, "type", r.get("type")),
                    get_or_create_fk(db, "domain", r.get("domain")),
                    get_or_create_fk(db, "language", r.get("language")),
                    r["sourcetext"].strip(),
                    (r.get("giventranslation") or "").strip(),
                ),
            )

        db.commit()

        return {
            "csv_id": csv_id,
            "filename": file.filename,
            "total_rows": len(rows),
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
