import logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s", force=True)

import uvicorn
from fastapi import FastAPI
from app.api import main_router

from contextlib import asynccontextmanager
from app.database.database import async_engine
from app.services.firebase import initialize_firebase
from app.services.kafka_consumer import kafka_consumer


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_firebase()
    await kafka_consumer.start()
    yield
    await kafka_consumer.stop()
    await async_engine.dispose()


app = FastAPI(lifespan=lifespan)
# app = FastAPI()
app.include_router(main_router)


if __name__ == "__main__":
    uvicorn.run("app.main:app", reload=True)