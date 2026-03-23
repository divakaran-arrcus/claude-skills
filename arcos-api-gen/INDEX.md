# arcos-api-gen — Reference Index

Quick navigation to key sections across all skill files.

---

## SKILL.md (1061 lines, v1.0) — Main Instructions

| Section | Lines | Description |
|---------|-------|-------------|
| Frontmatter & Key Principles | 1–18 | Skill metadata, version, core philosophy |
| Scope Boundaries | 20–41 | What the skill does and doesn't do |
| Feature Complexity Tiers | 44–58 | Simple / Moderate / Complex classification |
| **STAGE 1: PROPOSAL** | 61–187 | Function signature review workflow |
| → Step 1: Parse Feature Spec | 65–80 | Extracting feature metadata (10 fields) |
| → Step 2: Validate Input | 82–103 | Input validation checklist |
| → Step 3: Decide Templates | 105–124 | Decision tree for template selection |
| → Step 4: Generate Proposal | 126–180 | Proposal markdown format |
| → Step 5: Wait for Approval | 182–187 | Explicit approval gate |
| **PATTERN LIBRARY** | 190–748 | Exhaustive pattern reference |
| → Standard Imports | 196–254 | Import blocks for all 3 file types |
| → Helper Patterns | 256–325 | Context builder, safe nav, parse helper |
| → Configure Pattern | 327–382 | configure_ function structure + rules |
| → Unconfigure Pattern | 384–435 | unconfigure_ with variations |
| → No-Context Configure | 436–472 | Interface-style (no protocol context) |
| → Get Patterns | 474–557 | Dict get, scalar get, boolean is_ |
| → Verify Patterns | 559–708 | State, presence, absence, convenience |
| → __init__.py Pattern | 710–748 | Import order, __all__, rules |
| → Docstring Rules | 749–783 | Google-style by API type |
| **STAGE 2: GENERATION** | 786–972 | Code generation after approval |
| → Step 1: Generate configure.py | 790–799 | Generation sequence |
| → Step 2: Generate get.py | 801–810 | Generation sequence |
| → Step 3: Generate verify.py | 812–820 | Generation sequence |
| → Step 4: Generate __init__.py | 822–827 | Export generation |
| → Step 5: Generate Unit Test | 829–917 | Test skeleton template |
| → Step 6: Validation Checklist | 919–957 | 26-point validation |
| → Step 7: Write Files | 959–972 | File placement paths |
| **COMMON MISTAKES** | 976–1003 | DO and DON'T lists |
| **REFERENCE TABLE** | 1006–1016 | Existing implementations summary |
| **UNCONFIGURATION DECISION TREE** | 1020–1042 | CLI unconfiguration patterns |
| **FINAL CHECKLIST** | 1046–1061 | Quick pre-delivery checks |

---

## Reference Files

### api-spec-template.md
The input format for defining new APIs. Contains a blank template and a complete BFD example covering: metadata, configure operations, get operations, verify operations, CLI examples, and test cases.

### configure-template.py
Code template for configure + unconfigure function pairs. Includes: context builder helper, configure function with SubCommandFailure handling, unconfigure function with `no` prefix, config as list with `'!'` terminator.

### get-template.py
Code template for get functions with helpers. Includes: `_safe_get_{feature}()` for JSON navigation, `_parse_{feature}()` for device.parse wrapper, dict-returning get, scalar-returning get, boolean `is_` check. Handles SchemaEmptyParserError, SubCommandFailure, and generic Exception.

### verify-template.py
Code template for verify functions with Timeout polling. Includes: state verification, presence verification, and absence verification. All use `Timeout(max_time, check_interval)`, call get functions, return bool.

### init-template.py
Template for `__init__.py` with import order (get → verify → configure) and `__all__` list organized by category with section comments.

### test-template.py
Unit test skeleton using unittest.TestCase and Mock. Contains test classes for configure (basic + failure), get (basic + empty), and verify (success + timeout + presence).

### patterns-reference.md
Quick reference card condensed from SKILL.md. Contains: all import blocks, helper patterns, function pattern summaries, default parameters table, return type rules, docstring templates, __init__.py pattern, 26-point validation checklist, file locations, and existing implementations table.

---

## Key Cross-References

| Topic | SKILL.md | patterns-reference.md | Templates |
|-------|----------|----------------------|-----------|
| Imports | Lines 196–254 | Lines 1–30 | All .py templates |
| Context builder | Lines 260–276 | Lines 35–38 | configure-template.py |
| Safe navigation | Lines 288–297 | Lines 41–45 | get-template.py |
| Configure pattern | Lines 327–382 | Lines 56–62 | configure-template.py |
| Get patterns | Lines 474–557 | Lines 65–80 | get-template.py |
| Verify patterns | Lines 559–708 | Lines 83–103 | verify-template.py |
| __init__.py | Lines 710–748 | Lines 142–156 | init-template.py |
| Docstrings | Lines 749–783 | Lines 108–139 | All .py templates |
| 26-point checklist | Lines 919–957 | Lines 160–186 | — |
| File locations | Lines 959–972 | Lines 189–196 | — |

---

## Existing API Implementations (for reference)

```
genielibs/pkgs/sdk-pkg/src/genie/libs/sdk/apis/arcos/
├── isis/
│   ├── configure.py     (3929 lines, 74 funcs) — Complex, gold standard
│   ├── get.py           (739 lines, 15 funcs)  — Filtering, safe_get helper
│   ├── verify.py        (263 lines, 5 funcs)   — Timeout polling patterns
│   └── __init__.py      (217 lines, 52 exports)
├── interface/
│   ├── configure.py     (85 lines, 2 funcs)    — No protocol context
│   ├── get.py           (114 lines, 6 funcs)   — Parse helper pattern
│   └── verify.py        (162 lines, 5 funcs)   — Convenience wrappers
├── static_routing/
│   └── configure.py     (120 lines, 2 funcs)   — Simple configure only
├── route_policy/
│   └── get.py           (238 lines, 13 funcs)  — Get-heavy feature
└── version/
    ├── get.py           (71 lines, 2 funcs)    — Minimal get
    └── verify.py        (35 lines, 1 func)     — Minimal verify
```

---

*Part of the ArcOS pyATS Orchestrator System*
