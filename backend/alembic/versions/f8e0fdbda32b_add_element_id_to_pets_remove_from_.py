"""add element_id to pets remove from species

Revision ID: f8e0fdbda32b
Revises: b562b7d5bc8d
Create Date: 2025-11-11 01:10:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'f8e0fdbda32b'
down_revision = 'b562b7d5bc8d'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add element_id to pets table
    op.add_column('pets', sa.Column('element_id', sa.Integer(), nullable=True))
    op.create_index(op.f('ix_pets_element_id'), 'pets', ['element_id'], unique=False)
    op.create_foreign_key('fk_pets_element_id', 'pets', 'elements', ['element_id'], ['id'])

    # Copy element_id from species to pets
    op.execute("""
        UPDATE pets
        SET element_id = pet_species.element_id
        FROM pet_species
        WHERE pets.species_id = pet_species.id
    """)

    # Make element_id NOT NULL after copying data
    op.alter_column('pets', 'element_id', nullable=False)

    # Remove element_id from pet_species
    op.drop_constraint('pet_species_element_id_fkey', 'pet_species', type_='foreignkey')
    op.drop_column('pet_species', 'element_id')


def downgrade() -> None:
    # Add element_id back to pet_species
    op.add_column('pet_species', sa.Column('element_id', sa.Integer(), nullable=True))
    op.create_foreign_key('pet_species_element_id_fkey', 'pet_species', 'elements', ['element_id'], ['id'])

    # Copy element_id from pets to species
    op.execute("""
        UPDATE pet_species
        SET element_id = (
            SELECT element_id
            FROM pets
            WHERE pets.species_id = pet_species.id
            LIMIT 1
        )
    """)

    # Make element_id NOT NULL
    op.alter_column('pet_species', 'element_id', nullable=False)

    # Remove element_id from pets
    op.drop_constraint('fk_pets_element_id', 'pets', type_='foreignkey')
    op.drop_index(op.f('ix_pets_element_id'), table_name='pets')
    op.drop_column('pets', 'element_id')
