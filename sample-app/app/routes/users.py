
from fastapi import APIRouter, HTTPException

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

users = [
    {"id": 1, "name": "John"},
    {"id": 2, "name": "Alex"}
]


@router.get("/")
def get_users():
    return {
        "users": users
    }


@router.get("/{user_id}")
def get_user(user_id: int):
    for user in users:
        if user["id"] == user_id:
            return user

    raise HTTPException(
        status_code=404,
        detail="User not found"
    )
