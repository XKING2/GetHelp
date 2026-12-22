"""Add tenant service catalogue."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20261222_services"
down_revision: Union[str, Sequence[str], None] = "20261222_tenants"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "services",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("description", sa.String(length=1000), nullable=True),
        sa.Column("estimated_duration_minutes", sa.Integer(), nullable=False),
        sa.Column("price", sa.Numeric(12, 2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.UniqueConstraint("tenant_id", "name", name="uq_services_tenant_name"),
        sa.CheckConstraint("estimated_duration_minutes BETWEEN 1 AND 1440", name="ck_service_duration"),
        sa.CheckConstraint("price >= 0", name="ck_service_price_nonnegative"),
    )
    op.create_index("ix_services_tenant_id", "services", ["tenant_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_services_tenant_id", table_name="services")
    op.drop_table("services")
