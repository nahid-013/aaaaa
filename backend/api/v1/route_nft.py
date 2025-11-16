from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from db.repository import nft as nft_repo
from schemas.nft import (
    NFTCreate,
    NFTResponse,
    NFTListForSale,
    NFTTransferResponse,
    NFTMarketplaceResponse
)
from typing import List
from decimal import Decimal

router = APIRouter()


@router.get("/user/{user_id}", response_model=List[NFTResponse])
async def get_user_nfts(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get all NFTs owned by user"""
    nfts = await nft_repo.get_user_nfts(db, user_id)
    return nfts


@router.get("/{nft_id}", response_model=NFTResponse)
async def get_nft(
    nft_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get NFT by ID"""
    nft = await nft_repo.get_nft_by_id(db, nft_id)
    if not nft:
        raise HTTPException(status_code=404, detail="NFT not found")
    return nft


@router.get("/token/{token_id}", response_model=NFTResponse)
async def get_nft_by_token(
    token_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get NFT by token ID"""
    nft = await nft_repo.get_nft_by_token_id(db, token_id)
    if not nft:
        raise HTTPException(status_code=404, detail="NFT not found")
    return nft


@router.get("/marketplace/listings", response_model=List[NFTResponse])
async def get_marketplace_listings(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Get NFTs listed for sale on marketplace"""
    nfts = await nft_repo.get_marketplace_nfts(db, skip=skip, limit=limit)
    return nfts


@router.post("/mint", response_model=NFTResponse)
async def mint_nft(
    nft_data: NFTCreate,
    db: AsyncSession = Depends(get_db)
):
    """Mint a new NFT"""
    nft = await nft_repo.mint_nft(
        db=db,
        user_id=nft_data.user_id,
        pet_id=nft_data.pet_id,
        token_id=nft_data.token_id,
        contract_address=nft_data.contract_address,
        metadata_uri=nft_data.metadata_uri,
        image_url=nft_data.image_url,
        name=nft_data.name,
        description=nft_data.description,
        attributes=nft_data.attributes
    )
    return nft


@router.post("/{nft_id}/list", response_model=NFTMarketplaceResponse)
async def list_nft_for_sale(
    nft_id: int,
    listing_data: NFTListForSale,
    db: AsyncSession = Depends(get_db)
):
    """List NFT for sale on marketplace"""
    listing = await nft_repo.list_for_sale(
        db=db,
        nft_id=nft_id,
        price_ton=listing_data.price_ton
    )
    if not listing:
        raise HTTPException(status_code=404, detail="NFT not found")
    return listing


@router.post("/{nft_id}/cancel-listing")
async def cancel_nft_listing(
    nft_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Cancel NFT listing"""
    success = await nft_repo.cancel_listing(db=db, nft_id=nft_id)
    if not success:
        raise HTTPException(status_code=404, detail="NFT not found")
    return {"message": "Listing cancelled successfully"}


@router.post("/{nft_id}/buy", response_model=NFTTransferResponse)
async def buy_nft(
    nft_id: int,
    buyer_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Buy NFT from marketplace"""
    transfer = await nft_repo.buy_nft(db=db, nft_id=nft_id, buyer_id=buyer_id)
    if not transfer:
        raise HTTPException(
            status_code=400,
            detail="NFT not available for purchase"
        )
    return transfer


@router.post("/{nft_id}/transfer", response_model=NFTTransferResponse)
async def transfer_nft(
    nft_id: int,
    from_user_id: int,
    to_user_id: int,
    transfer_type: str = "gift",
    price_ton: Decimal = None,
    db: AsyncSession = Depends(get_db)
):
    """Transfer NFT to another user"""
    transfer = await nft_repo.transfer_nft(
        db=db,
        nft_id=nft_id,
        from_user_id=from_user_id,
        to_user_id=to_user_id,
        transfer_type=transfer_type,
        price_ton=price_ton
    )
    if not transfer:
        raise HTTPException(
            status_code=400,
            detail="Transfer failed - NFT not found or ownership mismatch"
        )
    return transfer


@router.get("/{nft_id}/history", response_model=List[NFTTransferResponse])
async def get_nft_history(
    nft_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get NFT transfer history"""
    history = await nft_repo.get_nft_transfer_history(db, nft_id)
    return history
