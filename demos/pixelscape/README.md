# Pixelscape — game simulation edition

Two original Lua 5.4 modules from the private Pixelscape game prototype. The tick engine provides 600 ms logical ticks, deterministic same-tick ordering, cancellation, bounded catch-up and error reporting. The offline simulator produces fictional resources subject to elapsed time, capacity and supplies.

```sh
python tests/run.py
# Or with the Lua 5.4 CLI:
lua5.4 tests/demo.lua
```

Run from this directory. The Python runner uses a Lua 5.4 executable or (on Linux) its shared library. Eight tests cover tick ordering, cancellation, backlog, callback failures, capacity, supplies, 24-hour cap, backwards time and rejected inputs.

The two modules are unchanged upstream code; tests and launcher are new portfolio material. No Roblox runtime, player information, artwork, protected game content, network, or persistence adapter is included. Callback code must not yield or reenter the engine. This is not a complete playable game or a claim of Roblox deployment.
