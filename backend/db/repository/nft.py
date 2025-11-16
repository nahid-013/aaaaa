from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from typing import Optional, List
from decimal import Decimal
from db.models.nft import NFT, NFTMarketplaceListing, NFTTransfer


async def create_nft(
    db: AsyncSession,
    user_id: int,
    pet_id: int,
    token_id: str,
    contract_address: str,
    metadata_uri: str,
    image_url: str,
    name: str,
    description: str,
    attributes: dict
) -> NFT:
    """Создать NFT"""
    nft = NFT(
        user_id=user_id,
        pet_id=pet_id,
        token_id=token_id,
        contract_address=contract_address,
        metadata_uri=metadata_uri,
        image_url=image_url,
        name=name,
        description=description,
        attributes=attributes
    )
    db.add(nft)
    await db.flush()
    await db.refresh(nft)
    return nft


async def get_nft_by_id(db: AsyncSession, nft_id: int) -> Optional[NFT]:
    """Получить NFT по ID"""
    result = await db.execute(select(NFT).where(NFT.id == nft_id))
    return result.scalar_one_or_none()


async def get_nft_by_token_id(db: AsyncSession, token_id: str) -> Optional[NFT]:
    """Получить NFT по token_id"""
    result = await db.execute(select(NFT).where(NFT.token_id == token_id))
    return result.scalar_one_or_none()


async def get_user_nfts(db: AsyncSession, user_id: int) -> List[NFT]:
    """Получить все NFT пользователя"""
    result = await db.execute(select(NFT).where(NFT.user_id == user_id))
    return list(result.scalars().all())


async def get_marketplace_nfts(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100
) -> List[NFT]:
    """Получить NFT на продажу"""
    result = await db.execute(
        select(NFT)
        .where(NFT.is_listed_for_sale == True)
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def mint_nft(
    db: AsyncSession,
    user_id: int,
    pet_id: int,
    token_id: str,
    contract_address: str,
    metadata_uri: str,
    image_url: str,
    name: str,
    description: str,
    attributes: dict
) -> NFT:
    """Минтить NFT"""
    nft = await create_nft(
        db=db,
        user_id=user_id,
        pet_id=pet_id,
        token_id=token_id,
        contract_address=contract_address,
        metadata_uri=metadata_uri,
        image_url=image_url,
        name=name,
        description=description,
        attributes=attributes
    )
    return nft


async def list_for_sale(
    db: AsyncSession,
    nft_id: int,
    price_ton: Decimal
) -> Optional[NFTMarketplaceListing]:
    """Выставить NFT на продажу"""
    nft = await get_nft_by_id(db, nft_id)
    if not nft:
        return None

    nft.is_listed_for_sale = True
    nft.sale_price_ton = price_ton

    listing = NFTMarketplaceListing(
        seller_id=nft.user_id,
        nft_id=nft_id,
        price_ton=price_ton,
        status="active"
    )
    db.add(listing)
    await db.flush()
    await db.refresh(listing)
    return listing


async def cancel_listing(db: AsyncSession, nft_id: int) -> bool:
    """Отменить продажу NFT"""
    nft = await get_nft_by_id(db, nft_id)
    if not nft:
        return False

    nft.is_listed_for_sale = False
    nft.sale_price_ton = None

    # Отменить активные листинги
    await db.execute(
        update(NFTMarketplaceListing)
        .where(
            NFTMarketplaceListing.nft_id == nft_id,
            NFTMarketplaceListing.status == "active"
        )
        .values(status="cancelled")
    )

    await db.flush()
    return True


async def buy_nft(
    db: AsyncSession,
    nft_id: int,
    buyer_id: int
) -> Optional[NFTTransfer]:
    """Купить NFT"""
    nft = await get_nft_by_id(db, nft_id)
    if not nft or not nft.is_listed_for_sale:
        return None

    seller_id = nft.user_id
    price_ton = nft.sale_price_ton

    # Передать владение
    nft.user_id = buyer_id
    nft.is_listed_for_sale = False
    nft.sale_price_ton = None

    # Обновить листинг
    result = await db.execute(
        select(NFTMarketplaceListing).where(
            NFTMarketplaceListing.nft_id == nft_id,
            NFTMarketplaceListing.status == "active"
        )
    )
    listing = result.scalar_one_or_none()

    if listing:
        listing.status = "sold"
        listing.buyer_id = buyer_id

    # Создать запись передачи
    transfer = NFTTransfer(
        nft_id=nft_id,
        from_user_id=seller_id,
        to_user_id=buyer_id,
        transfer_type="sale",
        price_ton=price_ton
    )
    db.add(transfer)
    await db.flush()
    await db.refresh(transfer)
    return transfer


async def transfer_nft(
    db: AsyncSession,
    nft_id: int,
    from_user_id: int,
    to_user_id: int,
    transfer_type: str = "gift",
    price_ton: Optional[Decimal] = None
) -> Optional[NFTTransfer]:
    """Передать NFT другому пользователю"""
    nft = await get_nft_by_id(db, nft_id)
    if not nft or nft.user_id != from_user_id:
        return None

    nft.user_id = to_user_id

    transfer = NFTTransfer(
        nft_id=nft_id,
        from_user_id=from_user_id,
        to_user_id=to_user_id,
        transfer_type=transfer_type,
        price_ton=price_ton
    )
    db.add(transfer)
    await db.flush()
    await db.refresh(transfer)
    return transfer


async def get_nft_transfer_history(
    db: AsyncSession,
    nft_id: int
) -> List[NFTTransfer]:
    """Получить историю передачи NFT"""
    result = await db.execute(
        select(NFTTransfer)
        .where(NFTTransfer.nft_id == nft_id)
        .order_by(NFTTransfer.created_at.desc())
    )
    return list(result.scalars().all())
