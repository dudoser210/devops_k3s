import os
import time
import psycopg
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Task Manager API", version="1.0.0")

def connect():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "app-db-rw.database.svc.cluster.local"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME", "tasks"),
        user=os.getenv("DB_USER", "app"),
        password=os.getenv("DB_PASSWORD", ""),
        connect_timeout=3,
    )

def init_db():
    for attempt in range(30):
        try:
            with connect() as conn:
                conn.execute("CREATE TABLE IF NOT EXISTS tasks (id BIGSERIAL PRIMARY KEY, title TEXT NOT NULL, description TEXT NOT NULL DEFAULT '', created_at TIMESTAMPTZ NOT NULL DEFAULT NOW())")
            return
        except Exception:
            if attempt == 29:
                raise
            time.sleep(2)

@app.on_event("startup")
def startup():
    init_db()

class TaskIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)

@app.get("/health")
def health():
    try:
        with connect() as conn:
            conn.execute("SELECT 1")
        return {"status": "ok", "database": "connected", "pod": os.getenv("HOSTNAME", "local")}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"database unavailable: {exc}")

@app.post("/tasks", status_code=201)
def create_task(task: TaskIn):
    try:
        with connect() as conn:
            row = conn.execute("INSERT INTO tasks(title, description) VALUES (%s, %s) RETURNING id, title, description, created_at", (task.title, task.description)).fetchone()
        return {"id": row[0], "title": row[1], "description": row[2], "created_at": row[3]}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@app.get("/tasks")
def list_tasks():
    with connect() as conn:
        rows = conn.execute("SELECT id, title, description, created_at FROM tasks ORDER BY id DESC").fetchall()
    return [{"id": r[0], "title": r[1], "description": r[2], "created_at": r[3]} for r in rows]

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    with connect() as conn:
        cur = conn.execute("DELETE FROM tasks WHERE id=%s", (task_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="task not found")
    return {"deleted": task_id}
