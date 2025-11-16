from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from db.models.case import Case, UserCase, CaseRarity
from db.models.user import User
from schemas.case import CaseCreate, CaseUpdate
from typing import Optional, List
from datetime import datetime


async def create_case(db: AsyncSession, case_data: CaseCreate) -> Case:
    """Create a new case type"""
    db_case = Case(**case_data.model_dump())
    db.add(db_case)
    await db.flush()
    await db.refresh(db_case)
    return db_case


async def get_case_by_id(db: AsyncSession, case_id: int) -> Optional[Case]:
    """Get case by ID"""
    result = await db.execute(select(Case).where(Case.id == case_id))
    return result.scalar_one_or_none()


async def get_all_cases(db: AsyncSession, active_only: bool = True) -> List[Case]:
    """Get all case types"""
    query = select(Case)
    if active_only:
        query = query.where(Case.is_active == True)
    result = await db.execute(query)
    return list(result.scalars().all())


async def update_case(db: AsyncSession, case_id: int, case_update: CaseUpdate) -> Optional[Case]:
    """Update a case"""
    case = await get_case_by_id(db, case_id)
    if not case:
        return None

    update_data = case_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(case, key, value)

    await db.flush()
    await db.refresh(case)
    return case


async def delete_case(db: AsyncSession, case_id: int) -> bool:
    """Delete a case (soft delete by setting is_active=False)"""
    case = await get_case_by_id(db, case_id)
    if not case:
        return False

    case.is_active = False
    await db.flush()
    return True


# UserCase functions
async def give_case_to_user(
    db: AsyncSession,
    user_id: int,
    case_id: int,
    instant_unlock: bool = False
) -> UserCase:
    """Give a case to a user"""
    case = await get_case_by_id(db, case_id)
    if not case:
        raise ValueError(f"Case {case_id} not found")

    user_case = UserCase(
        user_id=user_id,
        case_id=case_id
    )

    if instant_unlock:
        user_case.instant_unlock()

    db.add(user_case)
    await db.flush()
    await db.refresh(user_case)
    return user_case


async def get_user_case_by_id(db: AsyncSession, user_case_id: int) -> Optional[UserCase]:
    """Get user case by ID with case relationship"""
    result = await db.execute(
        select(UserCase)
        .options(selectinload(UserCase.case))
        .where(UserCase.id == user_case_id)
    )
    return result.scalar_one_or_none()


async def get_user_cases(
    db: AsyncSession,
    user_id: int,
    include_opened: bool = False
) -> List[UserCase]:
    """Get all cases owned by a user"""
    query = select(UserCase).options(selectinload(UserCase.case)).where(
        UserCase.user_id == user_id
    )

    if not include_opened:
        query = query.where(UserCase.is_opened == False)

    result = await db.execute(query.order_by(UserCase.created_at.desc()))
    return list(result.scalars().all())


async def start_unlocking_case(db: AsyncSession, user_case_id: int) -> Optional[UserCase]:
    """Start unlocking a case"""
    user_case = await get_user_case_by_id(db, user_case_id)
    if not user_case:
        return None

    if user_case.is_opened or user_case.is_unlocking:
        return None  # Already opened or unlocking

    user_case.start_unlocking(user_case.case.opening_time_seconds)
    await db.flush()
    await db.refresh(user_case)
    return user_case


async def instant_unlock_case(db: AsyncSession, user_case_id: int) -> Optional[UserCase]:
    """Instantly unlock a case (admin or premium feature)"""
    user_case = await get_user_case_by_id(db, user_case_id)
    if not user_case:
        return None

    if user_case.is_opened:
        return None  # Already opened

    user_case.instant_unlock()
    await db.flush()
    await db.refresh(user_case)
    return user_case


async def mark_case_as_opened(
    db: AsyncSession,
    user_case_id: int,
    pet_id: Optional[int],
    coins_earned: int,
    experience_earned: int
) -> Optional[UserCase]:
    """Mark a case as opened and record rewards"""
    user_case = await get_user_case_by_id(db, user_case_id)
    if not user_case:
        return None

    user_case.is_opened = True
    user_case.opened_at = datetime.utcnow()
    user_case.received_pet_id = pet_id
    user_case.received_coins = coins_earned
    user_case.received_experience = experience_earned

    await db.flush()
    await db.refresh(user_case)
    return user_case


async def get_ready_to_open_cases(db: AsyncSession, user_id: int) -> List[UserCase]:
    """Get all cases that are ready to be opened"""
    user_cases = await get_user_cases(db, user_id, include_opened=False)
    ready_cases = [uc for uc in user_cases if uc.is_ready_to_open]
    return ready_cases
