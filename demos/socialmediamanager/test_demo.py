import unittest
from drafts import DraftQueue, QueueStatus, render_template

class QueueTests(unittest.TestCase):
    def setUp(self):
        self.q = DraftQueue()
        self.d = self.q.create_draft("example", "  A fictional announcement.  ")

    def test_draft_and_approve(self):
        self.assertEqual(self.d.status, QueueStatus.DRAFT)
        approved = self.q.review(self.d.id, "reviewer", self.d.content_hash, approve=True)
        self.assertEqual(approved.status, QueueStatus.APPROVED)
        self.assertEqual(self.q.counts(), {"draft": 0, "approved": 1, "rejected": 0})
        self.assertEqual(self.d.status, QueueStatus.DRAFT)

    def test_reject(self):
        self.assertEqual(self.q.review(self.d.id, "reviewer", self.d.content_hash, approve=False).status,
                         QueueStatus.REJECTED)

    def test_stale_hash(self):
        with self.assertRaises(ValueError):
            self.q.review(self.d.id, "reviewer", "wrong", approve=True)
        self.assertEqual(self.q.get(self.d.id).status, QueueStatus.DRAFT)

    def test_no_double_review(self):
        self.q.review(self.d.id, "reviewer", self.d.content_hash, approve=True)
        with self.assertRaises(ValueError):
            self.q.review(self.d.id, "reviewer", self.d.content_hash, approve=True)

    def test_duplicate_id(self):
        with self.assertRaises(ValueError):
            self.q.create_draft(self.d.id, "duplicate")

    def test_empty_draft(self):
        with self.assertRaises(ValueError):
            self.q.create_draft("empty", "  ")

    def test_preview(self):
        self.assertEqual(self.q.preview(self.d.id, 5), "A fi…")
        self.assertEqual(self.q.preview(self.d.id), "A fictional announcement.")

    def test_template(self):
        self.assertEqual(render_template("Hi {name}", {"name": "sample"}, ["demo"]), "Hi sample\n\n#demo")

if __name__ == "__main__":
    unittest.main(verbosity=2)
