from fastapi import APIRouter, HTTPException
from db import get_db
from models import run_all_models, similarity

router = APIRouter(prefix="/dashboard")


# ================== HELPERS ==================

def lookup(db, table: str, id_: int):
    if not id_:
        return None

    TABLE_MAP = {
        "type": ("type", "type"),
        "domain": ("domain", "name"),
        "language": ("language", "name"),
    }

    table_name, column = TABLE_MAP[table]

    row = db.execute(
        f"SELECT {column} FROM {table_name} WHERE id=?",
        (id_,)
    ).fetchone()

    return row[column] if row else None


def get_or_create_model(db, model_name: str) -> int:
    row = db.execute(
        "SELECT id FROM model WHERE name=?",
        (model_name,)
    ).fetchone()

    if row:
        return row["id"]

    cur = db.execute(
        "INSERT INTO model (name) VALUES (?)",
        (model_name,)
    )
    return cur.lastrowid


# ================== NEXT ==================

@router.post("/next")
def next_row(csv_id: int):
    db = get_db()
    try:
        csv = db.execute(
            "SELECT current_index FROM csv WHERE id=?",
            (csv_id,)
        ).fetchone()

        if not csv:
            raise HTTPException(404, "CSV not found")

        current_index = csv["current_index"]
        if current_index is None:
            current_index = -1

        new_index = current_index + 1

        total_rows = db.execute(
            "SELECT COUNT(*) AS cnt FROM data WHERE csv_id=?",
            (csv_id,)
        ).fetchone()["cnt"]

        row = db.execute(
            """
            SELECT * FROM data
            WHERE csv_id=?
            ORDER BY sno
            LIMIT 1 OFFSET ?
            """,
            (csv_id, new_index)
        ).fetchone()

        if not row:
            raise HTTPException(404, "End of CSV")

        row_id = row["id"]

        # ---------- MODEL TRANSLATIONS ----------
        translations = db.execute(
            "SELECT model_id, translation FROM model_translation WHERE row_id=?",
            (row_id,)
        ).fetchall()

        if not translations:
            db.commit()
            outputs = run_all_models(row["sourcetext"] or "")

            for out in outputs:
                model_id = get_or_create_model(db, out["model"])
                db.execute(
                    """
                    INSERT OR REPLACE INTO model_translation
                    (model_id, row_id, translation)
                    VALUES (?, ?, ?)
                    """,
                    (model_id, row_id, out["translation"])
                )

            sim = None
            if row["giventranslation"]:
                sim = similarity(
                    row["sourcetext"] or "",
                    row["giventranslation"]
                )

            db.execute(
                """
                INSERT OR REPLACE INTO result
                (row_id, similarity, result)
                VALUES (?, ?, ?)
                """,
                (row_id, sim, "Pending")
            )

            translations = db.execute(
                "SELECT model_id, translation FROM model_translation WHERE row_id=?",
                (row_id,)
            ).fetchall()

        # ---------- UPDATE INDEX ----------
        db.execute(
            "UPDATE csv SET current_index=? WHERE id=?",
            (new_index, csv_id)
        )
        db.commit()

        result = db.execute(
            "SELECT similarity, result FROM result WHERE row_id=?",
            (row_id,)
        ).fetchone()

        return {
            "index": new_index,
            "total_rows": total_rows,
            "data": {
                "id": row["id"],
                "sno": row["sno"],
                "type": lookup(db, "type", row["type_id"]),
                "domain": lookup(db, "domain", row["domain_id"]),
                "language": lookup(db, "language", row["language_id"]),
                "sourcetext": row["sourcetext"],
                "giventranslation": row["giventranslation"],
            },
            "models": [
                {"model_id": t["model_id"], "translation": t["translation"]}
                for t in translations
            ],
            "result": {
                "similarity": result["similarity"] if result else None,
                "result": result["result"] if result else "Pending"
            }
        }

    finally:
        db.close()


# ================== PREVIOUS ==================

@router.post("/previous")
def previous_row(csv_id: int):
    db = get_db()
    try:
        csv = db.execute(
            "SELECT current_index FROM csv WHERE id=?",
            (csv_id,)
        ).fetchone()

        if not csv or csv["current_index"] is None or csv["current_index"] <= 0:
            raise HTTPException(400, "Start of CSV")

        new_index = csv["current_index"] - 1

        total_rows = db.execute(
            "SELECT COUNT(*) AS cnt FROM data WHERE csv_id=?",
            (csv_id,)
        ).fetchone()["cnt"]

        row = db.execute(
            """
            SELECT * FROM data
            WHERE csv_id=?
            ORDER BY sno
            LIMIT 1 OFFSET ?
            """,
            (csv_id, new_index)
        ).fetchone()

        if not row:
            raise HTTPException(404, "Row not found")

        row_id = row["id"]

        translations = db.execute(
            "SELECT model_id, translation FROM model_translation WHERE row_id=?",
            (row_id,)
        ).fetchall()

        result = db.execute(
            "SELECT similarity, result FROM result WHERE row_id=?",
            (row_id,)
        ).fetchone()

        db.execute(
            "UPDATE csv SET current_index=? WHERE id=?",
            (new_index, csv_id)
        )
        db.commit()

        return {
            "index": new_index,
            "total_rows": total_rows,
            "data": {
                "id": row["id"],
                "sno": row["sno"],
                "type": lookup(db, "type", row["type_id"]),
                "domain": lookup(db, "domain", row["domain_id"]),
                "language": lookup(db, "language", row["language_id"]),
                "sourcetext": row["sourcetext"],
                "giventranslation": row["giventranslation"],
            },
            "models": [
                {"model_id": t["model_id"], "translation": t["translation"]}
                for t in translations
            ],
            "result": {
                "similarity": result["similarity"] if result else None,
                "result": result["result"] if result else "Pending"
            }
        }

    finally:
        db.close()
