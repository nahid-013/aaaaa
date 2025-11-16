# Importing all models for Alembic migrations and ORM
from db.models.user import User
from db.models.element import Element
from db.models.pet_species import PetSpecies
from db.models.pet import Pet, PetRarity, PetElement
from db.models.pet_skill import PetSkill, PetLearnedSkill, PetUpgrade
from db.models.quest import Quest, UserQuest, QuestDifficulty, QuestStatus
from db.models.battle import Battle, BattleParticipant, BattleStatus
from db.models.breeding import Breeding, BreedingStatus
from db.models.case import Case, UserCase, CaseRarity
from db.models.reward import DailyReward
from db.models.nft import NFT, NFTMarketplaceListing, NFTTransfer
from db.models.item import Item, UserInventory
from db.models.farming import FarmMission, ActiveFarming, FarmingStatus
from db.models.achievement import Achievement, UserAchievement
from db.models.transaction import Transaction, TransactionType, CurrencyType
from db.models.tournament import Tournament, TournamentParticipant
from db.models.collection import Collection, UserCollection, BonusType

__all__ = [
    # User
    "User",
    # Pet System
    "Element",
    "PetSpecies",
    "Pet",
    "PetRarity",
    "PetElement",
    "PetSkill",
    "PetLearnedSkill",
    "PetUpgrade",
    # Quest System
    "Quest",
    "UserQuest",
    "QuestDifficulty",
    "QuestStatus",
    # Battle System
    "Battle",
    "BattleParticipant",
    "BattleStatus",
    # Breeding
    "Breeding",
    "BreedingStatus",
    # Cases
    "Case",
    "UserCase",
    "CaseRarity",
    # Rewards
    "DailyReward",
    # NFT System
    "NFT",
    "NFTMarketplaceListing",
    "NFTTransfer",
    # Items
    "Item",
    "UserInventory",
    # Farming
    "FarmMission",
    "ActiveFarming",
    "FarmingStatus",
    # Achievements
    "Achievement",
    "UserAchievement",
    # Transactions
    "Transaction",
    "TransactionType",
    "CurrencyType",
    # Tournaments
    "Tournament",
    "TournamentParticipant",
    # Collections
    "Collection",
    "UserCollection",
    "BonusType",
]
