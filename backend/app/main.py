from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine
from .routers import interactions, chat

# Auto-create tables if they don't exist yet (schema.sql is still the
# source of truth for MySQL Workbench users who prefer running it manually).
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI-First CRM — HCP Module API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(interactions.router)
app.include_router(chat.router)


@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/")
def home():
    return {
        "message": "Welcome to FastAPI!",
        "status": "Server is running"
    }