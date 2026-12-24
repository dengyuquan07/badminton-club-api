import json
import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Badminton Club API")

DB_FILE = "badminton.db"


def get_conn():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            venue TEXT NOT NULL,
            start_time TEXT NOT NULL,
            max_players INTEGER NOT NULL,
            level TEXT NOT NULL,
            players TEXT NOT NULL DEFAULT '[]'
        )
    """)

    # 如果表里是空的，先塞两条初始活动
    count = cursor.execute("SELECT COUNT(*) FROM activities").fetchone()[0]
    if count == 0:
        cursor.execute(
            "INSERT INTO activities (venue, start_time, max_players, level, players) VALUES (?, ?, ?, ?, ?)",
            ("大学城羽毛球馆", "2026-12-24 19:00", 8, "初级/中级", json.dumps(["小明", "小红"], ensure_ascii=False))
        )
        cursor.execute(
            "INSERT INTO activities (venue, start_time, max_players, level, players) VALUES (?, ?, ?, ?, ?)",
            ("体育中心羽毛球馆", "2026-12-25 20:00", 6, "中级", json.dumps([], ensure_ascii=False))
        )

    conn.commit()
    conn.close()


init_db()


class ActivityCreate(BaseModel):
    venue: str
    start_time: str
    max_players: int
    level: str


def row_to_dict(row):
    return {
        "id": row["id"],
        "venue": row["venue"],
        "start_time": row["start_time"],
        "max_players": row["max_players"],
        "level": row["level"],
        "players": json.loads(row["players"])
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def root():
    return {"message": "Badminton Club API is running"}


@app.get("/activities")
def list_activities():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM activities ORDER BY id").fetchall()
    conn.close()
    return [row_to_dict(row) for row in rows]


@app.get("/activities/{activity_id}")
def get_activity(activity_id: int):
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM activities WHERE id = ?", (activity_id,)
    ).fetchone()
    conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail="活动不存在")
    return row_to_dict(row)


@app.post("/activities")
def create_activity(new_activity: ActivityCreate):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO activities (venue, start_time, max_players, level, players) VALUES (?, ?, ?, ?, ?)",
        (
            new_activity.venue,
            new_activity.start_time,
            new_activity.max_players,
            new_activity.level,
            json.dumps([], ensure_ascii=False)
        )
    )
    new_id = cursor.lastrowid
    conn.commit()
    row = conn.execute("SELECT * FROM activities WHERE id = ?", (new_id,)).fetchone()
    conn.close()
    return row_to_dict(row)