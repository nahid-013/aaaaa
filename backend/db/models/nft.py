from sqlalchemy import Column, Integer, String, Boolean, DECIMAL, ForeignKey, TIMESTAMP, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from db.base_class import Base


class NFT(Base):
    """Модель NFT (Non-Fungible Token) для питомцев"""
    __tablename__ = "nfts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    pet_id = Column(Integer, ForeignKey("pets.id", ondelete="SET NULL"), nullable=True)

    # Блокчейн данные
    token_id = Column(String(100), unique=True, nullable=False, index=True)
    contract_address = Column(String(100), nullable=False)
    blockchain_network = Column(String(20), default="TON")

    # Метаданные
    metadata_uri = Column(String(500))  # IPFS или HTTP ссылка
    image_url = Column(String(500))
    name = Column(String(100))
    description = Column(Text)

    # Свойства NFT (JSON)
    attributes = Column(JSONB)  # {strength: 50, rarity: "legendary", element: "fire"}

    # Бонусы NFT
    farm_speed_multiplier = Column(DECIMAL(3, 2), default=1.5)  # Бонус к фарму (1.5x)
    rare_drop_chance_boost = Column(DECIMAL(3, 2), default=1.2)  # Бонус к дропу (1.2x)
    max_energy_boost = Column(Integer, default=50)  # Бонус к энергии (+50)

    # Рыночные данные
    is_listed_for_sale = Column(Boolean, default=False, index=True)
    sale_price_ton = Column(DECIMAL(10, 4), nullable=True)

    # Временные метки
    minted_at = Column(TIMESTAMP, server_default=func.now())
    last_transferred_at = Column(TIMESTAMP, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="nfts")
    pet = relationship("Pet", back_populates="nft", uselist=False)
    marketplace_listings = relationship("NFTMarketplaceListing", back_populates="nft", cascade="all, delete-orphan")
    transfers = relationship("NFTTransfer", back_populates="nft", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<NFT {self.token_id} - {self.name}>"

    @property
    def total_multiplier(self) -> float:
        """Общий множитель всех бонусов NFT"""
        return float(self.farm_speed_multiplier * self.rare_drop_chance_boost)


class NFTMarketplaceListing(Base):
    """Модель листинга NFT на маркетплейсе"""
    __tablename__ = "nft_marketplace_listings"

    id = Column(Integer, primary_key=True, index=True)
    seller_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    nft_id = Column(Integer, ForeignKey("nfts.id", ondelete="CASCADE"), nullable=False, index=True)

    # Цена
    price_ton = Column(DECIMAL(10, 4), nullable=False)

    # Статус
    status = Column(String(20), default="active", index=True)  # active, sold, cancelled

    # Метаданные
    listed_at = Column(TIMESTAMP, server_default=func.now())
    sold_at = Column(TIMESTAMP, nullable=True)
    cancelled_at = Column(TIMESTAMP, nullable=True)
    buyer_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    # Relationships
    seller = relationship("User", foreign_keys=[seller_id], backref="nft_listings")
    buyer = relationship("User", foreign_keys=[buyer_id], backref="nft_purchases")
    nft = relationship("NFT", back_populates="marketplace_listings")

    def __repr__(self):
        return f"<NFTListing {self.id} - {self.status} - {self.price_ton} TON>"

    def mark_as_sold(self, buyer_id: int):
        """Отмечает листинг как проданный"""
        self.status = "sold"
        self.buyer_id = buyer_id
        self.sold_at = func.now()

    def cancel(self):
        """Отменяет листинг"""
        self.status = "cancelled"
        self.cancelled_at = func.now()


class NFTTransfer(Base):
    """Модель истории передачи NFT"""
    __tablename__ = "nft_transfers"

    id = Column(Integer, primary_key=True, index=True)
    nft_id = Column(Integer, ForeignKey("nfts.id"), nullable=False, index=True)
    from_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    to_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Тип передачи
    transfer_type = Column(String(50))  # sale, gift, trade
    price_ton = Column(DECIMAL(10, 4), nullable=True)

    # Блокчейн транзакция
    tx_hash = Column(String(100), nullable=True)

    transferred_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    nft = relationship("NFT", back_populates="transfers")
    from_user = relationship("User", foreign_keys=[from_user_id], backref="nft_transfers_sent")
    to_user = relationship("User", foreign_keys=[to_user_id], backref="nft_transfers_received")

    def __repr__(self):
        return f"<NFTTransfer {self.transfer_type} - {self.nft_id}>"
