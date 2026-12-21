import unittest
from datetime import datetime, timezone
from decimal import Decimal
from pydantic import ValidationError
from domain import Business, Offer, Approval, DomainValidationError, assert_same_tenant

class DomainTests(unittest.TestCase):
    def business(self, tenant="example"):
        return Business(tenant_id=tenant, business_id="b1", display_name="Sample studio", status="active")

    def offer(self, tenant="example"):
        return Offer(tenant_id=tenant, offer_id="o1", business_id="b1", name="Demo service",
                     price_amount=Decimal("125.50"), price_currency="USD", status="draft")

    def test_same_tenant(self):
        self.assertEqual(assert_same_tenant(self.business(), self.offer()), "example")

    def test_cross_tenant(self):
        with self.assertRaises(DomainValidationError):
            assert_same_tenant(self.business(), self.offer("other"))

    def test_empty_tenant(self):
        with self.assertRaises(DomainValidationError):
            assert_same_tenant(self.business(""))

    def test_no_records(self):
        with self.assertRaises(DomainValidationError):
            assert_same_tenant()

    def test_unknown_extra_field(self):
        with self.assertRaises(ValidationError):
            Business(**self.business().model_dump(), unexpected=True)

    def test_invalid_status(self):
        with self.assertRaises(ValidationError):
            Business(tenant_id="example", business_id="b1", display_name="Sample", status="unknown")

    def test_decimal_json_roundtrip(self):
        self.assertEqual(Offer.model_validate_json(self.offer().model_dump_json()), self.offer())

    def test_approval_record_immutable(self):
        approval = Approval(tenant_id="example", approval_id="a1", subject_type="content",
                            subject_id="draft1", actor_ref="reviewer", decision="hold",
                            decided_at=datetime(2026, 1, 1, tzinfo=timezone.utc), subject_hash="demo-hash")
        with self.assertRaises(ValidationError):
            approval.decision = "approved"

if __name__ == "__main__":
    unittest.main(verbosity=2)
