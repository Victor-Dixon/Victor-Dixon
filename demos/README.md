# Six runnable portfolio editions

These are deliberately small, independently runnable releases derived from Victor Dixon's private projects. The original repositories and their histories remain private. Each edition can be inspected and run on its own; no Dream.OS services or credentials are needed.

| Edition | Demonstrates | Verification |
| --- | --- | --- |
| [TradingRobotPlug](tradingrobotplug/) | Deterministic offline synthetic backtest and report | 7 tests + CLI smoke |
| [Pixelscape](pixelscape/) | Lua game tick and offline resource simulation | 8 tests |
| [SwarmOffice](swarmoffice/) | Typed business data and tenant-boundary validation | 8 tests |
| [MeTuber](metuber/) | Browser filter registry, canvas transformations, local sample page | 7 tests + registry check |
| [SocialMediaManager](socialmediamanager/) | Local template preview and hash-bound draft review | 8 tests + sample CLI |
| [GitHub Architect Bot](github-architect-bot/) | Offline repository dependency graph and validation | 9 tests + graph CLI |

## Reproduce

From this directory, install the SwarmOffice dependency (`python -m pip install -r swarmoffice/requirements.txt`) and ensure Python, Node.js 20+ and Lua 5.4 are installed. Run:

```sh
python verify.py
```

For a smaller review, use the selector instead of installing every edition's dependencies:

```sh
python verify.py --list
python verify.py --edition metuber
python verify.py --edition tradingrobotplug --edition github-architect-bot
python -m unittest test_verify
```

Run from the `demos/` directory. MeTuber requires Node.js; Pixelscape requires Lua 5.4; SwarmOffice requires its pinned Python dependency. TradingRobotPlug, SocialMediaManager and GitHub Architect Bot use the Python standard library for their checks. The verifier exits nonzero on a missing executable or a failed check and does not print a success result for incomplete selections.

Each project also has its own instructions and scope. See [verification record](VERIFICATION.md) for test results and publication boundaries. These are portfolio demonstrations, not full commercial releases, live services, or paid-client work. No new open-source license is granted by this collection.
