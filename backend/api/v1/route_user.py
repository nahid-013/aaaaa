from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.session import get_db
from db.repository import user as user_repo
from db.repository import pet as pet_repo
from db.models.transaction import Transaction
from db.models.pet_species import PetSpecies
from db.models.element import Element
from schemas.user import (
    UserCreate,
    UserUpdate,
    UserResponse,
    WalletLinkRequest,
    WalletUnlinkResponse,
    DonationRequest,
    DonationResponse,
    StarterPetsResponse,
    StarterPetOption,
    ChooseStarterRequest,
    ChooseStarterResponse
)
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/", response_model=UserResponse)
async def create_user(
    user: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new user (usually called on first Telegram login)"""
    logger.info(f"Creating user with telegram_id: {user.telegram_id} (type: {type(user.telegram_id)})")

    # Check if user already exists
    existing_user = await user_repo.get_user_by_telegram_id(db, user.telegram_id)
    if existing_user:
        logger.info(f"User with telegram_id {user.telegram_id} already exists, returning existing user")
        return existing_user

    new_user = await user_repo.create_user(db, user)
    logger.info(f"Created new user with id: {new_user.id}, telegram_id: {new_user.telegram_id}")
    return new_user


@router.get("/starter-pets", response_model=StarterPetsResponse)
async def get_starter_pets(db: AsyncSession = Depends(get_db)):
    """Get 4 starter pet options for new players"""

    # Get all elements
    elements_result = await db.execute(select(Element).limit(4))
    elements = list(elements_result.scalars().all())

    if len(elements) < 4:
        raise HTTPException(
            status_code=500,
            detail="Not enough elements configured. Please run seed_db.py"
        )

    # Get starter species (common rarity)
    species_result = await db.execute(
        select(PetSpecies)
        .where(PetSpecies.rarity == "common")
        .limit(4)
    )
    starter_species = list(species_result.scalars().all())

    if len(starter_species) < 4:
        raise HTTPException(
            status_code=500,
            detail="Not enough starter species configured. Please run seed_db.py"
        )

    # Create 4 starter options (one for each element)
    options = []
    for i in range(4):
        species = starter_species[i % len(starter_species)]
        element = elements[i]

        options.append(StarterPetOption(
            species_id=species.id,
            species_name=species.name,
            element_id=element.id,
            element_name=element.name,
            description=f"A {element.name} type {species.name}",
            image_url=species.image_url,
            base_stats={
                "strength": species.base_strength,
                "stamina": species.base_stamina,
                "speed": species.base_speed,
                "health": species.base_health
            }
        ))

    return StarterPetsResponse(options=options)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get user by ID"""
    user = await user_repo.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.get("/telegram/{telegram_id}", response_model=UserResponse)
async def get_user_by_telegram(
    telegram_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get user by Telegram ID"""
    logger.info(f"Looking up user with telegram_id: {telegram_id} (type: {type(telegram_id)})")
    user = await user_repo.get_user_by_telegram_id(db, telegram_id)
    if not user:
        logger.warning(f"User with telegram_id {telegram_id} not found")
        raise HTTPException(status_code=404, detail="User not found")
    logger.info(f"Found user with id: {user.id}, telegram_id: {user.telegram_id}")
    return user


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update user information"""
    user = await user_repo.update_user(db, user_id, user_update)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.post("/{user_id}/wallet/link", response_model=UserResponse)
async def link_wallet(
    user_id: int,
    wallet_request: WalletLinkRequest,
    db: AsyncSession = Depends(get_db)
):
    """Link TON wallet to user account"""
    user = await user_repo.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.ton_wallet_address:
        raise HTTPException(
            status_code=400,
            detail="Wallet already linked. Please unlink first before linking a new wallet."
        )

    updated_user = await user_repo.link_wallet(db, user_id, wallet_request.wallet_address)
    await db.commit()

    return updated_user


@router.post("/{user_id}/wallet/unlink", response_model=WalletUnlinkResponse)
async def unlink_wallet(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Unlink TON wallet from user account"""
    user = await user_repo.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if not user.ton_wallet_address:
        raise HTTPException(status_code=400, detail="No wallet linked to this account")

    updated_user = await user_repo.unlink_wallet(db, user_id)
    await db.commit()

    return WalletUnlinkResponse(
        success=True,
        message="Wallet successfully unlinked",
        user=updated_user
    )


@router.post("/{user_id}/donate", response_model=DonationResponse)
async def donate_tokens(
    user_id: int,
    donation: DonationRequest,
    db: AsyncSession = Depends(get_db)
):
    """Donate TON tokens to the game (tracked for leaderboards/rewards)"""
    user = await user_repo.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if not user.ton_wallet_address:
        raise HTTPException(
            status_code=400,
            detail="Please link your TON wallet first to donate"
        )

    # Record the donation in user's TON balance
    balance_before = user.ton_balance
    updated_user = await user_repo.add_ton_balance(db, user_id, donation.amount)
    balance_after = updated_user.ton_balance

    # Create transaction record
    transaction = Transaction.create_transaction(
        user_id=user_id,
        transaction_type="earn",  # Donation counts as earning
        currency_type="ton",
        amount=int(donation.amount * 1000000),  # Convert to nanotons for storage
        balance_before=int(balance_before * 1000000),
        balance_after=int(balance_after * 1000000),
        reason="donation",
        reference_type="donation",
        reference_id=None
    )

    db.add(transaction)
    await db.commit()
    await db.refresh(transaction)

    return DonationResponse(
        success=True,
        message=f"Thank you for your donation of {donation.amount} TON!",
        amount=donation.amount,
        new_balance=balance_after,
        transaction_id=transaction.id
    )


@router.post("/{user_id}/choose-starter", response_model=ChooseStarterResponse)
async def choose_starter_pet(
    user_id: int,
    choice: ChooseStarterRequest,
    db: AsyncSession = Depends(get_db)
):
    """Choose starter pet for a new player"""

    # Verify user exists
    user = await user_repo.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Check if user already has pets
    existing_pets = await pet_repo.get_user_pets(db, user_id)
    if existing_pets:
        raise HTTPException(
            status_code=400,
            detail="You already have a pet! Starter pet can only be chosen once."
        )

    # Verify species exists and is common
    species_result = await db.execute(
        select(PetSpecies).where(PetSpecies.id == choice.species_id)
    )
    species = species_result.scalar_one_or_none()

    if not species:
        raise HTTPException(status_code=404, detail="Species not found")

    if species.rarity != "common":
        raise HTTPException(
            status_code=400,
            detail="Only common species can be chosen as starter pets"
        )

    # Verify element exists
    element_result = await db.execute(
        select(Element).where(Element.id == choice.element_id)
    )
    element = element_result.scalar_one_or_none()

    if not element:
        raise HTTPException(status_code=404, detail="Element not found")

    # Create the pet
    from schemas.pet import PetCreate
    pet_data = PetCreate(
        name=choice.pet_name,
        species_id=choice.species_id,
        element_id=choice.element_id
    )

    new_pet = await pet_repo.create_pet(db, user_id, pet_data, generation=1)
    await db.commit()
    await db.refresh(new_pet)

    logger.info(f"User {user_id} chose starter pet: {choice.pet_name} (species={choice.species_id}, element={choice.element_id})")

    return ChooseStarterResponse(
        success=True,
        message=f"Congratulations! {choice.pet_name} is now your companion!",
        pet_id=new_pet.id,
        pet_name=new_pet.name
    )
