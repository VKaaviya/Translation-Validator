from fastapi import APIRouter, HTTPException
from db import get_db
from models import explain_difference

router = APIRouter(prefix="/ask")

@router.post("/")
def ask_llm(csv_id: int):
    db = get_db()
    try:
        csv = db.execute(
            "SELECT current_index FROM csv WHERE id=?",
            (csv_id,)
        ).fetchone()

        if not csv or csv["current_index"] is None or csv["current_index"] < 0:
            raise HTTPException(400, "No active row")

        row = db.execute(
            """
            SELECT * FROM data
            WHERE csv_id=?
            ORDER BY sno
            LIMIT 1 OFFSET ?
            """,
            (csv_id, csv["current_index"])
        ).fetchone()

        if not row:
            raise HTTPException(404, "Row not found")

        response =explain_difference(row['sourcetext'],row['giventranslation'])
        print(response)
        return {"response": response}

    finally:
        db.close()
