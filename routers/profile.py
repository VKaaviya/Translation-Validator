from fastapi import APIRouter, HTTPException
from db import get_db

router = APIRouter(prefix="/profile")


@router.get("/")
def get_profile(user_id: int):
    """
    Return user info and all uploaded CSV files
    """
    db = get_db()
    try:
        user = db.execute(
            "SELECT id, username FROM user WHERE id=?",
            (user_id,),
        ).fetchone()

        if not user:
            raise HTTPException(404, "User not found")

        files = db.execute(
            """
            SELECT id, filename, current_index
            FROM csv
            WHERE user_id=?
            ORDER BY id DESC
            """,
            (user_id,),
        ).fetchall()

        return {
            "files": [dict(f) for f in files],
        }

    finally:
        db.close()


@router.delete("/delete/{csv_id}")
def delete_csv(csv_id: int):
    """
    Delete a CSV and all its related data
    """
    db = get_db()
    db.execute("PRAGMA foreign_keys = ON")

    try:
        csv_row = db.execute(
            "SELECT id FROM csv WHERE id=?",
            (csv_id,),
        ).fetchone()

        if not csv_row:
            raise HTTPException(404, "CSV not found")

        # delete in correct dependency order
        db.execute(
            """
            DELETE FROM model_translation
            WHERE row_id IN (SELECT id FROM data WHERE csv_id=?)
            """,
            (csv_id,),
        )

        db.execute(
            """
            DELETE FROM result
            WHERE row_id IN (SELECT id FROM data WHERE csv_id=?)
            """,
            (csv_id,),
        )

        db.execute(
            "DELETE FROM data WHERE csv_id=?",
            (csv_id,),
        )

        db.execute(
            "DELETE FROM csv WHERE id=?",
            (csv_id,),
        )

        db.commit()
        return {"message": "CSV deleted successfully"}

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()