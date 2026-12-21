# Victor Dixon — engineering portfolio

**Independent software & workflow automation developer · Houston, Texas**

I build practical software that takes manual work and turns it into repeatable, testable workflows. My focus is Python, JavaScript, API integration, backend systems, and software reliability. I use AI as an engineering tool and evaluate implementations against actual behavior, not just generated code.

- [GitHub profile](https://github.com/Victor-Dixon) · [Resume](RESUME_ATS_ONE_PAGE.md) · [Verification detail](ENGINEERING_PROOF.md)

## Three projects worth your time

### 1. Invoice Desk — business workflow automation

**Problem:** Staff need to identify which completed jobs can move to billing without overlooking missing information or duplicate records.

**Solution:** A standalone browser application that imports a CSV, applies deterministic checks, separates ready/review/excluded records, totals eligible amounts, and exports results for human review.

**Try it:** [Open the live demo](https://victor-dixon.github.io/invoice-desk/). Use the fictional sample. The nine jobs include 2 ready ($1,735.00), 4 requiring review and 3 excluded. Select each queue to see why records were classified.

**Evidence:** [Source revision 6fff8b43](https://github.com/Victor-Dixon/invoice-desk/commit/6fff8b43c6cd0e63f9bc437cad48875237c6a519) — independently verified six Git blobs, build check and 17/17 automated tests. Live browser sample and four filter states checked on 2026-12-21. [Pages CI](https://github.com/Victor-Dixon/invoice-desk/actions/runs/47111224510).

**Scope:** Fictional data, browser workflow only; no automatic invoicing, payment integration or claim of paid customer deployment.

### 2. ProjectScanner — repeatable source inventory

**Problem:** Understanding a codebase's structure and generating a consistent project inventory takes time.

**Solution:** A Python tool that produces local source inventories and structured reports for review.

**Inspect:** [Repository](https://github.com/Victor-Dixon/projectscanner) · [Pinned README](https://github.com/Victor-Dixon/projectscanner/blob/9a092002f0e0a08795eb5b49562436554b969484/README.md) · [Regression CI](https://github.com/Victor-Dixon/projectscanner/actions/runs/47829282005).

**Evidence:** 119 tests passed, one warning, in a successful CI run at revision 9a092002f0e0a08795eb5b49562436554b969484 (observed default head on 2026-12-21). Regression and scanner steps reported success.

**Scope:** CI evidence for the tested revision; no independent local full-suite rerun in this review.

### 3. HomeSchool Mastery — adaptive educational application

**Problem:** A practice system needs to choose appropriate content, grade answers consistently and keep learning progress locally.

**Solution:** A Flask/Jinja/SQLite project with lesson generation, grading, practice and mastery workflows.

**Inspect:** [Repository](https://github.com/Victor-Dixon/HomeSchool_Mastery) · [Canonical CI](https://github.com/Victor-Dixon/HomeSchool_Mastery/actions/runs/45739221754).

**Evidence:** Canonical CI passed at [revision 8c37081](https://github.com/Victor-Dixon/HomeSchool_Mastery/commit/8c37081e5bdabb6236fa9253c754cb1d53830ab0). At [observed newer revision f4c897d](https://github.com/Victor-Dixon/HomeSchool_Mastery/commit/f4c897d292d067fe24eaa5705d0ee896ac2daa47), six exact Git blobs matched; seven existing pure test functions were executed directly, plus 100 seeded adaptive-lesson/reward cases and eight grading checks. All passed. The intervening commit touched only Markdown planning/readiness files.

**Scope:** This independent check did not run the complete Flask test suite, use real student records, or start a live learning service.

## Six additional runnable editions

I have published six narrowly scoped, sanitized source editions of larger private projects. These are working demonstrations with focused tests, not full production applications.

| Edition | Engineering capability | Evidence |
| --- | --- | --- |
| **[TradingRobotPlug](demos/tradingrobotplug/)** | Deterministic synthetic backtest, validation and reporting | 7 tests + offline CLI smoke |
| **[Pixelscape](demos/pixelscape/)** | Lua fixed-step tick engine and offline resource simulation | 8 tests |
| **[SwarmOffice](demos/swarmoffice/)** | Typed business data models and tenant invariants | 8 tests |
| **[MeTuber](demos/metuber/)** | JavaScript filter registry and canvas image processing | 7 tests + 13-preset registry check |
| **[SocialMediaManager](demos/socialmediamanager/)** | In-memory content preview and hash-bound review | 8 tests + sample CLI |
| **[GitHub Architect Bot](demos/github-architect-bot/)** | Offline repository relationship graph and validation | 9 tests + graph CLI |

**[Explore all six editions](demos/)** · [Verification record](demos/VERIFICATION.md). All 47 focused tests passed locally. The original private repositories remain private; no live trading, social posting, customer data, camera access, or production integrations are included.

## What these projects demonstrate

| Skill | Direct example |
| --- | --- |
| Business workflow design | Invoice Desk eligibility rules and exception queue |
| Frontend JavaScript | Live sample loading and filtering |
| Python and testing | ProjectScanner regression CI and HomeSchool pure logic |
| Data handling | CSV validation, normalized grading, structured reports |
| Reliability | Pinned source, reproducible checks and clear acceptance limits |

I also build and study API integrations, trading research automation, deployment workflows, and multi-agent coordination tools. Larger private systems are represented by [sanitized case studies](CASE_STUDIES.md), not public access to operational information.

## What I am looking for

Technical opportunities in automation, software implementation, AI workflow integration, QA/testing, backend development, or technical operations. My experience is project-based and self-directed; I am interested in formal technical training and certifications to complement the work. I welcome a practical discussion or bounded technical assessment.

**Contact:** Start from my [GitHub profile](https://github.com/Victor-Dixon).

Verification snapshot: 2026-12-21. These are engineering portfolio projects, not a representation of paid client engagements or general production readiness.
