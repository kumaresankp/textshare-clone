from contextlib import asynccontextmanager

from starlette.applications import Starlette
from starlette.routing import Route, Mount
from starlette.staticfiles import StaticFiles

from app.database import engine, Base

from app.routes import (
    homepage,
    create_paste,
    view_paste,
)


@asynccontextmanager
async def lifespan(app):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield


routes = [
    Route("/", homepage),
    Route("/create", create_paste, methods=["POST"]),
    Route("/paste/{slug:str}", view_paste),
    Mount(
        "/static",
        app=StaticFiles(directory="static"),
        name="static"
    ),
]

app = Starlette(
    debug=True,
    routes=routes,
    lifespan=lifespan,
)