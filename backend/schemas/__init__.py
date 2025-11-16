# Import all schemas for easy access
from schemas.user import (
    UserCreate, UserUpdate, UserResponse, UserStats, UserWallet, ReferralInfo,
    StarterPetOption, StarterPetsResponse, ChooseStarterRequest, ChooseStarterResponse
)
from schemas.element import ElementCreate, ElementUpdate, ElementResponse, ElementWithRelations
from schemas.pet_species import (
    PetSpeciesCreate,
    PetSpeciesUpdate,
    PetSpeciesResponse,
    PetSpeciesStatsAtLevel,
)
from schemas.pet import (
    PetCreate,
    PetUpdate,
    PetCareAction,
    PetFeed,
    PetUpgradeRequest,
    PetResponse,
    PetWithSpecies,
    PetStats,
    PetBattleStats,
    PetListResponse,
)
from schemas.nft import (
    NFTMintRequest,
    NFTListForSale,
    NFTBuyRequest,
    NFTTransferRequest,
    NFTResponse,
    NFTMarketplaceListingResponse,
    NFTMarketplaceListingWithNFT,
    NFTTransferResponse,
)
from schemas.item import (
    ItemCreate,
    ItemUpdate,
    ItemResponse,
    UseItemRequest,
    UserInventoryResponse,
    UserInventoryWithItem,
    InventoryListResponse,
)
from schemas.quest import (
    QuestCreate,
    QuestUpdate,
    QuestResponse,
    UserQuestResponse,
    UserQuestWithQuest,
    StartQuestRequest,
    ClaimQuestRewardRequest,
    QuestProgress,
)
from schemas.farming import (
    FarmMissionCreate,
    FarmMissionResponse,
    StartFarmingRequest,
    ActiveFarmingResponse,
    ClaimFarmingRewardRequest,
    FarmingRewardResponse,
)
from schemas.tournament import (
    TournamentCreate,
    TournamentUpdate,
    TournamentResponse,
    JoinTournamentRequest,
    TournamentParticipantResponse,
    TournamentStandings,
)
from schemas.achievement import (
    AchievementCreate,
    AchievementResponse,
    UserAchievementResponse,
    UserAchievementWithAchievement,
    ClaimAchievementRequest,
    AchievementRewardResponse,
)
from schemas.transaction import (
    TransactionResponse,
    TransactionListResponse,
    TransactionFilter,
)
from schemas.breeding import BreedingCreate, BreedingResponse, BreedingResult
from schemas.battle import BattleCreate, BattleResponse, BattleResult

__all__ = [
    # User
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "UserStats",
    "UserWallet",
    "ReferralInfo",
    "StarterPetOption",
    "StarterPetsResponse",
    "ChooseStarterRequest",
    "ChooseStarterResponse",
    # Element
    "ElementCreate",
    "ElementUpdate",
    "ElementResponse",
    "ElementWithRelations",
    # PetSpecies
    "PetSpeciesCreate",
    "PetSpeciesUpdate",
    "PetSpeciesResponse",
    "PetSpeciesStatsAtLevel",
    # Pet
    "PetCreate",
    "PetUpdate",
    "PetCareAction",
    "PetFeed",
    "PetUpgradeRequest",
    "PetResponse",
    "PetWithSpecies",
    "PetStats",
    "PetBattleStats",
    "PetListResponse",
    # NFT
    "NFTMintRequest",
    "NFTListForSale",
    "NFTBuyRequest",
    "NFTTransferRequest",
    "NFTResponse",
    "NFTMarketplaceListingResponse",
    "NFTMarketplaceListingWithNFT",
    "NFTTransferResponse",
    # Item
    "ItemCreate",
    "ItemUpdate",
    "ItemResponse",
    "UseItemRequest",
    "UserInventoryResponse",
    "UserInventoryWithItem",
    "InventoryListResponse",
    # Quest
    "QuestCreate",
    "QuestUpdate",
    "QuestResponse",
    "UserQuestResponse",
    "UserQuestWithQuest",
    "StartQuestRequest",
    "ClaimQuestRewardRequest",
    "QuestProgress",
    # Farming
    "FarmMissionCreate",
    "FarmMissionResponse",
    "StartFarmingRequest",
    "ActiveFarmingResponse",
    "ClaimFarmingRewardRequest",
    "FarmingRewardResponse",
    # Tournament
    "TournamentCreate",
    "TournamentUpdate",
    "TournamentResponse",
    "JoinTournamentRequest",
    "TournamentParticipantResponse",
    "TournamentStandings",
    # Achievement
    "AchievementCreate",
    "AchievementResponse",
    "UserAchievementResponse",
    "UserAchievementWithAchievement",
    "ClaimAchievementRequest",
    "AchievementRewardResponse",
    # Transaction
    "TransactionResponse",
    "TransactionListResponse",
    "TransactionFilter",
    # Breeding
    "BreedingCreate",
    "BreedingResponse",
    "BreedingResult",
    # Battle
    "BattleCreate",
    "BattleResponse",
    "BattleResult",
]
