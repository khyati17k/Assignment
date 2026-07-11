from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import agent, hcps, interactions
from app.core.config import get_settings
from app.db.seed import seed_hcps
from app.db.session import Base, SessionLocal, engine
from app.models.hcp import HCP
from app.models.interaction import Interaction

settings = get_settings()
app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_hcps(db)
    finally:
        db.close()


@app.get("/health")
def health():
    return {"status": "ok", "llm_model": settings.groq_model}


app.include_router(hcps.router, prefix="/api")
app.include_router(interactions.router, prefix="/api")
app.include_router(agent.router, prefix="/api")
