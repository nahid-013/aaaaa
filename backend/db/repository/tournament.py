from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List
from decimal import Decimal
from db.models.tournament import Tournament, TournamentParticipant


async def create_tournament(
    db: AsyncSession,
    name: str,
    description: str,
    entry_fee_coins: int,
    **kwargs
) -> Tournament:
    """Создать турнир"""
    tournament = Tournament(
        name=name,
        description=description,
        entry_fee_coins=entry_fee_coins,
        **kwargs
    )
    db.add(tournament)
    await db.flush()
    await db.refresh(tournament)
    return tournament


async def get_tournament_by_id(db: AsyncSession, tournament_id: int) -> Optional[Tournament]:
    """Получить турнир по ID"""
    result = await db.execute(select(Tournament).where(Tournament.id == tournament_id))
    return result.scalar_one_or_none()


async def get_active_tournaments(db: AsyncSession) -> List[Tournament]:
    """Получить активные турниры"""
    result = await db.execute(select(Tournament).where(Tournament.status == "active"))
    return list(result.scalars().all())


async def get_upcoming_tournaments(db: AsyncSession) -> List[Tournament]:
    """Получить предстоящие турниры"""
    result = await db.execute(select(Tournament).where(Tournament.status == "upcoming"))
    return list(result.scalars().all())


async def get_tournaments_with_open_registration(db: AsyncSession) -> List[Tournament]:
    """Получить турниры с открытой регистрацией"""
    result = await db.execute(
        select(Tournament).where(Tournament.status.in_(["upcoming", "registration"]))
    )
    return list(result.scalars().all())


async def join_tournament(
    db: AsyncSession,
    tournament_id: int,
    user_id: int,
    pet_id: int
) -> Optional[TournamentParticipant]:
    """Присоединиться к турниру"""
    # Проверить, не участвует ли уже
    result = await db.execute(
        select(TournamentParticipant).where(
            TournamentParticipant.tournament_id == tournament_id,
            TournamentParticipant.user_id == user_id
        )
    )
    existing = result.scalar_one_or_none()

    if existing:
        return existing

    participant = TournamentParticipant(
        tournament_id=tournament_id,
        user_id=user_id,
        pet_id=pet_id
    )
    db.add(participant)
    await db.flush()
    await db.refresh(participant)
    return participant


async def get_tournament_participants(
    db: AsyncSession,
    tournament_id: int
) -> List[TournamentParticipant]:
    """Получить участников турнира"""
    result = await db.execute(
        select(TournamentParticipant)
        .where(TournamentParticipant.tournament_id == tournament_id)
        .order_by(TournamentParticipant.placement)
    )
    return list(result.scalars().all())


async def update_participant_result(
    db: AsyncSession,
    participant_id: int,
    placement: int,
    total_wins: int,
    total_losses: int
) -> Optional[TournamentParticipant]:
    """Обновить результат участника"""
    result = await db.execute(
        select(TournamentParticipant).where(TournamentParticipant.id == participant_id)
    )
    participant = result.scalar_one_or_none()

    if not participant:
        return None

    participant.placement = placement
    participant.total_wins = total_wins
    participant.total_losses = total_losses

    await db.flush()
    await db.refresh(participant)
    return participant


async def award_prize(
    db: AsyncSession,
    participant_id: int,
    coins: int,
    ton: Decimal
) -> Optional[TournamentParticipant]:
    """Выдать приз участнику"""
    result = await db.execute(
        select(TournamentParticipant).where(TournamentParticipant.id == participant_id)
    )
    participant = result.scalar_one_or_none()

    if not participant:
        return None

    participant.prize_won_coins = coins
    participant.prize_won_ton = ton

    await db.flush()
    await db.refresh(participant)
    return participant


async def complete_tournament(
    db: AsyncSession,
    tournament_id: int
) -> bool:
    """Завершить турнир"""
    tournament = await get_tournament_by_id(db, tournament_id)
    if not tournament:
        return False

    tournament.status = "completed"
    await db.flush()
    return True
