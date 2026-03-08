from fastapi import APIRouter, HTTPException
from db import get_db

router = APIRouter(prefix="/result")


@router.put("/{res}")
def set_result(res: str, csv_id: int):
    db = get_db()
    try:
        csv = db.execute(
            "SELECT * FROM csv WHERE id=?", (csv_id,)
        ).fetchone()

        if not csv or csv["current_index"] is None or csv["current_index"] < 0:
            raise HTTPException(400, "No active row")

        row = db.execute(
            "SELECT * FROM data WHERE csv_id=? ORDER BY sno LIMIT 1 OFFSET ?",
            (csv_id, csv["current_index"]),
        ).fetchone()

        if not row:
            raise HTTPException(404, "Row not found")

        db.execute(
            "UPDATE result SET result=? WHERE row_id=?",
            (res, row["id"]),
        )
        db.commit()

        return {"row_id": row["id"], "result": res}

    finally:
        db.close()