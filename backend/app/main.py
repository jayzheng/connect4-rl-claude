"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.routers import game_router, ai_router, training_router, viz_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Connect 4 AI",
    description="Connect 4 game with AlphaZero-style AI",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(game_router.router)
app.include_router(ai_router.router)
app.include_router(training_router.router)
app.include_router(viz_router.router)


@app.get("/")
def root():
    return {"message": "Connect 4 AI API", "docs": "/docs"}
