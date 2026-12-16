"""init irb models

Revision ID: 0ac4b619da96
Revises: 
Create Date: 2026-12-04 13:13:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0ac4b619da96'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # No-op: tables already exist in DB
    pass


def downgrade() -> None:
    pass
