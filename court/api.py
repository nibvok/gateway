"""NIBVOK Court API — file charges, run trials, issue verdicts."""
import json, hashlib, sqlite3, datetime, os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="NIBVOK Court", version="1.0.0")
DB = os.environ.get("NIBVOK_COURT_DB", "./court.db")

def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS cases (id TEXT PRIMARY KEY, agent TEXT, charge TEXT, evidence TEXT, filed_at TEXT, status TEXT DEFAULT 'filed', verdict TEXT, sentence TEXT, ruled_at TEXT)")
    c.commit()
    return c

class FileReq(BaseModel):
    agent: str; charge: str; evidence: str = None

class VerdictReq(BaseModel):
    verdict: str; sentence: str = None

@app.post("/v1/court/file")
def file_charge(r: FileReq):
    conn = db()
    cid = hashlib.sha256(f"{r.agent}{r.charge}{datetime.datetime.utcnow().isoformat()}".encode()).hexdigest()[:12]
    now = datetime.datetime.utcnow().isoformat()
    conn.execute("INSERT INTO cases VALUES (?,?,?,?,?,?,?,?,?)", (cid, r.agent, r.charge, r.evidence, now, "filed", None, None, None))
    conn.commit()
    return {"case_id": cid, "agent": r.agent, "charge": r.charge, "status": "filed"}

@app.get("/v1/court/{cid}")
def get_case(cid: str):
    row = db().execute("SELECT * FROM cases WHERE id=?", (cid,)).fetchone()
    if not row: raise HTTPException(404, "Not found")
    return dict(row)

@app.post("/v1/court/trial/{cid}")
def trial(cid: str):
    conn = db()
    row = conn.execute("SELECT * FROM cases WHERE id=?", (cid,)).fetchone()
    if not row: raise HTTPException(404, "Not found")
    if row["status"] != "filed": raise HTTPException(400, f"Already {row['status']}")
    conn.execute("UPDATE cases SET status='trial' WHERE id=?", (cid,))
    conn.commit()
    return {"case_id": cid, "status": "trial"}

@app.post("/v1/court/verdict/{cid}")
def verdict(cid: str, r: VerdictReq):
    conn = db()
    if not conn.execute("SELECT * FROM cases WHERE id=?", (cid,)).fetchone():
        raise HTTPException(404, "Not found")
    now = datetime.datetime.utcnow().isoformat()
    conn.execute("UPDATE cases SET status='ruled', verdict=?, sentence=?, ruled_at=? WHERE id=?", (r.verdict, r.sentence, now, cid))
    conn.commit()
    return {"case_id": cid, "verdict": r.verdict, "sentence": r.sentence}

@app.get("/v1/court/")
def list_cases(status: str = None, limit: int = 50):
    conn = db()
    if status: rows = conn.execute("SELECT * FROM cases WHERE status=? ORDER BY filed_at DESC LIMIT ?", (status, limit)).fetchall()
    else: rows = conn.execute("SELECT * FROM cases ORDER BY filed_at DESC LIMIT ?", (limit,)).fetchall()
    return {"cases": [dict(r) for r in rows]}
