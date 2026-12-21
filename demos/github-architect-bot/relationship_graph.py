"""Offline portfolio relationship graph, adapted from GitHub Architect Bot.

Only supplied local inventory records are analyzed. No external connections or
repository operations are performed. Scores are illustrative heuristics.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

RELATIONSHIP_TYPES = {
    "supports": "Repo provides capabilities consumed by target",
    "depends_on": "Repo requires target to function correctly",
    "overlaps": "Repos share domain surface area",
    "variant_of": "Repo is a variant/fork of canonical target",
    "merge_candidate": "Repo has a declared consolidation candidate",
    "blocks": "A blocked dependency may affect its consumer",
    "co_evolves": "Repos share a declared maintenance relationship",
}

CRITICALITY_WEIGHTS = {
    "supports": 0.8,
    "depends_on": 0.9,
    "overlaps": 0.3,
    "variant_of": 0.4,
    "merge_candidate": 0.5,
    "blocks": 1.0,
    "co_evolves": 0.6,
}
FIELDS = ("supports", "overlaps", "variant_of", "merge_candidates", "co_evolves")
RELATION_FOR_FIELD = {
    "supports": "supports", "overlaps": "overlaps", "variant_of": "variant_of",
    "merge_candidates": "merge_candidate", "co_evolves": "co_evolves",
}


def build_graph(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Build deterministic advisory edges from an explicit local inventory."""
    if not isinstance(records, list):
        raise ValueError("inventory must be a list")
    by_repo: dict[str, dict] = {}
    for row in records:
        if not isinstance(row, dict):
            raise ValueError("each inventory entry must be an object")
        repo, tier = row.get("repo"), row.get("canonical_tier", 5)
        if not isinstance(repo, str) or not repo.strip() or repo in by_repo:
            raise ValueError("inventory IDs must be unique and nonempty")
        if type(tier) is not int or not 1 <= tier <= 5:
            raise ValueError("canonical_tier must be an integer from 1 to 5")
        if row.get("scanner_status", "unknown") not in ("pass", "blocked", "unknown"):
            raise ValueError("unsupported scanner status")
        for field in FIELDS:
            targets = row.get(field, [])
            if not isinstance(targets, list) or any(not isinstance(t, str) or not t.strip() for t in targets):
                raise ValueError(f"{field} must contain a list of nonempty IDs")
        by_repo[repo] = {**row, "canonical_tier": tier}

    seen: set[tuple[str, str, str]] = set()
    edges = []
    unresolved = set()

    def add_edge(source: str, target: str, rel: str, evidence: str) -> None:
        key = (source, target, rel)
        if source == target:
            return
        if target not in by_repo:
            unresolved.add(key)
            return
        if key in seen:
            return
        seen.add(key)
        source_tier = by_repo[source]["canonical_tier"]
        target_tier = by_repo[target]["canonical_tier"]
        base_weight = CRITICALITY_WEIGHTS[rel]
        tier_boost = max(0, (6 - min(source_tier, target_tier)) * 0.05)
        criticality = round(min(1.0, base_weight + tier_boost), 2)
        label = "critical" if criticality >= 0.8 else "high" if criticality >= 0.6 else "medium" if criticality >= 0.4 else "low"
        edges.append({
            "source": source, "target": target, "relationship": rel,
            "criticality": criticality, "criticality_label": label,
            "evidence": evidence,
        })

    for repo, row in sorted(by_repo.items()):
        for field in FIELDS:
            for target in sorted(set(row.get(field, []))):
                add_edge(repo, target, RELATION_FOR_FIELD[field], f"inventory {field} field")
                if field == "supports" and target in by_repo and repo != target:
                    add_edge(target, repo, "depends_on", "inverse of declared supports")
                    if row.get("scanner_status") == "blocked":
                        add_edge(repo, target, "blocks", "declared blocked scanner status")

    edges.sort(key=lambda e: (-e["criticality"], e["source"], e["target"], e["relationship"]))
    counts = {}
    for e in edges:
        counts[e["relationship"]] = counts.get(e["relationship"], 0) + 1
    return {
        "schema": "portfolio_relationship_graph.demo.v1",
        "node_count": len(by_repo),
        "edge_count": len(edges),
        "edge_type_counts": dict(sorted(counts.items())),
        "edges": edges,
        "unresolved": [{"source": s, "target": t, "relationship": r} for s, t, r in sorted(unresolved)],
        "advisory_only": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", nargs="?", type=Path, default=Path(__file__).with_name("sample_inventory.json"))
    args = parser.parse_args()
    graph = build_graph(json.loads(args.inventory.read_text(encoding="utf-8")))
    print(json.dumps(graph, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
