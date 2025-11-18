"""
Case System API Routes
Handles case management, giving cases to users, unlocking, and opening
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from db.session import get_db
from db.repository import case as case_repo
from db.repository import user as user_repo
from schemas.case import (
    CaseCreate,
    CaseUpdate,
    CaseResponse,
    UserCaseResponse,
    UserCaseCreate,
    StartUnlockRequest,
    OpenCaseRequest,
    OpenCaseResponse,
    SpeedUpCaseRequest,
    SpeedUpCaseResponse,
    GiveCaseToUserRequest,
    GiveCaseToUserResponse,
    PurchaseCaseRequest,
    PurchaseCaseResponse
)
from game_engine.case_opening_engine import CaseOpeningEngine
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


# ============== ADMIN ENDPOINTS ==============

@router.post("/", response_model=CaseResponse, status_code=status.HTTP_201_CREATED)
async def create_case(
    case_data: CaseCreate,
    admin_user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new case type (Admin only)
    """
    # Verify admin
    admin = await user_repo.get_user_by_id(db, admin_user_id)
    if not admin or not admin.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can create cases"
        )

    new_case = await case_repo.create_case(db, case_data)
    await db.commit()

    logger.info(f"Admin {admin.id} created case: {new_case.name}")
    return new_case


@router.put("/{case_id}", response_model=CaseResponse)
async def update_case(
    case_id: int,
    case_update: CaseUpdate,
    admin_user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Update a case type (Admin only)
    """
    # Verify admin
    admin = await user_repo.get_user_by_id(db, admin_user_id)
    if not admin or not admin.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can update cases"
        )

    updated_case = await case_repo.update_case(db, case_id, case_update)
    if not updated_case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )

    await db.commit()
    return updated_case


@router.delete("/{case_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_case(
    case_id: int,
    admin_user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Soft delete a case (Admin only)
    """
    # Verify admin
    admin = await user_repo.get_user_by_id(db, admin_user_id)
    if not admin or not admin.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can delete cases"
        )

    success = await case_repo.delete_case(db, case_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )

    await db.commit()


@router.post("/give", response_model=GiveCaseToUserResponse)
async def give_cases_to_user(
    request: GiveCaseToUserRequest,
    admin_user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Give cases to a user (Admin only)
    """
    # Verify admin
    admin = await user_repo.get_user_by_id(db, admin_user_id)
    if not admin or not admin.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can give cases to users"
        )

    # Verify user exists
    target_user = await user_repo.get_user_by_id(db, request.user_id)
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {request.user_id} not found"
        )

    # Verify case exists
    case = await case_repo.get_case_by_id(db, request.case_id)
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Case with ID {request.case_id} not found"
        )

    # Give cases to user
    given_count = 0
    for _ in range(request.quantity):
        await case_repo.give_case_to_user(
            db,
            user_id=request.user_id,
            case_id=request.case_id,
            instant_unlock=request.instant_unlock
        )
        given_count += 1

    await db.commit()

    logger.info(
        f"Admin {admin.id} gave {given_count}x {case.name} to user {request.user_id}"
    )

    return GiveCaseToUserResponse(
        success=True,
        message=f"Successfully gave {given_count}x {case.name} to user {target_user.username}",
        user_cases_given=given_count
    )


# ============== PUBLIC ENDPOINTS ==============

@router.get("/", response_model=List[CaseResponse])
async def get_all_cases(
    active_only: bool = True,
    db: AsyncSession = Depends(get_db)
):
    """
    Get all available case types
    """
    cases = await case_repo.get_all_cases(db, active_only=active_only)
    return cases


@router.get("/{case_id}", response_model=CaseResponse)
async def get_case_by_id(
    case_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific case type by ID
    """
    case = await case_repo.get_case_by_id(db, case_id)
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )
    return case


# ============== USER CASE ENDPOINTS ==============

@router.get("/user/{user_id}/cases", response_model=List[UserCaseResponse])
async def get_user_cases(
    user_id: int,
    include_opened: bool = False,
    db: AsyncSession = Depends(get_db)
):
    """
    Get all cases owned by a user
    """
    user_cases = await case_repo.get_user_cases(
        db,
        user_id=user_id,
        include_opened=include_opened
    )

    # Build response with computed fields
    response_cases = []
    for uc in user_cases:
        response_cases.append(UserCaseResponse(
            id=uc.id,
            user_id=uc.user_id,
            case_id=uc.case_id,
            is_unlocking=uc.is_unlocking,
            unlock_started_at=uc.unlock_started_at,
            can_open_at=uc.can_open_at,
            is_opened=uc.is_opened,
            opened_at=uc.opened_at,
            received_pet_id=uc.received_pet_id,
            received_coins=uc.received_coins,
            received_experience=uc.received_experience,
            created_at=uc.created_at,
            updated_at=uc.updated_at,
            is_ready_to_open=uc.is_ready_to_open,
            time_remaining_seconds=uc.time_remaining_seconds,
            case_name=uc.case.name,
            case_rarity=uc.case.rarity.value,
            case_element=uc.case.element.value,
            case_icon_url=uc.case.icon_url
        ))

    return response_cases


@router.get("/user/{user_id}/cases/ready", response_model=List[UserCaseResponse])
async def get_ready_to_open_cases(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get all cases that are ready to be opened
    """
    ready_cases = await case_repo.get_ready_to_open_cases(db, user_id)

    response_cases = []
    for uc in ready_cases:
        response_cases.append(UserCaseResponse(
            id=uc.id,
            user_id=uc.user_id,
            case_id=uc.case_id,
            is_unlocking=uc.is_unlocking,
            unlock_started_at=uc.unlock_started_at,
            can_open_at=uc.can_open_at,
            is_opened=uc.is_opened,
            opened_at=uc.opened_at,
            received_pet_id=uc.received_pet_id,
            received_coins=uc.received_coins,
            received_experience=uc.received_experience,
            created_at=uc.created_at,
            updated_at=uc.updated_at,
            is_ready_to_open=uc.is_ready_to_open,
            time_remaining_seconds=uc.time_remaining_seconds,
            case_name=uc.case.name,
            case_rarity=uc.case.rarity.value,
            case_element=uc.case.element.value,
            case_icon_url=uc.case.icon_url
        ))

    return response_cases


@router.post("/user/{user_id}/unlock/start", response_model=UserCaseResponse)
async def start_unlocking_case(
    user_id: int,
    request: StartUnlockRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Start unlocking a case
    """
    # Get the user case
    user_case = await case_repo.get_user_case_by_id(db, request.user_case_id)
    if not user_case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )

    # Verify ownership
    if user_case.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't own this case"
        )

    # Check if already unlocking or opened
    if user_case.is_opened:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This case has already been opened"
        )

    if user_case.is_unlocking:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This case is already unlocking"
        )

    # Start unlocking
    updated_case = await case_repo.start_unlocking_case(db, request.user_case_id)
    await db.commit()

    logger.info(
        f"User {user_id} started unlocking case {user_case.case.name}"
    )

    return UserCaseResponse(
        id=updated_case.id,
        user_id=updated_case.user_id,
        case_id=updated_case.case_id,
        is_unlocking=updated_case.is_unlocking,
        unlock_started_at=updated_case.unlock_started_at,
        can_open_at=updated_case.can_open_at,
        is_opened=updated_case.is_opened,
        opened_at=updated_case.opened_at,
        received_pet_id=updated_case.received_pet_id,
        received_coins=updated_case.received_coins,
        received_experience=updated_case.received_experience,
        created_at=updated_case.created_at,
        updated_at=updated_case.updated_at,
        is_ready_to_open=updated_case.is_ready_to_open,
        time_remaining_seconds=updated_case.time_remaining_seconds,
        case_name=updated_case.case.name,
        case_rarity=updated_case.case.rarity.value,
        case_element=updated_case.case.element.value,
        case_icon_url=updated_case.case.icon_url
    )


@router.post("/user/{user_id}/open", response_model=OpenCaseResponse)
async def open_case(
    user_id: int,
    request: OpenCaseRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Open a case that is ready to be opened
    """
    # Get the user case
    user_case = await case_repo.get_user_case_by_id(db, request.user_case_id)
    if not user_case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )

    # Verify ownership
    if user_case.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't own this case"
        )

    # Check if already opened
    if user_case.is_opened:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This case has already been opened"
        )

    # Check if ready to open
    if not user_case.is_ready_to_open:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"This case is not ready to open yet. Time remaining: {user_case.time_remaining_seconds} seconds"
        )

    # Get the user
    user = await user_repo.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Open the case using the engine
    pet, coins_earned, experience_earned = await CaseOpeningEngine.open_case(
        db, user_case, user
    )

    if not pet:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate pet from case"
        )

    # Mark case as opened
    await case_repo.mark_case_as_opened(
        db,
        user_case_id=request.user_case_id,
        pet_id=pet.id,
        coins_earned=coins_earned,
        experience_earned=experience_earned
    )

    await db.commit()

    logger.info(
        f"User {user_id} opened {user_case.case.name} and received {pet.name}"
    )

    return OpenCaseResponse(
        success=True,
        message=f"Successfully opened {user_case.case.name}!",
        pet_id=pet.id,
        pet_name=pet.name,
        pet_rarity=pet.species.rarity,
        coins_earned=coins_earned,
        experience_earned=experience_earned
    )


@router.post("/user/{user_id}/speedup", response_model=SpeedUpCaseResponse)
async def speed_up_case(
    user_id: int,
    request: SpeedUpCaseRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Speed up case unlocking using premium currency
    """
    # Get the user case
    user_case = await case_repo.get_user_case_by_id(db, request.user_case_id)
    if not user_case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )

    # Verify ownership
    if user_case.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't own this case"
        )

    # Check if can be sped up
    if not CaseOpeningEngine.can_speed_up(user_case):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This case cannot be sped up (already opened, not unlocking, or already ready)"
        )

    # Get the user
    user = await user_repo.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Calculate cost
    speedup_cost = CaseOpeningEngine.get_speedup_cost(user_case)

    # Check if user has enough premium currency
    if user.premium_currency < speedup_cost:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Not enough premium currency. Need {speedup_cost}, have {user.premium_currency}"
        )

    # Deduct premium currency
    user.spend_premium(speedup_cost)

    # Instantly unlock the case
    updated_case = await case_repo.instant_unlock_case(db, request.user_case_id)

    await db.commit()

    logger.info(
        f"User {user_id} spent {speedup_cost} premium to speed up case {user_case.case.name}"
    )

    return SpeedUpCaseResponse(
        success=True,
        message=f"Successfully sped up case opening for {speedup_cost} premium currency!",
        premium_spent=speedup_cost
    )


@router.post("/purchase", response_model=PurchaseCaseResponse)
async def purchase_case(
    request: PurchaseCaseRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Purchase cases with coins
    """
    # Get the user
    user = await user_repo.get_user_by_id(db, request.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Get the case
    case = await case_repo.get_case_by_id(db, request.case_id)
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )

    if not case.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This case is not available for purchase"
        )

    # Calculate total cost
    total_cost = case.price_coins * request.quantity

    # Check if user has enough coins
    if user.coins < total_cost:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Not enough coins. Need {total_cost}, have {user.coins}"
        )

    # Deduct coins
    user.spend_coins(total_cost)

    # Give cases to user
    for _ in range(request.quantity):
        await case_repo.give_case_to_user(
            db,
            user_id=request.user_id,
            case_id=request.case_id,
            instant_unlock=False
        )

    await db.commit()

    logger.info(
        f"User {user.id} purchased {request.quantity}x {case.name} for {total_cost} coins"
    )

    return PurchaseCaseResponse(
        success=True,
        message=f"Successfully purchased {request.quantity}x {case.name}!",
        cases_purchased=request.quantity,
        coins_spent=total_cost,
        new_balance=user.coins
    )
