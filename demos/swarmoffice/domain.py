from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict


class DomainValidationError(ValueError):
    """Raised when a Swarm Office domain invariant is violated."""


class DomainModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class TenantScopedModel(DomainModel):
    tenant_id: str


class Tenant(DomainModel):
    tenant_id: str
    name: str
    status: Literal["active", "paused", "archived"]
    timezone: str
    created_at: datetime


class Business(TenantScopedModel):
    business_id: str
    legal_name: str | None = None
    display_name: str
    industry: str | None = None
    website_url: str | None = None
    status: Literal["active", "paused", "archived"]


class Brand(TenantScopedModel):
    brand_id: str
    business_id: str
    name: str
    default: bool = False
    status: Literal["active", "inactive"]


class Goal(TenantScopedModel):
    goal_id: str
    business_id: str
    name: str
    metric: str
    target_value: float | None = None
    target_unit: str | None = None
    due_at: datetime | None = None
    status: Literal["active", "achieved", "abandoned", "paused"]


class Product(TenantScopedModel):
    product_id: str
    business_id: str
    name: str
    product_type: str | None = None
    status: Literal["active", "inactive", "research"]


class Offer(TenantScopedModel):
    offer_id: str
    business_id: str
    product_id: str | None = None
    name: str
    description: str | None = None
    price_amount: Decimal | None = None
    price_currency: str | None = None
    price_model: str | None = None
    landing_page: str | None = None
    status: Literal["draft", "active", "paused", "retired"]


class Approval(TenantScopedModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    approval_id: str
    subject_type: Literal["content", "other"]
    subject_id: str
    decision: Literal["approved", "rejected", "hold"]
    actor_ref: str
    decided_at: datetime
    subject_hash: str
    policy_ref: str | None = None
    notes: str | None = None


def assert_same_tenant(*records: DomainModel) -> str:
    """Fail closed when a relationship tries to span tenant boundaries."""
    if not records or any(not getattr(record, "tenant_id", "").strip() for record in records):
        raise DomainValidationError("all records require nonempty tenant IDs")
    tenant_ids = {record.tenant_id for record in records}
    if not tenant_ids:
        raise DomainValidationError("relationship validation requires tenant-scoped records")
    if len(tenant_ids) != 1:
        raise DomainValidationError(f"cross-tenant relationship rejected: {sorted(tenant_ids)}")
    return next(iter(tenant_ids))
