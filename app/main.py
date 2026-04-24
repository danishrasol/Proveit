import asyncio
from contextlib import asynccontextmanager

from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.api import auth, campaigns, gmail, prospects, results, tracking
from app.background.tracker import run_tracker_forever


@asynccontextmanager
async def lifespan(_: FastAPI):
    task = asyncio.create_task(run_tracker_forever())
    try:
        yield
    finally:
        task.cancel()


app = FastAPI(title="ProveIt API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(campaigns.router)
app.include_router(prospects.router)
app.include_router(results.router)
app.include_router(gmail.router)
app.include_router(tracking.router)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.exception_handler(Exception)
async def unhandled_exception_handler(_, exc: Exception):
    return JSONResponse(status_code=500, content={"detail": f"Internal server error: {exc}"})
