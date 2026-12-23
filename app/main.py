from fastapi import FastAPI
from app.routes import tasks

app = FastAPI(
    title="Task Manager API",
    description="FastAPI + MongoDB + Docker CRUD Project",
    version="1.0.0",
    openapi_tags=[
        {
            "name": "Tasks",
            "description": "Task CRUD operations"
        }
    ]
)

app.include_router(tasks.router)

@app.get("/", tags=["Tasks"])
async def home():
    return {"message": "Task Manager API is running"}

@app.get("/health", tags=["Tasks"])
async def health():
    return {"status": "healthy"}