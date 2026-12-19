from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app import crud, models  # noqa: F401  (models must be imported to create tables)
from app.database import Base, SessionLocal, engine
from app.routers import auth, tasks

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        crud.create_default_roles(db)
    yield


app = FastAPI(title="Task for Developers", lifespan=lifespan)
app.include_router(auth.router, prefix="/api")
app.include_router(tasks.router, prefix="/api")

# The UI. Must come last so it does not hide the /api routes.
app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
