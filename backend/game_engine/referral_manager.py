"""
Referral Manager - Handles referral system
"""
from typing import Optional, Dict, List
from sqlalchemy.orm import Session
from db.models.user import User
from .economy_manager import EconomyManager
import string
import random


class ReferralManager:
    """Manages referral system"""
    
    # Referral rewards
    REFERRER_REWARD_COINS = 500  # Reward for inviter
    REFEREE_REWARD_COINS = 1000  # Reward for invited
    REFERRER_COMMISSION_PERCENT = 5  # 5% of referee's earnings
    
    @staticmethod
    def generate_referral_code(length: int = 8) -> str:
        """Generate unique referral code"""
        characters = string.ascii_uppercase + string.digits
        return ''.join(random.choices(characters, k=length))
    
    @staticmethod
    def create_referral_code(db: Session, user_id: int) -> Optional[str]:
        """Create referral code for user"""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return None
        
        if user.referral_code:
            return user.referral_code  # Already has code
        
        # Generate unique code
        while True:
            code = ReferralManager.generate_referral_code()
            existing = db.query(User).filter(User.referral_code == code).first()
            if not existing:
                break
        
        user.referral_code = code
        db.commit()
        
        return code
    
    @staticmethod
    def apply_referral_code(
        db: Session,
        user_id: int,
        referral_code: str
    ) -> Dict:
        """
        Apply referral code when user signs up
        Returns: Status and rewards
        """
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return {"success": False, "error": "User not found"}
        
        # Check if already referred
        if user.referred_by:
            return {"success": False, "error": "Already used a referral code"}
        
        # Find referrer
        referrer = db.query(User).filter(User.referral_code == referral_code).first()
        if not referrer:
            return {"success": False, "error": "Invalid referral code"}
        
        # Can't refer yourself
        if referrer.id == user_id:
            return {"success": False, "error": "Cannot use your own referral code"}
        
        # Apply referral
        user.referred_by = referrer.id
        
        # Reward referee (new user)
        EconomyManager.mint_coins(
            db,
            user_id,
            ReferralManager.REFEREE_REWARD_COINS,
            f"Referral bonus from {referrer.username or referrer.telegram_id}"
        )
        
        # Reward referrer
        EconomyManager.mint_coins(
            db,
            referrer.id,
            ReferralManager.REFERRER_REWARD_COINS,
            f"Referral bonus for inviting {user.username or user.telegram_id}"
        )
        
        # Update referrer stats
        referrer.referral_count += 1
        referrer.referral_rewards += ReferralManager.REFERRER_REWARD_COINS
        
        db.commit()
        
        return {
            "success": True,
            "referee_reward": ReferralManager.REFEREE_REWARD_COINS,
            "referrer_reward": ReferralManager.REFERRER_REWARD_COINS,
            "referrer_name": referrer.username or referrer.first_name
        }
    
    @staticmethod
    def get_referral_stats(db: Session, user_id: int) -> Dict:
        """Get user's referral statistics"""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return {}
        
        # Ensure user has referral code
        if not user.referral_code:
            ReferralManager.create_referral_code(db, user_id)
            db.refresh(user)
        
        # Get referred users
        referrals = db.query(User).filter(User.referred_by == user_id).all()
        
        # Calculate total commission earned
        total_commission = user.referral_rewards
        
        referred_users = []
        for ref in referrals:
            referred_users.append({
                "id": ref.id,
                "username": ref.username or ref.first_name,
                "level": ref.level,
                "joined_at": ref.created_at.isoformat()
            })
        
        return {
            "referral_code": user.referral_code,
            "total_referrals": user.referral_count,
            "total_rewards": total_commission,
            "commission_rate": f"{ReferralManager.REFERRER_COMMISSION_PERCENT}%",
            "referee_bonus": ReferralManager.REFEREE_REWARD_COINS,
            "referrer_bonus": ReferralManager.REFERRER_REWARD_COINS,
            "referred_users": referred_users
        }
    
    @staticmethod
    def award_commission(
        db: Session,
        referee_id: int,
        amount: int
    ) -> bool:
        """
        Award commission to referrer when referee earns coins
        Called after referee completes quest, battle, etc.
        """
        referee = db.query(User).filter(User.id == referee_id).first()
        if not referee or not referee.referred_by:
            return False
        
        referrer = db.query(User).filter(User.id == referee.referred_by).first()
        if not referrer:
            return False
        
        # Calculate commission
        commission = int(amount * (ReferralManager.REFERRER_COMMISSION_PERCENT / 100))
        
        if commission > 0:
            # Award to referrer
            EconomyManager.mint_coins(
                db,
                referrer.id,
                commission,
                f"Referral commission from {referee.username or referee.telegram_id}"
            )
            
            referrer.referral_rewards += commission
            db.commit()
            
            return True
        
        return False
    
    @staticmethod
    def get_top_referrers(db: Session, limit: int = 10) -> List[Dict]:
        """Get leaderboard of top referrers"""
        top_users = db.query(User).order_by(
            User.referral_count.desc()
        ).limit(limit).all()
        
        result = []
        for idx, user in enumerate(top_users, 1):
            result.append({
                "rank": idx,
                "username": user.username or user.first_name or f"User{user.telegram_id}",
                "referral_count": user.referral_count,
                "total_rewards": user.referral_rewards,
                "level": user.level
            })
        
        return result
