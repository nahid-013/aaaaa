from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from db.repository import tournament as tournament_repo
from schemas.tournament import (
    TournamentCreate,
    TournamentResponse,
    TournamentParticipantResponse,
    JoinTournamentRequest,
    UpdateParticipantResultRequest
)
from typing import List
from decimal import Decimal

router = APIRouter()


@router.get("/", response_model=List[TournamentResponse])
async def get_active_tournaments(
    db: AsyncSession = Depends(get_db)
):
    """Get all active tournaments"""
    tournaments = await tournament_repo.get_active_tournaments(db)
    return tournaments


@router.get("/upcoming", response_model=List[TournamentResponse])
async def get_upcoming_tournaments(
    db: AsyncSession = Depends(get_db)
):
    """Get upcoming tournaments"""
    tournaments = await tournament_repo.get_upcoming_tournaments(db)
    return tournaments


@router.get("/registration-open", response_model=List[TournamentResponse])
async def get_open_registration_tournaments(
    db: AsyncSession = Depends(get_db)
):
    """Get tournaments with open registration"""
    tournaments = await tournament_repo.get_tournaments_with_open_registration(db)
    return tournaments


@router.get("/{tournament_id}", response_model=TournamentResponse)
async def get_tournament(
    tournament_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get tournament by ID"""
    tournament = await tournament_repo.get_tournament_by_id(db, tournament_id)
    if not tournament:
        raise HTTPException(status_code=404, detail="Tournament not found")
    return tournament


@router.get("/{tournament_id}/participants", response_model=List[TournamentParticipantResponse])
async def get_tournament_participants(
    tournament_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get tournament participants"""
    participants = await tournament_repo.get_tournament_participants(db, tournament_id)
    return participants


@router.post("/", response_model=TournamentResponse)
async def create_tournament(
    tournament_data: TournamentCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new tournament (admin only)"""
    tournament = await tournament_repo.create_tournament(
        db=db,
        name=tournament_data.name,
        description=tournament_data.description,
        entry_fee_coins=tournament_data.entry_fee_coins,
        **tournament_data.model_dump(exclude={"name", "description", "entry_fee_coins"}, exclude_unset=True)
    )
    return tournament


@router.post("/{tournament_id}/join", response_model=TournamentParticipantResponse)
async def join_tournament(
    tournament_id: int,
    join_data: JoinTournamentRequest,
    db: AsyncSession = Depends(get_db)
):
    """Join a tournament"""
    participant = await tournament_repo.join_tournament(
        db=db,
        tournament_id=tournament_id,
        user_id=join_data.user_id,
        pet_id=join_data.pet_id
    )
    if not participant:
        raise HTTPException(status_code=400, detail="Failed to join tournament")
    return participant


@router.put("/participant/{participant_id}/result", response_model=TournamentParticipantResponse)
async def update_participant_result(
    participant_id: int,
    result_data: UpdateParticipantResultRequest,
    db: AsyncSession = Depends(get_db)
):
    """Update tournament participant result (admin only)"""
    participant = await tournament_repo.update_participant_result(
        db=db,
        participant_id=participant_id,
        placement=result_data.placement,
        total_wins=result_data.total_wins,
        total_losses=result_data.total_losses
    )
    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found")
    return participant


@router.post("/participant/{participant_id}/award", response_model=TournamentParticipantResponse)
async def award_participant_prize(
    participant_id: int,
    coins: int,
    ton: Decimal,
    db: AsyncSession = Depends(get_db)
):
    """Award prize to tournament participant (admin only)"""
    participant = await tournament_repo.award_prize(
        db=db,
        participant_id=participant_id,
        coins=coins,
        ton=ton
    )
    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found")
    return participant


@router.post("/{tournament_id}/complete")
async def complete_tournament(
    tournament_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Complete a tournament (admin only)"""
    success = await tournament_repo.complete_tournament(db, tournament_id)
    if not success:
        raise HTTPException(status_code=404, detail="Tournament not found")
    return {"message": "Tournament completed"}
