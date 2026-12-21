# MeTuber — image filter studio edition

This source-derived portfolio edition demonstrates the original JavaScript browser filter registry: 13 presets including three canvas transformations. Open `index.html` locally to compare a generated geometric color sample against a selected filter. No webcam or permissions are necessary.

```sh
node tests/metuber_filter_registry_check.js
node --test tests/canvas_check.js
```

Use Node.js 20+ for the tests. The original registry check and seven added tests exercise preset integrity, fallback behavior, bounded inversion, synthetic edge detection, deterministic cartoon/anime transformations, alpha preservation and disabled preprocessing. Automated tests verify the filter logic, not the rendering of the browser page.

The registry and its original check are unchanged upstream code; the sample page and canvas tests are new. No camera, virtual-camera device, microphone, captions, Twitch/streaming integration, images of real people, or external dependencies. The full desktop application is not part of this edition.
