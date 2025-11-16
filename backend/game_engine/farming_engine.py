"""
Farming Engine - Логика фарминга и заработка ресурсов

Реализует:
- Расчет наград от фарм-миссий
- Бонусы от стихий и характеристик
- NFT множители
- Эффективность питомцев
"""

import random
from typing import Dict, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class PetFarmingStats:
    """Характеристики питомца для фарминга"""
    pet_id: int
    stamina: int
    element: str
    effectiveness: float  # 0.0 - 1.0 (зависит от сытости и настроения)
    level: int
    is_nft: bool = False
    nft_multiplier: float = 1.0


@dataclass
class FarmMissionConfig:
    """Конфигурация фарм-миссии"""
    mission_id: int
    name: str
    duration_minutes: int
    base_coins_min: int
    base_coins_max: int
    base_experience: int
    required_stamina: int
    energy_cost: int
    element_bonus: Optional[str] = None  # Предпочтительная стихия для бонуса
    element_bonus_multiplier: float = 1.5


class FarmingEngine:
    """Движок системы фарминга"""

    # Базовые константы
    MIN_EFFECTIVENESS = 0.5  # Минимальная эффективность (50%)
    STAMINA_BONUS_THRESHOLD = 10  # Каждые 10 выносливости = +10% к наградам
    LEVEL_BONUS_MULTIPLIER = 0.05  # 5% за каждый уровень
    NFT_BASE_MULTIPLIER = 1.5  # x1.5 награды для NFT питомцев

    # Бонусы за премиум статус
    PREMIUM_MULTIPLIER = 1.25

    def __init__(self):
        pass

    def calculate_stamina_bonus(self, stamina: int) -> float:
        """
        Рассчитывает бонус от выносливости

        Каждые 10 выносливости дают +10% к наградам
        """
        return 1.0 + (stamina / (self.STAMINA_BONUS_THRESHOLD * 10))

    def calculate_level_bonus(self, level: int) -> float:
        """Рассчитывает бонус от уровня питомца"""
        return 1.0 + (level * self.LEVEL_BONUS_MULTIPLIER)

    def calculate_element_bonus(
        self,
        pet_element: str,
        mission: FarmMissionConfig
    ) -> float:
        """
        Рассчитывает бонус от совпадения стихии питомца и миссии
        """
        if mission.element_bonus and pet_element == mission.element_bonus:
            return mission.element_bonus_multiplier
        return 1.0

    def calculate_effectiveness_penalty(self, effectiveness: float) -> float:
        """
        Рассчитывает штраф/бонус от эффективности питомца

        Эффективность зависит от сытости и настроения
        """
        # Ограничиваем минимальную эффективность
        effectiveness = max(self.MIN_EFFECTIVENESS, effectiveness)
        return effectiveness

    def calculate_farming_rewards(
        self,
        pet: PetFarmingStats,
        mission: FarmMissionConfig,
        is_premium: bool = False
    ) -> Dict[str, int]:
        """
        Рассчитывает награды за фарм-миссию

        Returns:
            Словарь с наградами {coins, experience}
        """
        # Базовая награда монетами (случайная в диапазоне)
        base_coins = random.randint(mission.base_coins_min, mission.base_coins_max)
        base_exp = mission.base_experience

        # Бонус от выносливости
        stamina_bonus = self.calculate_stamina_bonus(pet.stamina)

        # Бонус от уровня
        level_bonus = self.calculate_level_bonus(pet.level)

        # Бонус от стихии
        element_bonus = self.calculate_element_bonus(pet.element, mission)

        # Эффективность (состояние питомца)
        effectiveness = self.calculate_effectiveness_penalty(pet.effectiveness)

        # NFT множитель
        nft_multiplier = pet.nft_multiplier if pet.is_nft else 1.0

        # Премиум бонус
        premium_multiplier = self.PREMIUM_MULTIPLIER if is_premium else 1.0

        # Итоговые награды
        total_coins = int(
            base_coins *
            stamina_bonus *
            level_bonus *
            element_bonus *
            effectiveness *
            nft_multiplier *
            premium_multiplier
        )

        total_exp = int(
            base_exp *
            stamina_bonus *
            level_bonus *
            effectiveness
        )

        # Добавляем рандом ±5%
        total_coins = int(total_coins * random.uniform(0.95, 1.05))
        total_exp = int(total_exp * random.uniform(0.95, 1.05))

        return {
            "coins": total_coins,
            "experience": total_exp
        }

    def estimate_farming_rewards(
        self,
        pet: PetFarmingStats,
        mission: FarmMissionConfig,
        is_premium: bool = False
    ) -> Dict[str, Dict[str, int]]:
        """
        Оценивает минимальные и максимальные награды до начала фарминга

        Returns:
            {"min": {coins, exp}, "max": {coins, exp}, "avg": {coins, exp}}
        """
        # Рассчитываем все бонусы
        stamina_bonus = self.calculate_stamina_bonus(pet.stamina)
        level_bonus = self.calculate_level_bonus(pet.level)
        element_bonus = self.calculate_element_bonus(pet.element, mission)
        effectiveness = self.calculate_effectiveness_penalty(pet.effectiveness)
        nft_multiplier = pet.nft_multiplier if pet.is_nft else 1.0
        premium_multiplier = self.PREMIUM_MULTIPLIER if is_premium else 1.0

        # Общий множитель
        total_multiplier = (
            stamina_bonus *
            level_bonus *
            element_bonus *
            effectiveness *
            nft_multiplier *
            premium_multiplier
        )

        # Минимальные награды
        min_coins = int(mission.base_coins_min * total_multiplier * 0.95)
        min_exp = int(mission.base_experience * stamina_bonus * level_bonus * effectiveness * 0.95)

        # Максимальные награды
        max_coins = int(mission.base_coins_max * total_multiplier * 1.05)
        max_exp = int(mission.base_experience * stamina_bonus * level_bonus * effectiveness * 1.05)

        # Средние награды
        avg_coins = (min_coins + max_coins) // 2
        avg_exp = (min_exp + max_exp) // 2

        return {
            "min": {"coins": min_coins, "experience": min_exp},
            "max": {"coins": max_coins, "experience": max_exp},
            "avg": {"coins": avg_coins, "experience": avg_exp}
        }

    def calculate_farming_duration(
        self,
        base_duration_minutes: int,
        pet: PetFarmingStats,
        is_premium: bool = False
    ) -> timedelta:
        """
        Рассчитывает длительность фарм-миссии

        Премиум пользователи получают -20% ко времени
        """
        duration = base_duration_minutes

        # Премиум бонус - быстрее фарминг
        if is_premium:
            duration = int(duration * 0.8)

        return timedelta(minutes=duration)

    def can_start_farming(
        self,
        pet: PetFarmingStats,
        mission: FarmMissionConfig,
        current_energy: int
    ) -> tuple[bool, str]:
        """
        Проверяет возможность начать фарминг

        Returns:
            (можно начать, причина отказа)
        """
        # Проверка энергии
        if current_energy < mission.energy_cost:
            return False, f"Недостаточно энергии. Нужно: {mission.energy_cost}, есть: {current_energy}"

        # Проверка выносливости
        if pet.stamina < mission.required_stamina:
            return False, f"Недостаточно выносливости. Нужно: {mission.required_stamina}, есть: {pet.stamina}"

        # Проверка эффективности
        if pet.effectiveness < self.MIN_EFFECTIVENESS:
            return False, f"Питомец слишком голоден или устал (эффективность < {self.MIN_EFFECTIVENESS * 100}%)"

        return True, "OK"

    def calculate_mission_difficulty(self, mission: FarmMissionConfig) -> str:
        """
        Определяет сложность миссии на основе требований

        Returns:
            "easy", "medium", "hard", "extreme"
        """
        # Рассчитываем сложность на основе требований
        difficulty_score = (
            mission.required_stamina +
            (mission.energy_cost * 2) +
            (mission.duration_minutes / 10)
        )

        if difficulty_score < 50:
            return "easy"
        elif difficulty_score < 100:
            return "medium"
        elif difficulty_score < 150:
            return "hard"
        else:
            return "extreme"

    def calculate_efficiency_rating(
        self,
        pet: PetFarmingStats,
        mission: FarmMissionConfig
    ) -> float:
        """
        Рассчитывает эффективность питомца для данной миссии (0-100)

        Показывает насколько хорошо питомец подходит для миссии
        """
        # Базовая оценка
        rating = 50.0

        # Бонус за выносливость
        if pet.stamina >= mission.required_stamina:
            stamina_excess = pet.stamina - mission.required_stamina
            rating += min(20, stamina_excess / 2)

        # Бонус за уровень
        rating += min(15, pet.level)

        # Бонус за совпадение стихии
        if mission.element_bonus and pet.element == mission.element_bonus:
            rating += 10

        # Бонус за NFT
        if pet.is_nft:
            rating += 5

        # Штраф за низкую эффективность
        if pet.effectiveness < 0.8:
            rating -= (0.8 - pet.effectiveness) * 30

        return min(100.0, max(0.0, rating))

    def get_recommended_missions(
        self,
        pet: PetFarmingStats,
        available_missions: list[FarmMissionConfig],
        current_energy: int
    ) -> list[tuple[FarmMissionConfig, float]]:
        """
        Возвращает рекомендуемые миссии для питомца

        Returns:
            Список (миссия, рейтинг эффективности) отсортированный по рейтингу
        """
        recommendations = []

        for mission in available_missions:
            # Проверяем возможность начать
            can_start, _ = self.can_start_farming(pet, mission, current_energy)
            if not can_start:
                continue

            # Рассчитываем эффективность
            efficiency = self.calculate_efficiency_rating(pet, mission)
            recommendations.append((mission, efficiency))

        # Сортируем по эффективности
        recommendations.sort(key=lambda x: x[1], reverse=True)

        return recommendations
