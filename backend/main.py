from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="仓库拣货优化系统", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from routers import warehouse, picking, waves, slots

app.include_router(warehouse.router, prefix="/api/warehouse", tags=["warehouse"])
app.include_router(picking.router, prefix="/api/picking", tags=["picking"])
app.include_router(waves.router, prefix="/api/waves", tags=["waves"])
app.include_router(slots.router, prefix="/api/slots", tags=["slots"])


@app.get("/api/health")
async def health():
    return {"status": "ok"}
