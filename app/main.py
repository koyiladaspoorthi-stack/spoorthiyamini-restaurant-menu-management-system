
from fastapi import FastAPI

from app.database import Base, engine
from app import models
from app.routers import users, categories, dishes


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Restaurant Menu Management System",
    description="Manage restaurant menus with JWT authentication",
    version="1.0.0"
)


app.include_router(users.router)
app.include_router(categories.router)
app.include_router(dishes.router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Restaurant Menu Management System"
    }
