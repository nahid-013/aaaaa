"""
Quest Manager - Handles quests, daily missions, and achievements
"""
from datetime import datetime, timedelta
from typing import Optional, List, Dict
from sqlalchemy.orm import Session
from db.models.quest import Quest, UserQuest
from db.models.user import User
from .economy_manager import EconomyManager


class QuestManager:
    """Manages quest system including daily quests"""
    
    # Daily quest reset time (UTC)
    DAILY_RESET_HOUR = 0  # Midnight UTC
    
    @staticmethod
    def get_daily_quests(db: Session, user_id: int) -> List[Dict]:
        """Get today's daily quests for user"""
        # Get or create daily quests for today
        today = datetime.utcnow().date()
        
        # Get all daily quests
        daily_quests = db.query(Quest).filter(
            Quest.quest_type == "daily"
        ).all()
        
        result = []
        for quest in daily_quests:
            # Get or create user quest progress
            user_quest = db.query(UserQuest).filter(
                UserQuest.user_id == user_id,
                UserQuest.quest_id == quest.id,
                UserQuest.created_at >= datetime(today.year, today.month, today.day)
            ).first()
            
            if not user_quest:
                # Create new daily quest for user
                user_quest = UserQuest(
                    user_id=user_id,
                    quest_id=quest.id,
                    progress=0,
                    status="active"
                )
                db.add(user_quest)
                db.commit()
                db.refresh(user_quest)
            
            result.append({
                "id": user_quest.id,
                "quest_id": quest.id,
                "name": quest.name,
                "description": quest.description,
                "type": quest.quest_type.value,
                "difficulty": quest.difficulty.value,
                "progress": user_quest.progress,
                "target": quest.target_count,
                "progress_percent": min(100, int((user_quest.progress / quest.target_count) * 100)),
                "is_completed": user_quest.status == "completed",
                "is_claimed": user_quest.status == "claimed",
                "rewards": {
                    "coins": quest.reward_coins,
                    "premium": quest.reward_premium,
                    "experience": quest.reward_experience
                },
                "expires_at": (datetime(today.year, today.month, today.day) + timedelta(days=1)).isoformat()
            })
        
        return result
    
    @staticmethod
    def update_quest_progress(
        db: Session,
        user_id: int,
        quest_type: str,
        increment: int = 1
    ) -> List[int]:
        """
        Update progress for all active quests of a type
        Returns: List of completed quest IDs
        """
        # Find all active user quests matching the type
        today = datetime.utcnow().date()
        
        user_quests = db.query(UserQuest).join(Quest).filter(
            UserQuest.user_id == user_id,
            UserQuest.status == "active",
            Quest.objective_type == quest_type
        ).all()
        
        completed_quest_ids = []
        
        for user_quest in user_quests:
            # Only update daily quests if created today
            if user_quest.quest.quest_type == "daily":
                if user_quest.created_at.date() != today:
                    continue

            # Update progress
            user_quest.progress += increment

            # Check if completed
            if user_quest.progress >= user_quest.quest.target_count:
                user_quest.status = "completed"
                user_quest.completed_at = datetime.utcnow()
                completed_quest_ids.append(user_quest.id)
        
        db.commit()
        
        return completed_quest_ids
    
    @staticmethod
    def claim_quest_reward(
        db: Session,
        user_quest_id: int
    ) -> Optional[Dict]:
        """Claim quest rewards"""
        user_quest = db.query(UserQuest).filter(UserQuest.id == user_quest_id).first()

        if not user_quest or user_quest.status != "completed":
            return None
        
        quest = user_quest.quest
        
        # Award coins
        if quest.reward_coins > 0:
            EconomyManager.mint_coins(
                db,
                user_quest.user_id,
                quest.reward_coins,
                f"Quest: {quest.name}",
                reference_id=quest.id
            )
        
        # Award premium currency
        if quest.reward_premium > 0:
            EconomyManager.mint_premium(
                db,
                user_quest.user_id,
                quest.reward_premium,
                f"Quest: {quest.name}",
                reference_id=quest.id
            )
        
        # Award experience
        if quest.reward_experience > 0:
            user = db.query(User).filter(User.id == user_quest.user_id).first()
            if user:
                user.add_experience(quest.reward_experience)
        
        # Mark as claimed
        user_quest.status = "claimed"
        user_quest.claimed_at = datetime.utcnow()
        
        db.commit()
        
        return {
            "quest_name": quest.name,
            "rewards": {
                "coins": quest.reward_coins,
                "premium": quest.reward_premium,
                "experience": quest.reward_experience
            }
        }
    
    @staticmethod
    def reset_daily_quests(db: Session) -> int:
        """
        Reset all daily quests (call at midnight UTC)
        Returns: Number of quests reset
        """
        yesterday = datetime.utcnow() - timedelta(days=1)
        
        # Get all unclaimed daily quests from yesterday
        old_quests = db.query(UserQuest).join(Quest).filter(
            Quest.quest_type == "daily",
            UserQuest.created_at < yesterday,
            UserQuest.status != "claimed"
        ).all()

        # Mark as expired
        count = 0
        for quest in old_quests:
            quest.status = "expired"
            count += 1
        
        db.commit()
        
        return count
    
    @staticmethod
    def get_weekly_quests(db: Session, user_id: int) -> List[Dict]:
        """Get this week's quests"""
        week_start = datetime.utcnow() - timedelta(days=datetime.utcnow().weekday())
        
        user_quests = db.query(UserQuest).join(Quest).filter(
            UserQuest.user_id == user_id,
            Quest.quest_type == "weekly",
            UserQuest.created_at >= week_start
        ).all()
        
        result = []
        for uq in user_quests:
            result.append({
                "id": uq.id,
                "name": uq.quest.name,
                "description": uq.quest.description,
                "progress": uq.progress,
                "target": uq.quest.target_count,
                "status": uq.status.value,
                "rewards": {
                    "coins": uq.quest.reward_coins,
                    "premium": uq.quest.reward_premium,
                    "experience": uq.quest.reward_experience
                }
            })
        
        return result
    
    @staticmethod
    def get_story_quests(db: Session, user_id: int) -> List[Dict]:
        """Get story quests (campaign)"""
        user_quests = db.query(UserQuest).join(Quest).filter(
            UserQuest.user_id == user_id,
            Quest.quest_type == "story"
        ).order_by(Quest.id).all()
        
        result = []
        for uq in user_quests:
            result.append({
                "id": uq.id,
                "name": uq.quest.name,
                "description": uq.quest.description,
                "progress": uq.progress,
                "target": uq.quest.target_count,
                "status": uq.status.value,
                "rewards": {
                    "coins": uq.quest.reward_coins,
                    "premium": uq.quest.reward_premium,
                    "experience": uq.quest.reward_experience
                }
            })
        
        return result
    
    @staticmethod
    def create_daily_quests_template(db: Session) -> int:
        """
        Create template daily quests if they don't exist
        Returns: Number of quests created
        """
        daily_quests_templates = [
            {
                "name": "Feed Your Pets",
                "description": "Feed your pets 3 times",
                "objective_type": "feed_pet",
                "target_count": 3,
                "reward_coins": 500,
                "reward_experience": 50,
                "difficulty": "easy"
            },
            {
                "name": "Win Battles",
                "description": "Win 5 battles",
                "objective_type": "win_battle",
                "target_count": 5,
                "reward_coins": 1000,
                "reward_experience": 100,
                "difficulty": "medium"
            },
            {
                "name": "Complete Farming",
                "description": "Complete 1 farming mission",
                "objective_type": "complete_farming",
                "target_count": 1,
                "reward_coins": 750,
                "reward_experience": 75,
                "difficulty": "easy"
            },
            {
                "name": "Level Up Pet",
                "description": "Level up any pet",
                "objective_type": "level_up_pet",
                "target_count": 1,
                "reward_coins": 1500,
                "reward_premium": 5,
                "reward_experience": 200,
                "difficulty": "hard"
            },
            {
                "name": "Play with Pets",
                "description": "Play with your pets 5 times",
                "objective_type": "play_with_pet",
                "target_count": 5,
                "reward_coins": 400,
                "reward_experience": 40,
                "difficulty": "easy"
            }
        ]
        
        count = 0
        for template in daily_quests_templates:
            # Check if quest already exists
            existing = db.query(Quest).filter(
                Quest.name == template["name"],
                Quest.quest_type == "daily"
            ).first()
            
            if not existing:
                quest = Quest(
                    name=template["name"],
                    description=template["description"],
                    quest_type="daily",
                    objective_type=template["objective_type"],
                    target_count=template["target_count"],
                    reward_coins=template["reward_coins"],
                    reward_premium=template.get("reward_premium", 0),
                    reward_experience=template["reward_experience"],
                    difficulty=template["difficulty"]
                )
                db.add(quest)
                count += 1
        
        db.commit()
        return count
    
    @staticmethod
    def get_quest_summary(db: Session, user_id: int) -> Dict:
        """Get summary of all quest types"""
        daily = QuestManager.get_daily_quests(db, user_id)
        
        daily_completed = sum(1 for q in daily if q["is_completed"])
        daily_claimed = sum(1 for q in daily if q["is_claimed"])
        
        return {
            "daily": {
                "total": len(daily),
                "completed": daily_completed,
                "claimed": daily_claimed,
                "available_rewards": daily_completed - daily_claimed
            },
            "all_quests": daily
        }
