
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Dish, Category, User
from app.schemas import (
    DishCreate,
    DishResponse,
    AvailabilityUpdate
)
from app.auth import get_current_user


router = APIRouter(
    prefix="/dishes",
    tags=["Dishes"]
)


# Create dish

@router.post(
    "/",
    response_model=DishResponse,
    status_code=201
)
def create_dish(
    dish: DishCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    category = db.get(Category, dish.category_id)

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    new_dish = Dish(**dish.model_dump())

    db.add(new_dish)
    db.commit()
    db.refresh(new_dish)

    return new_dish


# Get all dishes with optional filters

@router.get("/", response_model=list[DishResponse])
def get_dishes(
    category_id: int | None = None,
    is_available: bool | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(Dish)

    if category_id is not None:
        query = query.filter(
            Dish.category_id == category_id
        )

    if is_available is not None:
        query = query.filter(
            Dish.is_available == is_available
        )

    return query.all()


# Get dish by ID

@router.get("/{dish_id}", response_model=DishResponse)
def get_dish(
    dish_id: int,
    db: Session = Depends(get_db)
):
    dish = db.get(Dish, dish_id)

    if not dish:
        raise HTTPException(
            status_code=404,
            detail="Dish not found"
        )

    return dish


# Update dish details and price

@router.put("/{dish_id}", response_model=DishResponse)
def update_dish(
    dish_id: int,
    updated_dish: DishCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    dish = db.get(Dish, dish_id)

    if not dish:
        raise HTTPException(
            status_code=404,
            detail="Dish not found"
        )

    category = db.get(
        Category,
        updated_dish.category_id
    )

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    dish.name = updated_dish.name
    dish.description = updated_dish.description
    dish.price = updated_dish.price
    dish.is_available = updated_dish.is_available
    dish.category_id = updated_dish.category_id

    db.commit()
    db.refresh(dish)

    return dish


# Update only dish availability

@router.patch(
    "/{dish_id}/availability",
    response_model=DishResponse
)
def update_availability(
    dish_id: int,
    availability: AvailabilityUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    dish = db.get(Dish, dish_id)

    if not dish:
        raise HTTPException(
            status_code=404,
            detail="Dish not found"
        )

    dish.is_available = availability.is_available

    db.commit()
    db.refresh(dish)

    return dish


# Delete dish

@router.delete("/{dish_id}")
def delete_dish(
    dish_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    dish = db.get(Dish, dish_id)

    if not dish:
        raise HTTPException(
            status_code=404,
            detail="Dish not found"
        )

    db.delete(dish)
    db.commit()

    return {
        "message": "Dish deleted successfully"
    }
