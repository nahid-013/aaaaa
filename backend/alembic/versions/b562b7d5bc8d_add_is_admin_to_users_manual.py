"""add_is_admin_to_users_manual

Revision ID: b562b7d5bc8d
Revises: 5de805f642e3
Create Date: 2025-11-10 20:57:49.688716

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'b562b7d5bc8d'
down_revision = '5de805f642e3'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add is_admin column to users table
    op.add_column('users', sa.Column('is_admin', sa.Boolean(), nullable=False, server_default='false'))


def downgrade() -> None:
    # Remove is_admin column from users table
    op.drop_column('users', 'is_admin')
