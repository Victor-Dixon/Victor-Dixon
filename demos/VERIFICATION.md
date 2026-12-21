# Verification record — 2026-12-21

## Executed checks

Environment: Python 3.12.16, Node.js 24.24.0, Lua 5.4 shared library on Linux, Pydantic 2.13.4.

| Edition | Command (from edition directory) | Observed result |
| --- | --- | --- |
| TradingRobotPlug | `python test_demo.py` | 7 passed, including byte-identical JSON and invalid/live input rejection |
| TradingRobotPlug | `python scripts/run_deterministic_backtest.py --output /tmp/portfolio-synthetic-report.json` | Exit 0, one fictional completed trade |
| Pixelscape | `python tests/run.py` | 8 passed |
| SwarmOffice | `python test_demo.py` | 8 passed |
| SocialMediaManager | `python test_demo.py` | 8 passed |
| SocialMediaManager | `python drafts.py` | Exit 0, fictional draft reviewed and counted |
| MeTuber | `node tests/metuber_filter_registry_check.js` | Exit 0, 13 presets validated |
| MeTuber | `node --test tests/canvas_check.js` | 7 passed, zero failures |
| GitHub Architect Bot | `python test_demo.py` | 9 passed |
| GitHub Architect Bot | `python relationship_graph.py` | Exit 0, four fictional nodes and eight advisory edges |

Total: **47 focused tests passed**, plus the original filter registry check and three CLI demonstrations. Test counts refer to these public slices, not full private repositories. Browser-preview rendering, real-world service integration, device drivers, live trading, and production deployment are not claimed.

## Sanitization

The release was assembled from an explicit allowlist of individual source files, not a copied Git history. Fifteen selected source blobs were verified against their upstream Git SHA-1 before adaptation. Three files were reduced substantially (fixed synthetic signal, business domain subset, local draft queue); the backtest configuration was hardened and sample data anonymized. Lua modules and the browser registry are preserved. A separate offline relationship-graph adaptation uses fictional inventory, explicitly declared edges, validation and deterministic heuristic scores; no real portfolio topology or remote operations are included. All sample data is fictional. No private history, account data, production settings, tokens, private logs, agent-control implementation or vendor/game assets are included. Hosted CI was not run for the portfolio edition; the checks above were executed locally.

## Verifier follow-up — 2026-12-21

The aggregate driver now supports listing and selecting editions. Seven new standard-library driver regression tests passed, covering full/default execution, targeted selection, duplicate selection, listing, failure, missing executable and invalid input. The full 47 edition tests and 13-preset registry check were rerun successfully; a targeted MeTuber run also passed. Local commands: `python -m unittest -v test_verify`, `python verify.py --list`, `python verify.py --edition metuber`, `python verify.py` from `demos/`. These are local checks, not hosted CI or production verification.
