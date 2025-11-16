from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from db.repository import user as user_repo


async def get_admin_user(user_id: int, db: AsyncSession = Depends(get_db)):
    """
    Dependency to verify that a user is an admin.
    Raises 403 Forbidden if the user is not an admin.
    """
    user = await user_repo.get_user_by_id(db, user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    if not user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )

    return user
