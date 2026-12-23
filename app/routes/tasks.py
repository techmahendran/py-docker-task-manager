
from fastapi import APIRouter, HTTPException, status
from bson import ObjectId
from datetime import datetime, timezone

from app.database import tasks_collection
from app.models import TaskCreate, TaskUpdate, TaskResponse

router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"]
)


def serialize_task(task):
    return {
        "id": str(task["_id"]),
        "title": task["title"],
        "description": task.get("description"),
        "completed": task["completed"],
        "created_at": task["created_at"],
        "updated_at": task["updated_at"]
    }


# CREATE TASK
@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED
)
def create_task(task: TaskCreate):

    now = datetime.now(timezone.utc)

    task_data = task.model_dump()

    task_data["created_at"] = now
    task_data["updated_at"] = now

    result = tasks_collection.insert_one(task_data)

    new_task = tasks_collection.find_one(
        {"_id": result.inserted_id}
    )

    return serialize_task(new_task)


# GET ALL TASKS
@router.get("/", response_model=list[TaskResponse])
def get_tasks():

    tasks = tasks_collection.find().sort(
        "created_at", -1
    )

    return [serialize_task(task) for task in tasks]


# GET SINGLE TASK
@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: str):

    if not ObjectId.is_valid(task_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid task ID"
        )

    task = tasks_collection.find_one(
        {"_id": ObjectId(task_id)}
    )

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return serialize_task(task)


# UPDATE TASK
@router.put("/{task_id}", response_model=TaskResponse)
def update_task(task_id: str, task: TaskUpdate):

    if not ObjectId.is_valid(task_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid task ID"
        )

    update_data = task.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )

    update_data["updated_at"] = datetime.now(timezone.utc)

    result = tasks_collection.update_one(
        {"_id": ObjectId(task_id)},
        {"$set": update_data}
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    updated_task = tasks_collection.find_one(
        {"_id": ObjectId(task_id)}
    )

    return serialize_task(updated_task)


# DELETE TASK
@router.delete("/{task_id}")
def delete_task(task_id: str):

    if not ObjectId.is_valid(task_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid task ID"
        )

    result = tasks_collection.delete_one(
        {"_id": ObjectId(task_id)}
    )

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {
        "message": "Task deleted successfully",
        "task_id": task_id
    }
