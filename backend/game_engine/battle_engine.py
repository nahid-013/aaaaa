"""
Battle Engine - Центральная логика боевой системы

Реализует:
- Расчет урона с учетом стихий
- Пошаговую симуляцию боя
- Систему критических ударов
- Влияние навыков питомцев
"""

import random
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from enum import Enum


class BattleAction(str, Enum):
    ATTACK = "attack"
    CRITICAL = "critical"
    DODGE = "dodge"
    SKILL = "skill"
    DEFEATED = "defeated"


@dataclass
class PetBattleStats:
    """Боевые характеристики питомца"""
    pet_id: int
    name: str
    element: str
    health: float
    max_health: int
    strength: int
    speed: int
    stamina: int
    power_level: int
    effectiveness: float = 1.0


@dataclass
class BattleEvent:
    """Событие боя"""
    round: int
    attacker_id: int
    defender_id: int
    action: BattleAction
    damage: int
    message: str
    attacker_health: float
    defender_health: float


class BattleEngine:
    """Движок боевой системы"""

    # Таблица преимуществ стихий
    ELEMENT_ADVANTAGES = {
        "fire": {"earth": 1.5, "air": 0.75, "water": 0.5},
        "water": {"fire": 1.5, "earth": 0.75, "air": 0.5},
        "earth": {"air": 1.5, "water": 0.75, "fire": 0.5},
        "air": {"water": 1.5, "fire": 0.75, "earth": 0.5},
        "ether": {},  # Нейтральная стихия
    }

    # Шанс критического удара базовый (%)
    BASE_CRIT_CHANCE = 15
    # Множитель критического урона
    CRIT_MULTIPLIER = 2.0
    # Шанс уклонения базовый (%)
    BASE_DODGE_CHANCE = 10

    def __init__(self):
        self.battle_log: List[BattleEvent] = []
        self.round_number = 0

    def calculate_element_modifier(self, attacker_element: str, defender_element: str) -> float:
        """Рассчитывает модификатор урона от стихий"""
        if attacker_element in self.ELEMENT_ADVANTAGES:
            return self.ELEMENT_ADVANTAGES[attacker_element].get(defender_element, 1.0)
        return 1.0

    def calculate_damage(
        self,
        attacker: PetBattleStats,
        defender: PetBattleStats
    ) -> Tuple[int, bool, bool]:
        """
        Рассчитывает урон от атаки

        Returns:
            (урон, критический удар?, уклонение?)
        """
        # Проверка уклонения (зависит от скорости защитника)
        dodge_chance = self.BASE_DODGE_CHANCE + (defender.speed / 10)
        if random.random() * 100 < dodge_chance:
            return 0, False, True

        # Базовый урон = сила * эффективность атакующего
        base_damage = attacker.strength * attacker.effectiveness

        # Модификатор стихий
        element_mod = self.calculate_element_modifier(attacker.element, defender.element)

        # Защита (выносливость снижает урон)
        defense_reduction = 1 - (defender.stamina / 200)  # Макс. 50% снижения урона
        defense_reduction = max(0.5, defense_reduction)  # Минимум 50% урона проходит

        # Проверка критического удара (зависит от скорости атакующего)
        crit_chance = self.BASE_CRIT_CHANCE + (attacker.speed / 10)
        is_critical = random.random() * 100 < crit_chance
        crit_mod = self.CRIT_MULTIPLIER if is_critical else 1.0

        # Итоговый урон
        damage = base_damage * element_mod * defense_reduction * crit_mod

        # Добавляем рандом ±10%
        damage *= random.uniform(0.9, 1.1)

        return int(damage), is_critical, False

    def simulate_round(
        self,
        team1_pets: List[PetBattleStats],
        team2_pets: List[PetBattleStats]
    ) -> List[BattleEvent]:
        """Симулирует один раунд боя"""
        self.round_number += 1
        events = []

        # Собираем всех живых питомцев
        all_pets = [
            (pet, 1) for pet in team1_pets if pet.health > 0
        ] + [
            (pet, 2) for pet in team2_pets if pet.health > 0
        ]

        # Сортируем по скорости (быстрые ходят первыми)
        all_pets.sort(key=lambda x: x[0].speed, reverse=True)

        # Каждый питомец атакует
        for attacker, team in all_pets:
            if attacker.health <= 0:
                continue

            # Выбираем случайную цель из вражеской команды
            if team == 1:
                targets = [p for p in team2_pets if p.health > 0]
            else:
                targets = [p for p in team1_pets if p.health > 0]

            if not targets:
                break

            defender = random.choice(targets)

            # Рассчитываем урон
            damage, is_crit, is_dodge = self.calculate_damage(attacker, defender)

            # Применяем урон
            if not is_dodge:
                defender.health = max(0, defender.health - damage)

            # Определяем действие
            if is_dodge:
                action = BattleAction.DODGE
                message = f"{defender.name} уклонился от атаки {attacker.name}!"
            elif is_crit:
                action = BattleAction.CRITICAL
                message = f"{attacker.name} нанес критический удар {defender.name} на {damage} урона!"
            else:
                action = BattleAction.ATTACK
                message = f"{attacker.name} атаковал {defender.name} на {damage} урона"

            # Проверка поражения
            if defender.health <= 0:
                message += f" {defender.name} повержен!"
                action = BattleAction.DEFEATED

            # Записываем событие
            event = BattleEvent(
                round=self.round_number,
                attacker_id=attacker.pet_id,
                defender_id=defender.pet_id,
                action=action,
                damage=damage,
                message=message,
                attacker_health=attacker.health,
                defender_health=defender.health
            )
            events.append(event)

        return events

    def simulate_battle(
        self,
        team1: List[PetBattleStats],
        team2: List[PetBattleStats],
        max_rounds: int = 20
    ) -> Dict:
        """
        Симулирует полный бой между двумя командами

        Returns:
            Результат боя с победителем и логом
        """
        self.battle_log = []
        self.round_number = 0

        # Боевой цикл
        for _ in range(max_rounds):
            # Проверка условий победы
            team1_alive = any(p.health > 0 for p in team1)
            team2_alive = any(p.health > 0 for p in team2)

            if not team1_alive or not team2_alive:
                break

            # Симулируем раунд
            round_events = self.simulate_round(team1, team2)
            self.battle_log.extend(round_events)

        # Определяем победителя
        team1_alive = any(p.health > 0 for p in team1)
        team2_alive = any(p.health > 0 for p in team2)

        if team1_alive and not team2_alive:
            winner = 1
        elif team2_alive and not team1_alive:
            winner = 2
        else:
            # Ничья - побеждает команда с большим здоровьем
            team1_total_hp = sum(p.health for p in team1)
            team2_total_hp = sum(p.health for p in team2)
            winner = 1 if team1_total_hp > team2_total_hp else 2

        # Рассчитываем урон для каждого питомца
        damage_dealt = {}
        damage_taken = {}

        for event in self.battle_log:
            damage_dealt[event.attacker_id] = damage_dealt.get(event.attacker_id, 0) + event.damage
            damage_taken[event.defender_id] = damage_taken.get(event.defender_id, 0) + event.damage

        return {
            "winner": winner,
            "rounds": self.round_number,
            "battle_log": [
                {
                    "round": e.round,
                    "attacker_id": e.attacker_id,
                    "defender_id": e.defender_id,
                    "action": e.action.value,
                    "damage": e.damage,
                    "message": e.message
                }
                for e in self.battle_log
            ],
            "damage_dealt": damage_dealt,
            "damage_taken": damage_taken,
            "team1_survivors": sum(1 for p in team1 if p.health > 0),
            "team2_survivors": sum(1 for p in team2 if p.health > 0)
        }

    @staticmethod
    def calculate_rewards(
        winner_power_level: int,
        loser_power_level: int,
        rounds: int
    ) -> Dict[str, int]:
        """Рассчитывает награды за победу в бою"""
        # Базовые награды
        base_coins = 50
        base_exp = 30

        # Бонус за разницу в силе (больше награды за победу над сильным противником)
        power_diff = loser_power_level - winner_power_level
        power_bonus = max(1.0, 1.0 + (power_diff / winner_power_level))

        # Бонус за быструю победу
        speed_bonus = max(1.0, 2.0 - (rounds / 10))

        # Итоговые награды
        coins = int(base_coins * power_bonus * speed_bonus) + random.randint(10, 50)
        experience = int(base_exp * power_bonus) + random.randint(10, 30)

        # Маленький шанс на TON награду (5%)
        ton_reward = random.randint(1, 5) if random.random() < 0.05 else 0

        return {
            "coins": coins,
            "experience": experience,
            "ton": ton_reward
        }
