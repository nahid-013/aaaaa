"""add missing element columns and daily rewards table

Revision ID: 477f29530549
Revises: f68feb1be629
Create Date: 2025-11-10 15:41:41.858794

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '477f29530549'
down_revision = 'f68feb1be629'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add missing columns to elements table
    op.add_column('elements', sa.Column('strong_against_id', sa.Integer(), nullable=True))
    op.add_column('elements', sa.Column('weak_against_id', sa.Integer(), nullable=True))
    op.add_column('elements', sa.Column('is_season_boosted', sa.Boolean(), server_default='false'))
    op.add_column('elements', sa.Column('season_boost_multiplier', sa.DECIMAL(3, 2), server_default='1.0'))
    op.add_column('elements', sa.Column('season_start', sa.Date(), nullable=True))
    op.add_column('elements', sa.Column('season_end', sa.Date(), nullable=True))
    op.add_column('elements', sa.Column('updated_at', sa.TIMESTAMP(), server_default=sa.text('now()')))

    # Add foreign keys
    op.create_foreign_key(None, 'elements', 'elements', ['strong_against_id'], ['id'])
    op.create_foreign_key(None, 'elements', 'elements', ['weak_against_id'], ['id'])

    # Create daily_rewards table
    op.create_table(
        'daily_rewards',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('pet_id', sa.Integer(), nullable=True),
        sa.Column('reward_date', sa.Date(), nullable=False),
        sa.Column('coins_collected', sa.Integer(), server_default='0'),
        sa.Column('experience_collected', sa.Integer(), server_default='0'),
        sa.Column('ton_collected', sa.DECIMAL(10, 6), server_default='0'),
        sa.Column('total_claims_today', sa.Integer(), server_default='0'),
        sa.Column('max_claims_per_day', sa.Integer(), server_default='20'),
        sa.Column('is_claimed', sa.Boolean(), server_default='false'),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.TIMESTAMP(), server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['pet_id'], ['pets.id'], ondelete='SET NULL')
    )
    op.create_index('ix_daily_rewards_user_id', 'daily_rewards', ['user_id'])
    op.create_index('ix_daily_rewards_reward_date', 'daily_rewards', ['reward_date'])


def downgrade() -> None:
    op.drop_index('ix_daily_rewards_reward_date', 'daily_rewards')
    op.drop_index('ix_daily_rewards_user_id', 'daily_rewards')
    op.drop_table('daily_rewards')

    op.drop_constraint(None, 'elements', type_='foreignkey')
    op.drop_constraint(None, 'elements', type_='foreignkey')
    op.drop_column('elements', 'updated_at')
    op.drop_column('elements', 'season_end')
    op.drop_column('elements', 'season_start')
    op.drop_column('elements', 'season_boost_multiplier')
    op.drop_column('elements', 'is_season_boosted')
    op.drop_column('elements', 'weak_against_id')
    op.drop_column('elements', 'strong_against_id')
