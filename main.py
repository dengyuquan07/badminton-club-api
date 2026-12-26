import hashlib
import json
import secrets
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

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)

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


class UserAuth(BaseModel):
    username: str
    password: str


def hash_password(password: str, salt: str) -> str:
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()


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


@app.post("/register")
def register(user: UserAuth):
    if len(user.username.strip()) < 3:
        raise HTTPException(status_code=400, detail="用户名至少3个字符")
    if len(user.password) < 6:
        raise HTTPException(status_code=400, detail="密码至少6位")

    conn = get_conn()
    existing = conn.execute(
        "SELECT id FROM users WHERE username = ?", (user.username,)
    ).fetchone()
    if existing:
        conn.close()
        raise HTTPException(status_code=400, detail="用户名已存在")

    salt = secrets.token_hex(16)
    password_hash = hash_password(user.password, salt)

    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (username, password_hash, salt) VALUES (?, ?, ?)",
        (user.username, password_hash, salt)
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    return {"message": "注册成功", "user_id": new_id, "username": user.username}


@app.post("/login")
def login(user: UserAuth):
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM users WHERE username = ?", (user.username,)
    ).fetchone()
    conn.close()

    if row is None:
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    password_hash = hash_password(user.password, row["salt"])
    if password_hash != row["password_hash"]:
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    return {"message": "登录成功", "user_id": row["id"], "username": row["username"]}