from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List

API_KEY = "ak_myq0j9j8dx9tih0zo0f02dd7"
EMAIL = "23f2004290@ds.study.iitm.ac.in"

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class Event(BaseModel):
    user: str
    amount: float
    ts: int


class EventBatch(BaseModel):
    events: List[Event]


@app.post("/analytics")
async def analytics(request: Request, body: EventBatch):
    if request.headers.get("X-API-Key") != API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")

    events = body.events
    total_events = len(events)
    unique_users = len({e.user for e in events})

    user_revenue: dict[str, float] = {}
    for e in events:
        if e.amount > 0:
            user_revenue[e.user] = user_revenue.get(e.user, 0.0) + e.amount

    revenue = sum(user_revenue.values())
    top_user = max(user_revenue, key=lambda u: user_revenue[u]) if user_revenue else ""

    return {
        "email": EMAIL,
        "total_events": total_events,
        "unique_users": unique_users,
        "revenue": revenue,
        "top_user": top_user,
    }
