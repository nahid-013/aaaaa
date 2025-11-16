from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from db.repository import element as element_repo
from schemas.element import ElementCreate, ElementResponse, ElementUpdate
from typing import List
from datetime import datetime

router = APIRouter()


@router.get("/", response_model=List[ElementResponse])
async def get_all_elements(
    db: AsyncSession = Depends(get_db)
):
    """Get all elements"""
    elements = await element_repo.get_all_elements(db)
    return elements


@router.get("/{element_id}", response_model=ElementResponse)
async def get_element(
    element_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get element by ID"""
    element = await element_repo.get_element_by_id(db, element_id)
    if not element:
        raise HTTPException(status_code=404, detail="Element not found")
    return element


@router.get("/name/{name}", response_model=ElementResponse)
async def get_element_by_name(
    name: str,
    db: AsyncSession = Depends(get_db)
):
    """Get element by name"""
    element = await element_repo.get_element_by_name(db, name)
    if not element:
        raise HTTPException(status_code=404, detail="Element not found")
    return element


@router.get("/season/active", response_model=List[ElementResponse])
async def get_active_season_elements(
    db: AsyncSession = Depends(get_db)
):
    """Get elements with active seasonal bonus"""
    elements = await element_repo.get_active_season_elements(db)
    return elements


@router.post("/", response_model=ElementResponse)
async def create_element(
    element: ElementCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new element (admin only)"""
    new_element = await element_repo.create_element(
        db=db,
        name=element.name,
        description=element.description,
        strong_against_id=element.strong_against_id,
        weak_against_id=element.weak_against_id
    )
    return new_element


@router.put("/{element_id}", response_model=ElementResponse)
async def update_element(
    element_id: int,
    element_update: ElementUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update element (admin only)"""
    element = await element_repo.update_element(
        db=db,
        element_id=element_id,
        **element_update.model_dump(exclude_unset=True)
    )
    if not element:
        raise HTTPException(status_code=404, detail="Element not found")
    return element


@router.post("/{element_id}/season/activate", response_model=ElementResponse)
async def activate_season(
    element_id: int,
    multiplier: float,
    start_date: datetime,
    end_date: datetime,
    db: AsyncSession = Depends(get_db)
):
    """Activate seasonal bonus for element (admin only)"""
    element = await element_repo.activate_season(
        db=db,
        element_id=element_id,
        multiplier=multiplier,
        start_date=start_date,
        end_date=end_date
    )
    if not element:
        raise HTTPException(status_code=404, detail="Element not found")
    return element


@router.post("/{element_id}/season/deactivate", response_model=ElementResponse)
async def deactivate_season(
    element_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Deactivate seasonal bonus for element (admin only)"""
    element = await element_repo.deactivate_season(db=db, element_id=element_id)
    if not element:
        raise HTTPException(status_code=404, detail="Element not found")
    return element
