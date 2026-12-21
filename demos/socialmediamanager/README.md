# SocialMediaManager — local draft review edition

A minimal, synthetic example of the private project's draft, preview and approval queue. The public adaptation is deliberately in-memory: create a draft, inspect its preview, review the exact content hash, and count statuses. It preserves the original preview truncation and template-substitution concepts while removing storage paths, scheduling, posting and platform integration.

```sh
python drafts.py
python test_demo.py
```

Python 3.10+, standard library only. Eight tests include duplicate IDs, empty drafts, preview, template substitution, stale-review rejection and non-repeatable decisions.

Review refers to a local demonstration record, not authentication or a production approval mechanism. No network, credentials, client data, scraping, engagement automation, social posting or account connections.
