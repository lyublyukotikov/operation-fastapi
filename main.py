from fastapi import FastAPI
from app.api.v1.operations import router as operation_router
from app.api.v1.wallets import router as wallet_router
from app.api.v1.user import router as user_router
from app.database import Base, engine
from fastapi.staticfiles import StaticFiles

app = FastAPI()

app.include_router(operation_router, prefix="/api/v1", tags=["operations"])
app.include_router(wallet_router, prefix="/api/v1", tags=["wallet"])
app.include_router(user_router, prefix="/api/v1", tags=["user"])
Base.metadata.create_all(bind=engine)

app.mount("/static", StaticFiles(directory="app/static"), name="static")