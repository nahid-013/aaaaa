"""add_solo_runs_table

Revision ID: c1a2b3c4d5e6
Revises: bbf6b2c7d7a4
Create Date: 2025-11-12 01:22:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'c1a2b3c4d5e6'
down_revision = 'bbf6b2c7d7a4'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create solo_runs table
    op.create_table(
        'solo_runs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('pet_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('distance', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('obstacles_cleared', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('duration', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('perfect_run', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('coins_earned', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('ton_earned', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('experience_earned', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('case_earned', sa.Integer(), nullable=True),
        sa.Column('started_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=False),
        sa.Column('completed_at', sa.TIMESTAMP(), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['pet_id'], ['pets.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )

    # Create indexes
    op.create_index('ix_solo_runs_id', 'solo_runs', ['id'], unique=False)
    op.create_index('ix_solo_runs_pet_id', 'solo_runs', ['pet_id'], unique=False)
    op.create_index('ix_solo_runs_user_id', 'solo_runs', ['user_id'], unique=False)


def downgrade() -> None:
    # Drop indexes
    op.drop_index('ix_solo_runs_user_id', table_name='solo_runs')
    op.drop_index('ix_solo_runs_pet_id', table_name='solo_runs')
    op.drop_index('ix_solo_runs_id', table_name='solo_runs')

    # Drop table
    op.drop_table('solo_runs')
