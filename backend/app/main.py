from fastapi import FastAPI

from app.api.v1.health import router

app = FastAPI(title="TSO Adventure Simulator")
app.include_router(router, prefix="/api/v1")
