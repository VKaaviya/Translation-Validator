from fastapi import APIRouter, HTTPException
from io import StringIO
from fastapi.responses import StreamingResponse
import pandas as pd
from db import get_db

router = APIRouter(prefix="/report")

@router.get("/")
def download_report(csv_id: int):
    db = get_db()
    rows = db.execute("""
        SELECT d.sno,
               COALESCE(t.type, '') as type,
               COALESCE(dom.name, '') as domain,
               COALESCE(lang.name, '') as language,
               d.sourcetext,
               d.giventranslation,
               r.similarity,
               r.result
        FROM data d
        LEFT JOIN result r ON r.row_id = d.id
        LEFT JOIN type t ON t.id = d.type_id
        LEFT JOIN domain dom ON dom.id = d.domain_id
        LEFT JOIN language lang ON lang.id = d.language_id
        WHERE d.csv_id = ?
        ORDER BY d.sno
    """, (csv_id,)).fetchall()

    if not rows:
        raise HTTPException(404, "No rows found for CSV")

    out = []
    idx = 1
    for r in rows:
        out.append({
            "index": idx,
            "sno": r["sno"],
            "type": r["type"],
            "domain": r["domain"],
            "language": r["language"],
            "sourcetext": r["sourcetext"],
            "giventranslation": r["giventranslation"],
            "similarity": r["similarity"],
            "result": r["result"]
        })
        idx += 1

    df = pd.DataFrame(out)
    stream = StringIO()
    df.to_csv(stream, index=False)
    stream.seek(0)

    return StreamingResponse(iter([stream.getvalue()]), media_type="text/csv",
                            headers={"Content-Disposition": f"attachment; filename=report_csv_{csv_id}.csv"})