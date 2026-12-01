"""add user table and donation.user_id

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-01
"""
from alembic import op
import sqlalchemy as sa

revision = '0002'
down_revision = '0001'
branch_labels = None


def upgrade() -> None:
    op.create_table(
        'user',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('email', sa.String(length=320), nullable=False),
        sa.Column('hashed_password', sa.String(length=1024), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('is_superuser', sa.Boolean(), nullable=False),
        sa.Column('is_verified', sa.Boolean(), nullable=False),
    )
    op.create_index('ix_user_email', 'user', ['email'], unique=True)

    # SQLite не поддерживает ALTER TABLE ... ADD CONSTRAINT —
    # batch_alter_table пересоздаёт таблицу и создаёт реальный FK.
    with op.batch_alter_table('donation') as batch_op:
        batch_op.add_column(
            sa.Column('user_id', sa.Integer(), nullable=False)
        )
        batch_op.create_foreign_key(
            'fk_donation_user_id_user',
            'user',
            ['user_id'],
            ['id'],
        )


def downgrade() -> None:
    with op.batch_alter_table('donation') as batch_op:
        batch_op.drop_constraint(
            'fk_donation_user_id_user', type_='foreignkey'
        )
        batch_op.drop_column('user_id')
    op.drop_index('ix_user_email', table_name='user')
    op.drop_table('user')
