"""add_timestamps_to_solo_runs

Revision ID: 7ee70f7e9bb0
Revises: f8e0fdbda32b
Create Date: 2025-11-11 22:24:34.197790

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '7ee70f7e9bb0'
down_revision = 'f8e0fdbda32b'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add created_at and updated_at columns to solo_runs table
    op.add_column('solo_runs', sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('NOW()')))
    op.add_column('solo_runs', sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('NOW()')))


def downgrade() -> None:
    # Remove created_at and updated_at columns from solo_runs table
    op.drop_column('solo_runs', 'updated_at')
    op.drop_column('solo_runs', 'created_at')
