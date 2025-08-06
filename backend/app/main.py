from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routes.activity import router as activity_router
from .routes.activities import router as activities_router
from .routes.classroom import router as classroom_router
from .routes.chat import router as chat_router
from .routes.chat_v2 import router as chat_v2_router

app = FastAPI(title="Gemma3n Hackathon Backend", version="0.1.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Database tables are now managed by Alembic migrations
# @app.on_event("startup")
# def on_startup():
#     """Initialize database on startup"""
#     create_db_and_tables()


@app.get("/")
def read_root():
    return {"message": "Welcome to Gemma3n Hackathon Backend"}


app.include_router(activity_router)  # Legacy routes
app.include_router(activities_router)  # New database-backed routes
app.include_router(classroom_router)
app.include_router(chat_router)
app.include_router(chat_v2_router)
