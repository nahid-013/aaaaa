"""
Season Manager - Handles elemental seasons and bonuses
"""
from datetime import datetime, timedelta
from typing import Optional, Dict
from sqlalchemy.orm import Session
from db.models.element import Element
import random


class SeasonManager:
    """Manages seasonal element bonuses and rotation"""
    
    # Season duration in days
    SEASON_DURATION_DAYS = 14
    
    # Default season boost
    DEFAULT_SEASON_BOOST = 1.25  # 25% bonus
    
    @staticmethod
    def get_current_season(db: Session) -> Optional[Element]:
        """Get currently boosted element"""
        element = db.query(Element).filter(Element.is_season_boosted == True).first()
        return element
    
    @staticmethod
    def rotate_season(db: Session, target_element_id: Optional[int] = None) -> Element:
        """
        Rotate to next season
        If target_element_id is None, picks random element
        Returns: newly boosted element
        """
        # Remove boost from current season
        current_season = db.query(Element).filter(Element.is_season_boosted == True).first()
        if current_season:
            current_season.is_season_boosted = False
            current_season.season_boost_multiplier = 1.0
        
        # Select next element
        if target_element_id:
            next_element = db.query(Element).filter(Element.id == target_element_id).first()
        else:
            # Pick random element (avoid repeating current)
            available_elements = db.query(Element).filter(
                Element.id != (current_season.id if current_season else -1)
            ).all()
            next_element = random.choice(available_elements) if available_elements else None
        
        if next_element:
            next_element.is_season_boosted = True
            next_element.season_boost_multiplier = SeasonManager.DEFAULT_SEASON_BOOST
            next_element.season_started_at = datetime.utcnow()
            next_element.season_ends_at = datetime.utcnow() + timedelta(
                days=SeasonManager.SEASON_DURATION_DAYS
            )
        
        db.commit()
        
        if next_element:
            db.refresh(next_element)
        
        return next_element
    
    @staticmethod
    def check_and_rotate_season(db: Session) -> Optional[Element]:
        """
        Check if season should rotate and rotate if needed
        Called by scheduler or API
        Returns: New season element if rotated, None if no rotation
        """
        current_season = SeasonManager.get_current_season(db)
        
        if not current_season:
            # No season active, start one
            return SeasonManager.rotate_season(db)
        
        # Check if season expired
        if current_season.season_ends_at and datetime.utcnow() >= current_season.season_ends_at:
            return SeasonManager.rotate_season(db)
        
        return None
    
    @staticmethod
    def get_season_info(db: Session) -> Dict:
        """Get current season information"""
        current_season = SeasonManager.get_current_season(db)
        
        if not current_season:
            return {
                "active": False,
                "message": "No active season"
            }
        
        time_remaining = current_season.season_ends_at - datetime.utcnow()
        days_remaining = time_remaining.days
        hours_remaining = time_remaining.seconds // 3600
        
        return {
            "active": True,
            "element": {
                "id": current_season.id,
                "name": current_season.name,
                "color": current_season.color,
                "icon": current_season.icon
            },
            "boost_multiplier": float(current_season.season_boost_multiplier),
            "boost_percent": int((float(current_season.season_boost_multiplier) - 1.0) * 100),
            "started_at": current_season.season_started_at.isoformat() if current_season.season_started_at else None,
            "ends_at": current_season.season_ends_at.isoformat() if current_season.season_ends_at else None,
            "days_remaining": days_remaining,
            "hours_remaining": hours_remaining,
            "total_duration_days": SeasonManager.SEASON_DURATION_DAYS
        }
    
    @staticmethod
    def get_element_effectiveness(db: Session, element_id: int) -> Dict:
        """
        Get element effectiveness including season bonus
        Returns battle multipliers
        """
        element = db.query(Element).filter(Element.id == element_id).first()
        if not element:
            return {}
        
        # Get strong/weak elements
        strong_against = None
        weak_against = None
        
        if element.strong_against:
            strong_against = {
                "id": element.strong_against.id,
                "name": element.strong_against.name
            }
        
        if element.weak_against:
            weak_against = {
                "id": element.weak_against.id,
                "name": element.weak_against.name
            }
        
        return {
            "element": {
                "id": element.id,
                "name": element.name,
                "color": element.color,
                "icon": element.icon
            },
            "is_season_boosted": element.is_season_boosted,
            "base_multiplier": 1.0,
            "season_multiplier": float(element.season_boost_multiplier) if element.is_season_boosted else 1.0,
            "total_multiplier": float(element.current_multiplier),
            "strong_against": strong_against,
            "weak_against": weak_against,
            "damage_vs_strong": 1.5,  # 50% more damage
            "damage_vs_weak": 0.75     # 25% less damage
        }
    
    @staticmethod
    def get_all_elements_status(db: Session) -> list:
        """Get status of all elements including season info"""
        elements = db.query(Element).all()
        current_season = SeasonManager.get_current_season(db)
        
        result = []
        for element in elements:
            result.append({
                "id": element.id,
                "name": element.name,
                "color": element.color,
                "icon": element.icon,
                "is_season_boosted": element.is_season_boosted,
                "boost_multiplier": float(element.season_boost_multiplier),
                "strong_against": element.strong_against.name if element.strong_against else None,
                "weak_against": element.weak_against.name if element.weak_against else None
            })
        
        return result
    
    @staticmethod
    def apply_season_bonus_to_reward(base_reward: int, element_id: int, db: Session) -> int:
        """Apply season bonus to rewards if element is boosted"""
        element = db.query(Element).filter(Element.id == element_id).first()
        if not element or not element.is_season_boosted:
            return base_reward
        
        return int(base_reward * element.season_boost_multiplier)
    
    @staticmethod
    def get_season_history(db: Session, limit: int = 10) -> list:
        """Get history of past seasons (if tracking is implemented)"""
        # This would require a SeasonHistory table
        # For now, return current season only
        current = SeasonManager.get_season_info(db)
        if current.get("active"):
            return [current]
        return []
