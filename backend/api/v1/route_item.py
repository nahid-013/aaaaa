from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from db.repository import item as item_repo
from schemas.item import ItemCreate, ItemResponse, InventoryResponse
from typing import List

router = APIRouter()


@router.get("/", response_model=List[ItemResponse])
async def get_all_items(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Get all items"""
    items = await item_repo.get_all_items(db, skip=skip, limit=limit)
    return items


@router.get("/{item_id}", response_model=ItemResponse)
async def get_item(
    item_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get item by ID"""
    item = await item_repo.get_item_by_id(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@router.get("/type/{item_type}", response_model=List[ItemResponse])
async def get_items_by_type(
    item_type: str,
    db: AsyncSession = Depends(get_db)
):
    """Get items by type"""
    items = await item_repo.get_items_by_type(db, item_type)
    return items


@router.get("/rarity/{rarity}", response_model=List[ItemResponse])
async def get_items_by_rarity(
    rarity: str,
    db: AsyncSession = Depends(get_db)
):
    """Get items by rarity"""
    items = await item_repo.get_items_by_rarity(db, rarity)
    return items


@router.get("/user/{user_id}/inventory", response_model=List[InventoryResponse])
async def get_user_inventory(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get user's inventory"""
    inventory = await item_repo.get_user_inventory(db, user_id)
    return inventory


@router.post("/", response_model=ItemResponse)
async def create_item(
    item_data: ItemCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new item (admin only)"""
    item = await item_repo.create_item(
        db=db,
        name=item_data.name,
        item_type=item_data.item_type,
        description=item_data.description,
        price_coins=item_data.price_coins,
        **item_data.model_dump(exclude={"name", "item_type", "description", "price_coins"}, exclude_unset=True)
    )
    return item


@router.post("/user/{user_id}/add", response_model=InventoryResponse)
async def add_item_to_inventory(
    user_id: int,
    item_id: int,
    quantity: int = 1,
    db: AsyncSession = Depends(get_db)
):
    """Add item to user's inventory"""
    inventory_item = await item_repo.add_to_inventory(
        db=db,
        user_id=user_id,
        item_id=item_id,
        quantity=quantity
    )
    return inventory_item


@router.post("/user/{user_id}/remove")
async def remove_item_from_inventory(
    user_id: int,
    item_id: int,
    quantity: int = 1,
    db: AsyncSession = Depends(get_db)
):
    """Remove item from user's inventory"""
    success = await item_repo.remove_from_inventory(
        db=db,
        user_id=user_id,
        item_id=item_id,
        quantity=quantity
    )
    if not success:
        raise HTTPException(
            status_code=400,
            detail="Not enough items or item not found in inventory"
        )
    return {"message": "Item removed successfully"}


@router.post("/user/{user_id}/use")
async def use_item(
    user_id: int,
    item_id: int,
    pet_id: int = None,
    db: AsyncSession = Depends(get_db)
):
    """Use an item"""
    result = await item_repo.use_item(
        db=db,
        user_id=user_id,
        item_id=item_id,
        pet_id=pet_id
    )
    if not result:
        raise HTTPException(
            status_code=400,
            detail="Item not found in inventory or insufficient quantity"
        )
    return result


@router.get("/user/{user_id}/has/{item_id}")
async def check_has_item(
    user_id: int,
    item_id: int,
    quantity: int = 1,
    db: AsyncSession = Depends(get_db)
):
    """Check if user has item"""
    has_item = await item_repo.has_item(
        db=db,
        user_id=user_id,
        item_id=item_id,
        quantity=quantity
    )
    return {"has_item": has_item}
