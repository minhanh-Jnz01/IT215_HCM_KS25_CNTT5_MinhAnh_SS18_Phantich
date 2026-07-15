from fastapi import FastAPI

from database import Base, engine
import models

from routers.course_router import router

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(router)


@app.get("/")
def home():
    return {
        "message": "Course Management API"
    }