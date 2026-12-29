from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.apps import routers
from app.core.dependencies import dispose_engine
from app.core.exception_handlers import register_exception_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        yield
    finally:
        await dispose_engine()


app = FastAPI(title="TestAPI", version="1.0.0", root_path="/backend", lifespan=lifespan)

register_exception_handlers(app)


app.include_router(routers.project)
app.include_router(routers.main)
app.include_router(routers.stat)
