# Alembic script template
"""empty message

Revision ID: b25479c96fa7
Revises: b4f8bf944c26
Create Date: 2025-11-20 11:20:58.216101

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b25479c96fa7'
down_revision: Union[str, None] = 'b4f8bf944c26'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
