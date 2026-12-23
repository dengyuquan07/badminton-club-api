from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Badminton Club API")

# 先用内存列表模拟数据，第3天再换数据库
activities = [
    {
        "id": 1,
        "venue": "大学城羽毛球馆",
        "start_time": "2026-12-24 19:00",
        "max_players": 8,
        "level": "初级/中级",
        "players": ["小明", "小红"]
    },
    {
        "id": 2,
        "venue": "体育中心羽毛球馆",
        "start_time": "2026-12-25 20:00",
        "max_players": 6,
        "level": "中级",
        "players": []
    }
]

# 定义“创建活动”时请求体需要什么字段
class ActivityCreate(BaseModel):
    venue: str
    start_time: str
    max_players: int
    level: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def root():
    return {"message": "Badminton Club API is running"}


@app.get("/activities")
def list_activities():
    return activities


@app.get("/activities/{activity_id}")
def get_activity(activity_id: int):
    for activity in activities:
        if activity["id"] == activity_id:
            return activity
    raise HTTPException(status_code=404, detail="活动不存在")


@app.post("/activities")
def create_activity(new_activity: ActivityCreate):
    new_id = len(activities) + 1
    activity = {
        "id": new_id,
        "venue": new_activity.venue,
        "start_time": new_activity.start_time,
        "max_players": new_activity.max_players,
        "level": new_activity.level,
        "players": []
    }
    activities.append(activity)
    return activity