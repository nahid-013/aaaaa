"""add updated_at to pet_species

Revision ID: f4f7d55586d1
Revises: 477f29530549
Create Date: 2025-11-10 15:56:45.280313

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'f4f7d55586d1'
down_revision = '477f29530549'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('pet_species', sa.Column('updated_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=True))


def downgrade() -> None:
    op.drop_column('pet_species', 'updated_at')
