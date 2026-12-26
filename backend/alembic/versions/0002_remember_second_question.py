"""remember that the second question was asked

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-26 20:10:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '0002'
down_revision: Union[str, Sequence[str], None] = '0001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add an empty column. The server that is still running doesn't use it, so nothing breaks during a deploy."""
    op.add_column('confirmations', sa.Column('second_yes_asked_at', sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    """Remove the column again."""
    op.drop_column('confirmations', 'second_yes_asked_at')
