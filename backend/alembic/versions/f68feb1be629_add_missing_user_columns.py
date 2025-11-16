"""add missing user columns

Revision ID: f68feb1be629
Revises: 5c74fd14434f
Create Date: 2025-11-10 02:45:37.602772

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'f68feb1be629'
down_revision = '5c74fd14434f'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add missing columns to users table
    op.add_column('users', sa.Column('premium_currency', sa.Integer(), server_default='0', nullable=False))
    op.add_column('users', sa.Column('energy', sa.Integer(), server_default='100', nullable=False))
    op.add_column('users', sa.Column('max_energy', sa.Integer(), server_default='100', nullable=False))
    op.add_column('users', sa.Column('last_energy_update', sa.TIMESTAMP(), nullable=True))
    op.add_column('users', sa.Column('referral_code', sa.String(length=20), nullable=True))
    op.add_column('users', sa.Column('total_battles', sa.Integer(), server_default='0', nullable=False))
    op.add_column('users', sa.Column('total_wins', sa.Integer(), server_default='0', nullable=False))
    op.add_column('users', sa.Column('rating', sa.Integer(), server_default='1000', nullable=False))
    op.add_column('users', sa.Column('last_daily_reward', sa.TIMESTAMP(), nullable=True))


def downgrade() -> None:
    pass
