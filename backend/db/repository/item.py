from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List
from db.models.item import Item, UserInventory


async def create_item(
    db: AsyncSession,
    name: str,
    item_type: str,
    description: str,
    price_coins: int,
    **kwargs
) -> Item:
    """Создать предмет"""
    item = Item(
        name=name,
        item_type=item_type,
        description=description,
        price_coins=price_coins,
        **kwargs
    )
    db.add(item)
    await db.flush()
    await db.refresh(item)
    return item


async def get_item_by_id(db: AsyncSession, item_id: int) -> Optional[Item]:
    """Получить предмет по ID"""
    result = await db.execute(select(Item).where(Item.id == item_id))
    return result.scalar_one_or_none()


async def get_all_items(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100
) -> List[Item]:
    """Получить все предметы"""
    result = await db.execute(select(Item).offset(skip).limit(limit))
    return list(result.scalars().all())


async def get_items_by_type(db: AsyncSession, item_type: str) -> List[Item]:
    """Получить предметы по типу"""
    result = await db.execute(select(Item).where(Item.item_type == item_type))
    return list(result.scalars().all())


async def get_items_by_rarity(db: AsyncSession, rarity: str) -> List[Item]:
    """Получить предметы по редкости"""
    result = await db.execute(select(Item).where(Item.rarity == rarity))
    return list(result.scalars().all())


async def get_user_inventory(
    db: AsyncSession,
    user_id: int
) -> List[UserInventory]:
    """Получить инвентарь пользователя"""
    result = await db.execute(
        select(UserInventory).where(UserInventory.user_id == user_id)
    )
    return list(result.scalars().all())


async def get_inventory_item(
    db: AsyncSession,
    user_id: int,
    item_id: int
) -> Optional[UserInventory]:
    """Получить конкретный предмет из инвентаря"""
    result = await db.execute(
        select(UserInventory).where(
            UserInventory.user_id == user_id,
            UserInventory.item_id == item_id
        )
    )
    return result.scalar_one_or_none()


async def add_to_inventory(
    db: AsyncSession,
    user_id: int,
    item_id: int,
    quantity: int = 1
) -> UserInventory:
    """Добавить предмет в инвентарь"""
    inventory_item = await get_inventory_item(db, user_id, item_id)

    if inventory_item:
        # Увеличить количество
        inventory_item.quantity += quantity
        await db.flush()
        await db.refresh(inventory_item)
    else:
        # Создать новый
        inventory_item = UserInventory(
            user_id=user_id,
            item_id=item_id,
            quantity=quantity
        )
        db.add(inventory_item)
        await db.flush()
        await db.refresh(inventory_item)

    return inventory_item


async def remove_from_inventory(
    db: AsyncSession,
    user_id: int,
    item_id: int,
    quantity: int = 1
) -> bool:
    """Удалить предмет из инвентаря"""
    inventory_item = await get_inventory_item(db, user_id, item_id)
    if not inventory_item or inventory_item.quantity < quantity:
        return False

    inventory_item.quantity -= quantity

    if inventory_item.quantity <= 0:
        await db.delete(inventory_item)

    await db.flush()
    return True


async def use_item(
    db: AsyncSession,
    user_id: int,
    item_id: int,
    pet_id: Optional[int] = None
) -> Optional[dict]:
    """Использовать предмет"""
    inventory_item = await get_inventory_item(db, user_id, item_id)
    if not inventory_item or inventory_item.quantity < 1:
        return None

    item = await get_item_by_id(db, item_id)
    if not item:
        return None

    # Применить эффект предмета
    result = {
        "item_id": item_id,
        "effect_type": item.effect_type,
        "effect_value": item.effect_value
    }

    # Уменьшить количество
    await remove_from_inventory(db, user_id, item_id, 1)

    return result


async def has_item(
    db: AsyncSession,
    user_id: int,
    item_id: int,
    quantity: int = 1
) -> bool:
    """Проверить наличие предмета"""
    inventory_item = await get_inventory_item(db, user_id, item_id)
    if not inventory_item:
        return False
    return inventory_item.quantity >= quantity
