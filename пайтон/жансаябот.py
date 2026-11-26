from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel
import sqlite3
import bcrypt
import requests

DB_NAME = "task_new.db"


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash BLOB NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            done BOOLEAN NOT NULL DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()


init_db()


class User(BaseModel):
    username: str
    password: str


class Task(BaseModel):
    title: str
    done: bool = False


app = FastAPI()
security = HTTPBasic()


def verify_user(credentials: HTTPBasicCredentials = Depends(security)) -> str:
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT password_hash FROM users WHERE username = ?",
        (credentials.username,),
    )
    row = cursor.fetchone()
    conn.close()

    if not row or not bcrypt.checkpw(credentials.password.encode(), row["password_hash"]):
        raise HTTPException(status_code=401, detail="ҚАТЕ ПАЙДАЛАНУШЫ")

    return credentials.username


@app.get("/")
def home():
    return {"message": "Hi world"}


@app.get("/api/tasks/")
def get_tasks():
    return [
        {"id": 1, "title": "МЕКТЕПКЕ БАРУ", "done": False},
        {"id": 2, "title": "СҮТ АЛУ", "done": False},
    ]


@app.get("/api/tasks/{task_id}")
def get_task_by_id(task_id: int):
    return {"id": task_id, "title": "МЫСАЛ ТАПСЫРМА", "done": False}


@app.post("/api/tasks")
def create_task(task: Task):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tasks (title, done) VALUES (?, ?)",
        (task.title, int(task.done)),
    )
    conn.commit()
    task_id = cursor.lastrowid
    conn.close()

    return {
        "id": task_id,
        "title": task.title,
        "done": task.done,
        "message": "ТАПСЫРМА САҚТАЛДЫ",
    }


# ========================================== Register =========================================

@app.post("/register")
def register(user: User):
    hashed_password = bcrypt.hashpw(user.password.encode(), bcrypt.gensalt())

    conn = get_db()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (user.username, hashed_password),
        )
        conn.commit()
        return {"message": "ПАЙДАЛАНУШЫ САҚТАЛДЫ"}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="ОСЫНДАЙ user УЖЕ БАР")
    finally:
        conn.close()


# ========================================== Login =========================================

@app.post("/login")
def login(user: User):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT password_hash FROM users WHERE username = ?",
        (user.username,),
    )
    row = cursor.fetchone()
    conn.close()

    if row and bcrypt.checkpw(user.password.encode(), row["password_hash"]):
        return {"message": "ПАЙДАЛАНУШЫ КІРДІ"}

    raise HTTPException(status_code=401, detail="ҚАТЕ ПАЙДАЛАНУШЫ")


@app.get("/protected/tasks")
def get_protected_tasks(current_user: str = Depends(verify_user)):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, done FROM tasks")
    tasks = [
        {"id": row["id"], "title": row["title"], "done": bool(row["done"])}
        for row in cursor.fetchall()
    ]
    conn.close()

    return {"message": "ҚҰПИЯ ДЕРЕКТЕР", "user": current_user, "tasks": tasks}


@app.get("/advice")
def get_advice():
    url = "https://api.adviceslip.com/advice"
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            return response.json()
        raise HTTPException(status_code=response.status_code, detail="НЕ УДАЛОСЬ ПОЛУЧИТЬ СОВЕТ")
    except requests.RequestException:
        raise HTTPException(status_code=502, detail="НЕ УДАЛОСЬ ПОЛУЧИТЬ СОВЕТ")