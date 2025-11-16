"""
Economy Manager - Handles coin burning, minting, and economy tracking
"""
from datetime import datetime, timedelta
from typing import Optional, Dict
from sqlalchemy.orm import Session
from sqlalchemy import func
from db.models.user import User
from db.models.transaction import Transaction, TransactionType, CurrencyType


class EconomyManager:
    """Manages game economy including coin burning and minting"""
    
    @staticmethod
    def burn_coins(
        db: Session,
        user_id: int,
        amount: int,
        reason: str,
        reference_id: Optional[int] = None
    ) -> bool:
        """
        Burn (permanently remove) coins from circulation
        Used for: upgrades, breeding, case opening
        Returns: True if successful
        """
        user = db.query(User).filter(User.id == user_id).first()
        if not user or user.coins < amount:
            return False
        
        # Check if user has enough coins
        if not user.spend_coins(amount):
            return False
        
        # Log transaction as burn
        transaction = Transaction(
            user_id=user_id,
            transaction_type=TransactionType.BURN,
            currency_type=CurrencyType.COINS,
            amount=amount,
            balance_before=user.coins + amount,
            balance_after=user.coins,
            description=f"Burned: {reason}",
            reference_id=reference_id
        )
        db.add(transaction)
        db.commit()
        
        return True
    
    @staticmethod
    def mint_coins(
        db: Session,
        user_id: int,
        amount: int,
        reason: str,
        reference_id: Optional[int] = None
    ) -> bool:
        """
        Mint (create new) coins and add to user balance
        Used for: quest rewards, farming, battles
        Returns: True if successful
        """
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return False
        
        balance_before = user.coins
        user.add_coins(amount)
        
        # Log transaction as mint
        transaction = Transaction(
            user_id=user_id,
            transaction_type=TransactionType.EARN,
            currency_type=CurrencyType.COINS,
            amount=amount,
            balance_before=balance_before,
            balance_after=user.coins,
            description=f"Earned: {reason}",
            reference_id=reference_id
        )
        db.add(transaction)
        db.commit()
        
        return True
    
    @staticmethod
    def burn_premium(
        db: Session,
        user_id: int,
        amount: int,
        reason: str,
        reference_id: Optional[int] = None
    ) -> bool:
        """Burn premium currency"""
        user = db.query(User).filter(User.id == user_id).first()
        if not user or user.premium_currency < amount:
            return False
        
        balance_before = user.premium_currency
        user.premium_currency -= amount
        
        transaction = Transaction(
            user_id=user_id,
            transaction_type=TransactionType.BURN,
            currency_type=CurrencyType.PREMIUM,
            amount=amount,
            balance_before=balance_before,
            balance_after=user.premium_currency,
            description=f"Burned Premium: {reason}",
            reference_id=reference_id
        )
        db.add(transaction)
        db.commit()
        
        return True
    
    @staticmethod
    def mint_premium(
        db: Session,
        user_id: int,
        amount: int,
        reason: str,
        reference_id: Optional[int] = None
    ) -> bool:
        """Mint premium currency"""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return False
        
        balance_before = user.premium_currency
        user.premium_currency += amount
        
        transaction = Transaction(
            user_id=user_id,
            transaction_type=TransactionType.EARN,
            currency_type=CurrencyType.PREMIUM,
            amount=amount,
            balance_before=balance_before,
            balance_after=user.premium_currency,
            description=f"Earned Premium: {reason}",
            reference_id=reference_id
        )
        db.add(transaction)
        db.commit()
        
        return True
    
    @staticmethod
    def get_total_burned(db: Session, currency_type: CurrencyType = CurrencyType.COINS) -> int:
        """Get total amount of currency burned"""
        result = db.query(func.sum(Transaction.amount)).filter(
            Transaction.transaction_type == TransactionType.BURN,
            Transaction.currency_type == currency_type
        ).scalar()
        
        return int(result) if result else 0
    
    @staticmethod
    def get_total_minted(db: Session, currency_type: CurrencyType = CurrencyType.COINS) -> int:
        """Get total amount of currency minted"""
        result = db.query(func.sum(Transaction.amount)).filter(
            Transaction.transaction_type == TransactionType.EARN,
            Transaction.currency_type == currency_type
        ).scalar()
        
        return int(result) if result else 0
    
    @staticmethod
    def get_total_in_circulation(db: Session) -> int:
        """Get total coins currently in user wallets"""
        result = db.query(func.sum(User.coins)).scalar()
        return int(result) if result else 0
    
    @staticmethod
    def get_economy_stats(db: Session) -> Dict:
        """Get comprehensive economy statistics"""
        
        # Coins
        total_coins_minted = EconomyManager.get_total_minted(db, CurrencyType.COINS)
        total_coins_burned = EconomyManager.get_total_burned(db, CurrencyType.COINS)
        coins_in_circulation = EconomyManager.get_total_in_circulation(db)
        
        # Premium
        total_premium_minted = EconomyManager.get_total_minted(db, CurrencyType.PREMIUM)
        total_premium_burned = EconomyManager.get_total_burned(db, CurrencyType.PREMIUM)
        
        # Calculate burn rate (last 24h)
        yesterday = datetime.utcnow() - timedelta(days=1)
        coins_burned_24h = db.query(func.sum(Transaction.amount)).filter(
            Transaction.transaction_type == TransactionType.BURN,
            Transaction.currency_type == CurrencyType.COINS,
            Transaction.created_at >= yesterday
        ).scalar() or 0
        
        coins_minted_24h = db.query(func.sum(Transaction.amount)).filter(
            Transaction.transaction_type == TransactionType.EARN,
            Transaction.currency_type == CurrencyType.COINS,
            Transaction.created_at >= yesterday
        ).scalar() or 0
        
        # User stats
        total_users = db.query(func.count(User.id)).scalar()
        active_users_24h = db.query(func.count(User.id)).filter(
            User.updated_at >= yesterday
        ).scalar()
        
        return {
            "coins": {
                "total_minted": total_coins_minted,
                "total_burned": total_coins_burned,
                "in_circulation": coins_in_circulation,
                "burned_24h": int(coins_burned_24h),
                "minted_24h": int(coins_minted_24h),
                "net_flow_24h": int(coins_minted_24h - coins_burned_24h),
                "burn_rate_percent": round((total_coins_burned / total_coins_minted * 100), 2) if total_coins_minted > 0 else 0
            },
            "premium": {
                "total_minted": total_premium_minted,
                "total_burned": total_premium_burned,
                "burn_rate_percent": round((total_premium_burned / total_premium_minted * 100), 2) if total_premium_minted > 0 else 0
            },
            "users": {
                "total": total_users,
                "active_24h": active_users_24h
            },
            "timestamp": datetime.utcnow().isoformat()
        }
    
    @staticmethod
    def get_user_transaction_history(
        db: Session,
        user_id: int,
        limit: int = 50,
        transaction_type: Optional[TransactionType] = None
    ) -> list:
        """Get user transaction history"""
        query = db.query(Transaction).filter(Transaction.user_id == user_id)
        
        if transaction_type:
            query = query.filter(Transaction.transaction_type == transaction_type)
        
        transactions = query.order_by(Transaction.created_at.desc()).limit(limit).all()
        
        return [{
            "id": t.id,
            "type": t.transaction_type.value,
            "currency": t.currency_type.value,
            "amount": t.amount,
            "balance_before": t.balance_before,
            "balance_after": t.balance_after,
            "description": t.description,
            "created_at": t.created_at.isoformat()
        } for t in transactions]
    
    @staticmethod
    def calculate_upgrade_cost(base_cost: int, current_level: int, multiplier: float = 1.15) -> int:
        """
        Calculate progressive upgrade cost
        Cost increases by multiplier each level
        """
        return int(base_cost * (multiplier ** current_level))
    
    @staticmethod
    def calculate_breeding_cost(parent1_level: int, parent2_level: int, base_cost: int = 1000) -> int:
        """Calculate breeding cost based on parent levels"""
        avg_level = (parent1_level + parent2_level) / 2
        return int(base_cost * (1.1 ** avg_level))
