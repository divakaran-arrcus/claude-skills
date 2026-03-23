# arcos-api-gen — ArcOS SDK API Generator

**Version:** 1.0 | **Status:** Built, pattern-driven from 6 existing implementations

Generate pyATS Genie SDK API functions (configure, get, verify) for arcOS features using an approval-gated two-stage workflow.

---

## Quick Start

Describe your feature and Claude will pick up this skill automatically:

```
"Generate APIs for BFD. Here's the feature spec: [paste]"
```

Or explicitly invoke:

```
"Use the arcos-api-gen skill to create APIs for VRRP"
```

Or provide CLI docs and JSON output:

```
"Create APIs for BGP based on Command_Line_Interface/Border_Gateway_Protocol.adoc and these show command outputs: [paste]"
```

---

## Workflow

### Stage 1 — PROPOSE (requires human approval)

1. Parse feature specification (name, complexity, operations list)
2. Validate input (naming conventions, unconfigure pairs, parser dependencies)
3. Choose templates based on complexity tier
4. Present proposal with function signatures, parameters, and return types
5. Wait for explicit approval — iterate on feedback if needed

### Stage 2 — GENERATE (only after explicit "approved")

1. Generate configure.py (configure + unconfigure function pairs)
2. Generate get.py (state retrieval functions wrapping parsers)
3. Generate verify.py (polling verification functions using Timeout)
4. Generate __init__.py (exports and __all__ list)
5. Generate unit test skeleton
6. Run 26-point validation checklist
7. Write files to correct repo locations

**Nothing is generated until you approve.** The proposal can go through multiple review-revise cycles.

---

## What Gets Generated

For each feature, the skill produces **4 API files** and **1 test file**:

| File | Content | Pattern Source |
|------|---------|---------------|
| `configure.py` | configure_ + unconfigure_ pairs | ISIS (74 funcs), Interface (2 funcs) |
| `get.py` | get_ functions + is_ boolean checks | ISIS (15 funcs), RoutePolicy (13 funcs) |
| `verify.py` | verify_ polling functions | ISIS (5 funcs), Interface (5 funcs) |
| `__init__.py` | Exports + __all__ | ISIS (52 exports) |
| `test_{feature}_apis.py` | Unit test skeleton | Mock-based, 3 test classes |

---

## Input Format

Fill out `references/api-spec-template.md` with your feature details, or provide the information interactively. The template covers:

- Feature metadata (name, display name, protocol token, complexity)
- Configure operations (function name, parameters, CLI command)
- Get operations (function name, return type, parser command)
- Verify operations (function name, what it polls)
- CLI examples and test cases

See the BFD example in the template for a complete sample.

---

## Feature Complexity Tiers

| Tier | Examples | Configure | Get | Verify | Est. Lines |
|------|----------|-----------|-----|--------|------------|
| Simple | version, static-route | 2–4 | 2–3 | 1 | 100–250 |
| Moderate | interface, route-policy | 4–8 | 6–10 | 3–5 | 300–600 |
| Complex | isis, bgp | 30–74+ | 10–15 | 5+ | 2000–4000+ |

---

## Output Locations

Generated files go to standard pyATS paths:

```
API files:
  genielibs/pkgs/sdk-pkg/src/genie/libs/sdk/apis/arcos/{feature}/configure.py
  genielibs/pkgs/sdk-pkg/src/genie/libs/sdk/apis/arcos/{feature}/get.py
  genielibs/pkgs/sdk-pkg/src/genie/libs/sdk/apis/arcos/{feature}/verify.py
  genielibs/pkgs/sdk-pkg/src/genie/libs/sdk/apis/arcos/{feature}/__init__.py

Test file:
  genielibs/pkgs/sdk-pkg/tests/arcos/test_{feature}_apis.py
```

---

## Files in This Skill

```
arcos-api-gen/
├── SKILL.md                              ← Main instructions (1061 lines, v1.0)
├── README.md                             ← This file
├── INDEX.md                              ← Reference index with section line numbers
└── references/
    ├── api-spec-template.md              ← Input format + BFD example
    ├── configure-template.py             ← Template: configure + unconfigure pairs
    ├── get-template.py                   ← Template: get functions with helpers
    ├── verify-template.py                ← Template: verify with Timeout polling
    ├── init-template.py                  ← Template: __init__.py with exports
    ├── test-template.py                  ← Unit test skeleton
    └── patterns-reference.md             ← Quick reference card (all patterns + checklist)
```

---

## Key Design Decisions

| Decision | Rule | Rationale |
|----------|------|-----------|
| 3 files not 4 | configure.py has both configure_ and unconfigure_ | Always paired, matches existing pattern |
| Config as list | `device.configure([context, cmd, '!'])` | All existing code uses list format |
| Error patterns differ by type | SubCommandFailure (configure), {} (get), bool (verify) | Matches what callers expect |
| Type hints conditional | Required in get/verify, optional in configure | Matches existing code style |
| Verify calls get | Never device.parse() directly in verify | Separation of concerns |
| Single approval gate | Only Stage 1 needs approval | Once signatures approved, generation is deterministic |

---

## Reference Implementations

| Feature | configure.py | get.py | verify.py | Best For |
|---------|-------------|--------|-----------|----------|
| **ISIS** | 3929 lines, 74 funcs | 739 lines, 15 funcs | 263 lines, 5 funcs | Complex: context builder, many pairs, filtering |
| **Interface** | 85 lines, 2 funcs | 114 lines, 6 funcs | 162 lines, 5 funcs | Moderate: no protocol context, parse helper |
| **StaticRouting** | 120 lines, 2 funcs | — | — | Simple: configure only |
| **RoutePolicy** | — | 238 lines, 13 funcs | — | Get-heavy: many extraction functions |
| **Version** | — | 71 lines, 2 funcs | 35 lines, 1 func | Simple: minimal get + verify |

All reference files at: `genielibs/pkgs/sdk-pkg/src/genie/libs/sdk/apis/arcos/{feature}/`

---

## 26-Point Validation Checklist

Every generated API set is validated against 26 checks covering configure.py (7), get.py (6), verify.py (6), and general (7). See `references/patterns-reference.md` for the full checklist.

---

*Part of the ArcOS pyATS Orchestrator System*
