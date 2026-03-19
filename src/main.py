from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.auth import router as auth_router
from src.api.contacts import router as contacts_router
from src.api.users import router as users_router
from src.conf.config import get_settings
from src.database.db import Base, engine

settings = get_settings()
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Contacts API with Auth",
    description="REST API для контактів з аутентифікацією, JWT, підтвердженням email та аватарами",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(contacts_router)
app.include_router(users_router)


@app.get("/", tags=["healthcheck"])
def read_root():
    return {"message": "Contacts API with auth is running"}
