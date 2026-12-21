# GitHub Architect Bot — offline relationship graph edition

A source-derived portfolio demonstration of repository relationship modeling. It transforms an explicit, fictional inventory into a deterministic JSON graph, including declared support and dependency edges, overlaps, variants, maintenance relationships, unresolved references and an illustrative criticality score.

Run from this directory (Python 3.10+, standard library only):

```sh
python relationship_graph.py
python test_demo.py
```

The supplied four-record sample produces eight advisory edges. Nine tests exercise input validation, inverse dependencies, duplicate/self-edge suppression, blocked-source labeling, unresolved references and reproducible output ordering.

The edition adapts relationship types and heuristic scoring from GitHub Architect's portfolio relationship graph. It uses only supplied local input, with no authentication, network requests, GitHub API calls, repository mutation, deletion, publication, automation execution, or internal portfolio inventory. The scoring is a heuristic, not a claim of operational importance or a production deployment. The original private control plane is not included.
