"""create solo_runs table

Revision ID: 5de805f642e3
Revises: f4f7d55586d1
Create Date: 2025-11-10 16:03:29.930856

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '5de805f642e3'
down_revision = 'f4f7d55586d1'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'solo_runs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('pet_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('distance', sa.Float(), server_default='0.0', nullable=False),
        sa.Column('obstacles_cleared', sa.Integer(), server_default='0', nullable=False),
        sa.Column('duration', sa.Float(), server_default='0.0', nullable=False),
        sa.Column('perfect_run', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('coins_earned', sa.Integer(), server_default='0', nullable=False),
        sa.Column('ton_earned', sa.Float(), server_default='0.0', nullable=False),
        sa.Column('experience_earned', sa.Integer(), server_default='0', nullable=False),
        sa.Column('case_earned', sa.Integer(), nullable=True),
        sa.Column('started_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=False),
        sa.Column('completed_at', sa.TIMESTAMP(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['pet_id'], ['pets.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )
    op.create_index('ix_solo_runs_pet_id', 'solo_runs', ['pet_id'])
    op.create_index('ix_solo_runs_user_id', 'solo_runs', ['user_id'])
    op.create_index('ix_solo_runs_id', 'solo_runs', ['id'])


def downgrade() -> None:
    op.drop_index('ix_solo_runs_id', 'solo_runs')
    op.drop_index('ix_solo_runs_user_id', 'solo_runs')
    op.drop_index('ix_solo_runs_pet_id', 'solo_runs')
    op.drop_table('solo_runs')
