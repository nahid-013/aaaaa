from fastapi import APIRouter
from api.v1 import (
    route_user,
    route_pet,
    route_battle,
    route_breeding,
    route_reward,
    route_element,
    route_nft,
    route_item,
    route_quest,
    route_farming,
    route_tournament,
    route_achievement,
    route_game,
    route_solo_run,
    route_admin,
    route_case,
)

api_router = APIRouter()

api_router.include_router(route_user.router, prefix="/users", tags=["users"])
api_router.include_router(route_pet.router, prefix="/pets", tags=["pets"])
api_router.include_router(route_battle.router, prefix="/battles", tags=["battles"])
api_router.include_router(route_breeding.router, prefix="/breeding", tags=["breeding"])
api_router.include_router(route_reward.router, prefix="/rewards", tags=["rewards"])
api_router.include_router(route_element.router, prefix="/elements", tags=["elements"])
api_router.include_router(route_nft.router, prefix="/nfts", tags=["nfts"])
api_router.include_router(route_item.router, prefix="/items", tags=["items"])
api_router.include_router(route_quest.router, prefix="/quests", tags=["quests"])
api_router.include_router(route_farming.router, prefix="/farming", tags=["farming"])
api_router.include_router(route_tournament.router, prefix="/tournaments", tags=["tournaments"])
api_router.include_router(route_achievement.router, prefix="/achievements", tags=["achievements"])
api_router.include_router(route_game.router, prefix="/game", tags=["game-mechanics"])
api_router.include_router(route_solo_run.router, prefix="/solo-runs", tags=["solo-runs"])
api_router.include_router(route_case.router, prefix="/cases", tags=["cases"])
api_router.include_router(route_admin.router, prefix="/admin", tags=["admin"])
