from typing import Optional, Dict, Any
from core.config import settings
from datetime import datetime
import aiohttp
import hashlib
import json


class TONService:
    """Service for interacting with TON blockchain"""

    def __init__(self):
        self.api_key = settings.TON_API_KEY
        self.wallet_address = settings.TON_WALLET_ADDRESS
        self.nft_collection_address = getattr(settings, 'TON_NFT_COLLECTION_ADDRESS', '')
        self.api_base = "https://tonapi.io/v2"
        self.testnet = settings.ENVIRONMENT == "development"

    async def verify_wallet(self, wallet_address: str) -> bool:
        """Verify if a TON wallet address is valid"""
        try:
            async with aiohttp.ClientSession() as session:
                headers = {"Authorization": f"Bearer {self.api_key}"}
                async with session.get(
                    f"{self.api_base}/accounts/{wallet_address}",
                    headers=headers
                ) as response:
                    return response.status == 200
        except Exception as e:
            print(f"Error verifying wallet: {e}")
            return False

    async def get_wallet_balance(self, wallet_address: str) -> Optional[float]:
        """Get balance of a TON wallet"""
        try:
            async with aiohttp.ClientSession() as session:
                headers = {"Authorization": f"Bearer {self.api_key}"}
                async with session.get(
                    f"{self.api_base}/accounts/{wallet_address}",
                    headers=headers
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        # Convert nanotons to TON
                        balance = int(data.get("balance", 0)) / 1_000_000_000
                        return balance
                    return None
        except Exception as e:
            print(f"Error getting balance: {e}")
            return None

    async def send_reward(self, recipient_address: str, amount: float) -> bool:
        """
        Send TON reward to a user
        Note: This is a placeholder. In production, you would:
        1. Use TON SDK to create and sign transaction
        2. Handle gas fees
        3. Implement proper error handling and retry logic
        """
        # In a real implementation, you would:
        # - Create a transaction
        # - Sign it with your wallet's private key
        # - Send it to the network
        # - Wait for confirmation

        # For now, this is a placeholder that simulates the transaction
        print(f"Simulated: Sending {amount} TON to {recipient_address}")
        return True

    async def create_nft(
        self,
        pet_id: int,
        owner_wallet: str,
        metadata: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """
        Create an NFT for a pet

        Args:
            pet_id: ID питомца
            owner_wallet: Адрес кошелька владельца
            metadata: Метаданные NFT (имя, описание, изображение и т.д.)

        Returns:
            Информация о заминченном NFT
        """
        try:
            # Генерируем уникальный token_id
            token_id = f"pet_{pet_id}_{int(datetime.utcnow().timestamp())}"

            # Создаем metadata JSON для NFT
            nft_metadata = {
                "name": metadata.get("name", f"Pet #{pet_id}"),
                "description": metadata.get("description", "Elementa Game Pet NFT"),
                "image": metadata.get("image", ""),
                "attributes": [
                    {"trait_type": "Pet ID", "value": pet_id},
                    {"trait_type": "Species", "value": metadata.get("species", "Unknown")},
                    {"trait_type": "Element", "value": metadata.get("element", "Unknown")},
                    {"trait_type": "Level", "value": metadata.get("level", 1)},
                    {"trait_type": "Generation", "value": metadata.get("generation", 1)},
                    {"trait_type": "Rarity", "value": metadata.get("rarity", "common")},
                    {"trait_type": "Power Level", "value": metadata.get("power_level", 0)},
                    {"trait_type": "Strength", "value": metadata.get("strength", 0)},
                    {"trait_type": "Stamina", "value": metadata.get("stamina", 0)},
                    {"trait_type": "Speed", "value": metadata.get("speed", 0)},
                ]
            }

            # TODO: В продакшене:
            # 1. Загрузить metadata в IPFS
            # 2. Вызвать NFT collection smart contract для минта
            # 3. Дождаться подтверждения транзакции

            # Для разработки возвращаем mock данные
            nft_address = self._generate_nft_address(token_id)

            print(f"Simulated: Creating NFT {token_id} for pet {pet_id}")

            return {
                "token_id": token_id,
                "nft_address": nft_address,
                "owner": owner_wallet,
                "metadata": nft_metadata,
                "metadata_url": f"https://api.elementa.game/nft/{token_id}/metadata.json",
                "collection": self.nft_collection_address,
                "minted_at": datetime.utcnow().isoformat()
            }

        except Exception as e:
            print(f"Error creating NFT: {e}")
            return None

    async def transfer_nft(
        self,
        nft_address: str,
        from_wallet: str,
        to_wallet: str
    ) -> Optional[Dict[str, Any]]:
        """
        Трансфер NFT между кошельками

        Args:
            nft_address: Адрес NFT
            from_wallet: Адрес отправителя
            to_wallet: Адрес получателя

        Returns:
            Информация о транзакции
        """
        try:
            # TODO: В продакшене вызвать NFT transfer method

            print(f"Simulated: Transferring NFT {nft_address} from {from_wallet} to {to_wallet}")

            return {
                "transaction_hash": self._generate_transaction_hash(nft_address, to_wallet),
                "from": from_wallet,
                "to": to_wallet,
                "nft_address": nft_address,
                "status": "completed",
                "timestamp": datetime.utcnow().isoformat()
            }

        except Exception as e:
            print(f"Error transferring NFT: {e}")
            return None

    async def verify_nft_ownership(
        self,
        nft_address: str,
        wallet_address: str
    ) -> bool:
        """
        Проверяет владение NFT

        Args:
            nft_address: Адрес NFT
            wallet_address: Адрес кошелька

        Returns:
            True если кошелек владеет NFT
        """
        try:
            # TODO: В продакшене запросить данные NFT из блокчейна

            # Для разработки возвращаем True
            print(f"Simulated: Verifying NFT {nft_address} ownership for {wallet_address}")
            return True

        except Exception as e:
            print(f"Error verifying NFT ownership: {e}")
            return False

    async def get_user_nfts(self, wallet_address: str) -> list[Dict[str, Any]]:
        """
        Получает все NFT пользователя из коллекции

        Args:
            wallet_address: Адрес кошелька

        Returns:
            Список NFT
        """
        try:
            # TODO: В продакшене запросить все NFT из коллекции

            print(f"Simulated: Getting NFTs for wallet {wallet_address}")
            return []

        except Exception as e:
            print(f"Error getting user NFTs: {e}")
            return []

    def _generate_nft_address(self, token_id: str) -> str:
        """Генерирует адрес NFT (для тестирования)"""
        hash_obj = hashlib.sha256(token_id.encode())
        return f"EQ{hash_obj.hexdigest()[:42]}"

    def _generate_transaction_hash(self, *args) -> str:
        """Генерирует хеш транзакции (для тестирования)"""
        data = "_".join(str(arg) for arg in args)
        hash_obj = hashlib.sha256(data.encode())
        return hash_obj.hexdigest()


# Singleton instance
ton_service = TONService()
