"""Create complete game schema with all tables

Revision ID: 5c74fd14434f
Revises:
Create Date: 2025-11-10 02:30:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '5c74fd14434f'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create users table
    op.create_table('users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('telegram_id', sa.BigInteger(), nullable=False),
        sa.Column('username', sa.String(), nullable=True),
        sa.Column('first_name', sa.String(), nullable=True),
        sa.Column('last_name', sa.String(), nullable=True),
        sa.Column('coins', sa.BigInteger(), server_default='0', nullable=False),
        sa.Column('experience', sa.BigInteger(), server_default='0', nullable=False),
        sa.Column('level', sa.Integer(), server_default='1', nullable=False),
        sa.Column('ton_wallet_address', sa.String(), nullable=True),
        sa.Column('ton_balance', sa.Float(), server_default='0.0', nullable=False),
        sa.Column('is_premium', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('referred_by', sa.Integer(), nullable=True),
        sa.Column('referral_count', sa.Integer(), server_default='0', nullable=False),
        sa.Column('referral_rewards', sa.BigInteger(), server_default='0', nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('telegram_id')
    )
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)
    op.create_index(op.f('ix_users_telegram_id'), 'users', ['telegram_id'], unique=True)

    # Create elements table
    op.create_table('elements',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=50), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('icon_url', sa.String(length=255), nullable=True),
        sa.Column('color_hex', sa.String(length=7), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )
    op.create_index(op.f('ix_elements_id'), 'elements', ['id'], unique=False)
    op.create_index(op.f('ix_elements_name'), 'elements', ['name'], unique=True)

    # Create pet_species table
    op.create_table('pet_species',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('element_id', sa.Integer(), nullable=False),
        sa.Column('image_url', sa.String(length=255), nullable=True),
        sa.Column('icon_url', sa.String(length=255), nullable=True),
        sa.Column('base_strength', sa.Integer(), server_default='10', nullable=True),
        sa.Column('base_stamina', sa.Integer(), server_default='10', nullable=True),
        sa.Column('base_health', sa.Integer(), server_default='100', nullable=True),
        sa.Column('base_speed', sa.Integer(), server_default='10', nullable=True),
        sa.Column('strength_growth', sa.DECIMAL(precision=3, scale=2), server_default='1.5', nullable=True),
        sa.Column('stamina_growth', sa.DECIMAL(precision=3, scale=2), server_default='1.5', nullable=True),
        sa.Column('health_growth', sa.DECIMAL(precision=3, scale=2), server_default='5.0', nullable=True),
        sa.Column('speed_growth', sa.DECIMAL(precision=3, scale=2), server_default='1.2', nullable=True),
        sa.Column('rarity', sa.String(length=20), server_default='common', nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['element_id'], ['elements.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )
    op.create_index(op.f('ix_pet_species_id'), 'pet_species', ['id'], unique=False)
    op.create_index(op.f('ix_pet_species_name'), 'pet_species', ['name'], unique=True)

    # Create pets table
    op.create_table('pets',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('species_id', sa.Integer(), nullable=False),
        sa.Column('owner_id', sa.Integer(), nullable=False),
        sa.Column('experience', sa.BigInteger(), server_default='0', nullable=False),
        sa.Column('level', sa.Integer(), server_default='1', nullable=False),
        sa.Column('health', sa.Float(), server_default='100.0', nullable=False),
        sa.Column('max_health', sa.Integer(), server_default='100', nullable=False),
        sa.Column('mood', sa.Float(), server_default='100.0', nullable=False),
        sa.Column('satiety', sa.Float(), server_default='100.0', nullable=False),
        sa.Column('strength', sa.Integer(), server_default='10', nullable=False),
        sa.Column('stamina', sa.Integer(), server_default='10', nullable=False),
        sa.Column('speed', sa.Integer(), server_default='10', nullable=False),
        sa.Column('energy', sa.Integer(), server_default='100', nullable=False),
        sa.Column('max_energy', sa.Integer(), server_default='100', nullable=False),
        sa.Column('wins', sa.Integer(), server_default='0', nullable=False),
        sa.Column('losses', sa.Integer(), server_default='0', nullable=False),
        sa.Column('total_battles', sa.Integer(), server_default='0', nullable=False),
        sa.Column('generation', sa.Integer(), server_default='1', nullable=False),
        sa.Column('can_breed', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('breeding_cooldown', sa.DateTime(), nullable=True),
        sa.Column('times_bred', sa.Integer(), server_default='0', nullable=False),
        sa.Column('parent1_id', sa.Integer(), nullable=True),
        sa.Column('parent2_id', sa.Integer(), nullable=True),
        sa.Column('last_fed', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('last_played', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('last_farmed_at', sa.TIMESTAMP(), nullable=True),
        sa.Column('is_nft', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('nft_id', sa.Integer(), nullable=True),
        sa.Column('nft_address', sa.String(), nullable=True),
        sa.Column('total_farm_earnings', sa.BigInteger(), server_default='0', nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['owner_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['parent1_id'], ['pets.id'], ),
        sa.ForeignKeyConstraint(['parent2_id'], ['pets.id'], ),
        sa.ForeignKeyConstraint(['species_id'], ['pet_species.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_pets_id'), 'pets', ['id'], unique=False)
    op.create_index(op.f('ix_pets_is_nft'), 'pets', ['is_nft'], unique=False)
    op.create_index(op.f('ix_pets_level'), 'pets', ['level'], unique=False)
    op.create_index(op.f('ix_pets_owner_id'), 'pets', ['owner_id'], unique=False)
    op.create_index(op.f('ix_pets_species_id'), 'pets', ['species_id'], unique=False)

    # Create NFTs table
    op.create_table('nfts',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('pet_id', sa.Integer(), nullable=True),
        sa.Column('owner_id', sa.Integer(), nullable=False),
        sa.Column('nft_address', sa.String(), nullable=False),
        sa.Column('token_id', sa.String(), nullable=True),
        sa.Column('metadata_url', sa.String(), nullable=True),
        sa.Column('max_energy_boost', sa.Integer(), server_default='20', nullable=False),
        sa.Column('farm_multiplier', sa.DECIMAL(precision=3, scale=2), server_default='1.5', nullable=False),
        sa.Column('minted_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=True),
        sa.Column('is_listed', sa.Boolean(), server_default='false', nullable=False),
        sa.ForeignKeyConstraint(['owner_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['pet_id'], ['pets.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('nft_address')
    )
    op.create_index(op.f('ix_nfts_id'), 'nfts', ['id'], unique=False)

    # Update pets foreign key for nft_id
    op.create_foreign_key('fk_pets_nft_id', 'pets', 'nfts', ['nft_id'], ['id'])

    # Create battles table
    op.create_table('battles',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('initiator_id', sa.Integer(), nullable=False),
        sa.Column('defender_id', sa.Integer(), nullable=True),
        sa.Column('status', sa.String(length=20), server_default='pending', nullable=False),
        sa.Column('winner_id', sa.Integer(), nullable=True),
        sa.Column('coins_reward', sa.Integer(), server_default='0', nullable=False),
        sa.Column('experience_reward', sa.Integer(), server_default='0', nullable=False),
        sa.Column('ton_reward', sa.Integer(), server_default='0', nullable=False),
        sa.Column('battle_log', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['defender_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['initiator_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['winner_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_battles_id'), 'battles', ['id'], unique=False)

    # Create battle_participants table
    op.create_table('battle_participants',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('battle_id', sa.Integer(), nullable=False),
        sa.Column('pet_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('position', sa.Integer(), nullable=False),
        sa.Column('damage_dealt', sa.Integer(), server_default='0', nullable=False),
        sa.Column('damage_taken', sa.Integer(), server_default='0', nullable=False),
        sa.Column('is_alive', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['battle_id'], ['battles.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['pet_id'], ['pets.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )

    # Create breedings table
    op.create_table('breedings',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('owner_id', sa.Integer(), nullable=False),
        sa.Column('parent1_id', sa.Integer(), nullable=False),
        sa.Column('parent2_id', sa.Integer(), nullable=False),
        sa.Column('offspring_id', sa.Integer(), nullable=True),
        sa.Column('status', sa.String(length=20), server_default='pending', nullable=False),
        sa.Column('started_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('coins_cost', sa.Integer(), server_default='500', nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['offspring_id'], ['pets.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['owner_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['parent1_id'], ['pets.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['parent2_id'], ['pets.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )

    # Create farm_missions table
    op.create_table('farm_missions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=200), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('required_level', sa.Integer(), server_default='1', nullable=True),
        sa.Column('required_stamina', sa.Integer(), server_default='10', nullable=True),
        sa.Column('energy_cost', sa.Integer(), server_default='20', nullable=True),
        sa.Column('duration_minutes', sa.Integer(), server_default='60', nullable=True),
        sa.Column('base_coins_min', sa.BigInteger(), nullable=True),
        sa.Column('base_coins_max', sa.BigInteger(), nullable=True),
        sa.Column('experience_reward', sa.Integer(), nullable=True),
        sa.Column('element_bonus_multiplier', sa.DECIMAL(precision=3, scale=2), server_default='1.0', nullable=True),
        sa.Column('icon_url', sa.String(length=255), nullable=True),
        sa.Column('is_active', sa.Boolean(), server_default='true', nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_farm_missions_id'), 'farm_missions', ['id'], unique=False)
    op.create_index(op.f('ix_farm_missions_is_active'), 'farm_missions', ['is_active'], unique=False)

    # Create active_farming table
    op.create_table('active_farming',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('pet_id', sa.Integer(), nullable=False),
        sa.Column('mission_id', sa.Integer(), nullable=False),
        sa.Column('started_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=True),
        sa.Column('ends_at', sa.TIMESTAMP(), nullable=False),
        sa.Column('is_completed', sa.Boolean(), server_default='false', nullable=True),
        sa.Column('is_claimed', sa.Boolean(), server_default='false', nullable=True),
        sa.Column('estimated_coins', sa.BigInteger(), nullable=True),
        sa.Column('estimated_experience', sa.Integer(), nullable=True),
        sa.Column('claimed_at', sa.TIMESTAMP(), nullable=True),
        sa.ForeignKeyConstraint(['mission_id'], ['farm_missions.id'], ),
        sa.ForeignKeyConstraint(['pet_id'], ['pets.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_active_farming_id'), 'active_farming', ['id'], unique=False)
    op.create_index(op.f('ix_active_farming_is_completed'), 'active_farming', ['is_completed'], unique=False)
    op.create_index(op.f('ix_active_farming_pet_id'), 'active_farming', ['pet_id'], unique=False)
    op.create_index(op.f('ix_active_farming_user_id'), 'active_farming', ['user_id'], unique=False)

    # Create additional tables (achievements, transactions, etc.)
    op.create_table('achievements',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('icon_url', sa.String(length=255), nullable=True),
        sa.Column('coins_reward', sa.Integer(), server_default='0', nullable=True),
        sa.Column('experience_reward', sa.Integer(), server_default='0', nullable=True),
        sa.Column('requirement_type', sa.String(length=50), nullable=True),
        sa.Column('requirement_value', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )

    op.create_table('user_achievements',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('achievement_id', sa.Integer(), nullable=False),
        sa.Column('unlocked_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=True),
        sa.Column('progress', sa.Integer(), server_default='0', nullable=True),
        sa.ForeignKeyConstraint(['achievement_id'], ['achievements.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id', 'achievement_id', name='unique_user_achievement')
    )

    # Create transactions table
    op.create_table('transactions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('transaction_type', sa.String(length=50), nullable=False),
        sa.Column('amount', sa.BigInteger(), nullable=False),
        sa.Column('currency', sa.String(length=10), server_default='coins', nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_transactions_id'), 'transactions', ['id'], unique=False)
    op.create_index(op.f('ix_transactions_user_id'), 'transactions', ['user_id'], unique=False)


def downgrade() -> None:
    # Drop all tables in reverse order
    op.drop_index(op.f('ix_transactions_user_id'), table_name='transactions')
    op.drop_index(op.f('ix_transactions_id'), table_name='transactions')
    op.drop_table('transactions')
    op.drop_table('user_achievements')
    op.drop_table('achievements')
    op.drop_index(op.f('ix_active_farming_user_id'), table_name='active_farming')
    op.drop_index(op.f('ix_active_farming_pet_id'), table_name='active_farming')
    op.drop_index(op.f('ix_active_farming_is_completed'), table_name='active_farming')
    op.drop_index(op.f('ix_active_farming_id'), table_name='active_farming')
    op.drop_table('active_farming')
    op.drop_index(op.f('ix_farm_missions_is_active'), table_name='farm_missions')
    op.drop_index(op.f('ix_farm_missions_id'), table_name='farm_missions')
    op.drop_table('farm_missions')
    op.drop_table('breedings')
    op.drop_table('battle_participants')
    op.drop_index(op.f('ix_battles_id'), table_name='battles')
    op.drop_table('battles')
    op.drop_constraint('fk_pets_nft_id', 'pets', type_='foreignkey')
    op.drop_index(op.f('ix_nfts_id'), table_name='nfts')
    op.drop_table('nfts')
    op.drop_index(op.f('ix_pets_species_id'), table_name='pets')
    op.drop_index(op.f('ix_pets_owner_id'), table_name='pets')
    op.drop_index(op.f('ix_pets_level'), table_name='pets')
    op.drop_index(op.f('ix_pets_is_nft'), table_name='pets')
    op.drop_index(op.f('ix_pets_id'), table_name='pets')
    op.drop_table('pets')
    op.drop_index(op.f('ix_pet_species_name'), table_name='pet_species')
    op.drop_index(op.f('ix_pet_species_id'), table_name='pet_species')
    op.drop_table('pet_species')
    op.drop_index(op.f('ix_elements_name'), table_name='elements')
    op.drop_index(op.f('ix_elements_id'), table_name='elements')
    op.drop_table('elements')
    op.drop_index(op.f('ix_users_telegram_id'), table_name='users')
    op.drop_index(op.f('ix_users_id'), table_name='users')
    op.drop_table('users')
