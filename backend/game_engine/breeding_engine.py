"""
Breeding Engine - Simplified breeding logic

Rules:
- Two identical pets (same species, same element) at level 10
- Both parents are consumed (deleted)
- Creates one offspring with generation +1
"""

from typing import Tuple


class BreedingEngine:
    """Simplified breeding engine"""

    MIN_LEVEL_TO_BREED = 10
    BASE_BREEDING_COST = 500

    def __init__(self):
        pass

    def can_breed(
        self,
        pet1_species_id: int,
        pet1_element_id: int,
        pet1_level: int,
        pet1_generation: int,
        pet2_species_id: int,
        pet2_element_id: int,
        pet2_level: int,
        pet2_generation: int,
    ) -> Tuple[bool, str]:
        """
        Check if two pets can breed

        Returns:
            (can_breed, error_message)
        """
        # Check level
        if pet1_level < self.MIN_LEVEL_TO_BREED:
            return False, f"First pet must be level {self.MIN_LEVEL_TO_BREED}"

        if pet2_level < self.MIN_LEVEL_TO_BREED:
            return False, f"Second pet must be level {self.MIN_LEVEL_TO_BREED}"

        # Check if pets are identical (same species and element)
        if pet1_species_id != pet2_species_id:
            return False, "Pets must be of the same species"

        if pet1_element_id != pet2_element_id:
            return False, "Pets must have the same element"

        # Check if same generation
        if pet1_generation != pet2_generation:
            return False, "Pets must be of the same generation"

        return True, "OK"

    def calculate_breeding_cost(self, generation: int) -> int:
        """Calculate breeding cost based on generation"""
        return self.BASE_BREEDING_COST * generation

    def calculate_offspring_generation(self, parent_generation: int) -> int:
        """Calculate offspring generation (parent generation + 1)"""
        return parent_generation + 1
