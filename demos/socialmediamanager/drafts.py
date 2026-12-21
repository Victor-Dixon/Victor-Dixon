"""Local, in-memory content review demo. No accounts, posting, scheduling or transport."""
from __future__ import annotations
from dataclasses import dataclass, replace
from enum import Enum
import hashlib

class QueueStatus(str, Enum):
    DRAFT = "draft"
    APPROVED = "approved"
    REJECTED = "rejected"

@dataclass(frozen=True)
class QueueItem:
    id: str
    text: str
    status: QueueStatus = QueueStatus.DRAFT
    approved_by: str | None = None

    @property
    def content_hash(self) -> str:
        return hashlib.sha256(self.text.encode("utf-8")).hexdigest()

class DraftQueue:
    def __init__(self):
        self._items: dict[str, QueueItem] = {}

    def create_draft(self, item_id: str, text: str) -> QueueItem:
        if not item_id.strip() or not text.strip():
            raise ValueError("draft ID and text must be nonempty")
        if item_id in self._items:
            raise ValueError("duplicate draft ID")
        item = QueueItem(item_id, text.strip())
        self._items[item_id] = item
        return item

    def get(self, item_id: str) -> QueueItem:
        return self._items[item_id]

    def review(self, item_id: str, reviewer: str, expected_hash: str, *, approve: bool) -> QueueItem:
        item = self.get(item_id)
        if item.status != QueueStatus.DRAFT or not reviewer.strip():
            raise ValueError("only pending drafts with a named reviewer may be reviewed")
        if expected_hash != item.content_hash:
            raise ValueError("draft hash mismatch")
        updated = replace(item, status=QueueStatus.APPROVED if approve else QueueStatus.REJECTED,
                          approved_by=reviewer if approve else None)
        self._items[item_id] = updated
        return updated

    def preview(self, item_id: str, limit: int = 200) -> str:
        if limit < 2:
            raise ValueError("preview limit must be at least two")
        return truncate(self.get(item_id).text, limit)

    def counts(self) -> dict[str, int]:
        return {status.value: sum(i.status == status for i in self._items.values()) for status in QueueStatus}

def truncate(text: str, limit: int = 200) -> str:
    text = text.replace("\n", " ")
    if len(text) <= limit:
        return text
    return text[: limit - 1] + "…"

def render_template(base_text: str, variables: dict[str, object], hashtags: list[str]) -> str:
    """Adapted from the original local template renderer; no file or network reads."""
    text = base_text
    for key, value in variables.items():
        text = text.replace(f"{{{key}}}", str(value))
    if hashtags:
        text += "\n\n" + " ".join(f"#{tag}" for tag in hashtags)
    return text.strip()

if __name__ == "__main__":
    queue = DraftQueue()
    draft = queue.create_draft("demo-1", render_template("New {item} available.", {"item": "sample"}, ["demo"]))
    print(queue.preview(draft.id))
    queue.review(draft.id, "fictional-reviewer", draft.content_hash, approve=True)
    print(queue.counts())
