# arcos-conf-gen — Reference Index

Quick navigation to key sections across all skill files.

---

## SKILL.md (778 lines, v1.2) — Main Instructions

| Section | Lines | Description |
|---------|-------|-------------|
| Frontmatter & Key Principles | 1–19 | Skill metadata, version, core philosophy |
| Scope Boundaries | 20–40 | What the skill does and doesn't do |
| **STAGE 1: PROPOSAL** | 43–230 | Schema review workflow |
| → Step 1: Parse Feature Spec | 45–58 | Extracting feature metadata |
| → Step 2: Validate Input | 60–85 | Input validation rules |
| → Step 3: Decide Hierarchy | 86–130 | Flat vs. 2-level vs. deep decision tree |
| → Step 4: Declare Attributes | 131–180 | managedattribute pattern rules |
| → Step 5: Map CLI Commands | 181–210 | CLI pattern → code mapping |
| → Step 6: Present Proposal | 211–230 | Proposal format for human review |
| **PATTERN LIBRARY** | 232–530 | Exhaustive pattern reference |
| → Class Structure Rules | 234–250 | ABC inheritance, hierarchy patterns |
| → managedattribute Rules | 251–275 | 4-field requirement, type mapping |
| → build_config() Rules | 276–320 | Signature, assert, fail_invalid, device.configure |
| → build_unconfig() Rules | 321–340 | Delegation pattern |
| → CLI Line Patterns | 341–393 | Simple value, boolean, quoted, list, dict |
| → Child Delegation Patterns | 394–460 | mapping_values, sort, keys, child class pattern |
| → Edge Cases | 461–530 | Interface manual unconfig, cancel_empty, helpers |
| **STAGE 2: GENERATION** | 532–660 | Code generation after approval |
| → Step 7: Generate Conf Object | 534–580 | Using templates |
| → Step 8: Generate __init__.py | 581–600 | Abstract token pattern |
| → Step 9: Generate Unit Test | 601–630 | Test skeleton |
| → Step 10: Validate | 631–660 | 14-point checklist |
| **COMMON MISTAKES** | 662–720 | Do's and don'ts with examples |
| **REFERENCE OBJECTS** | 721–745 | All 5 existing conf objects table |
| **UNCONFIGURATION DECISION TREE** | 746–770 | Standard vs. manual unconfig |
| **FINAL CHECKLIST** | 771–778 | Quick validation summary |

---

## Reference Files

### feature-spec-template.md (165 lines)

The input format for defining a new conf object. Contains a blank template (lines 7–91) and a complete BFD example (lines 95–165). Covers: metadata, device-level attributes, child attributes per hierarchy level, special logic notes, expected CLI output, and test cases.

### flat-template.py (100 lines)

Code template for single-level (flat) conf objects with no children. Contains placeholder comments marked `{ATTRIBUTE_BLOCK}`, `{CONFIG_LINES}`, and `{UNCONFIG_LINES}`. Includes: ABC class, DeviceAttributes with build_config/build_unconfig, standard signature, device.configure with fail_invalid=True.

### hierarchical-template.py (155 lines)

Code template for 2+ level conf objects with child delegation. Contains DeviceAttributes with child iteration via `mapping_values()`, and a ChildAttributes inner class using `CliConfigBuilder(unconfig=unconfig)`. Children return CliConfig, never call device.configure(). Includes placeholder for sub-child delegation.

### test-template.py (64 lines)

Unit test skeleton using unittest.TestCase and Mock device. Contains: setUp with mock device (custom.instance_name='default'), test stubs for basic config, unconfiguration, and empty config. Includes commented examples for multi-child and specific-attribute tests.

### init-template.py (7 lines)

Standard `__init__.py` using `abstract.declare_token(os='arcos')` with try/except/warnings fallback. This is the only supported pattern for new code (no monkey-patching).

### patterns-reference.md (165 lines)

Quick reference card with code snippets for: imports, managedattribute declaration, type mapping table, build_config flow, build_unconfig delegation, CLI line patterns (simple value, boolean, quoted, list), child delegation, context managers (with/without cancel_empty), child class pattern, 14-point validation checklist, file locations, and existing objects reference table.

---

## Key Cross-References

| Topic | SKILL.md | patterns-reference.md | Templates |
|-------|----------|----------------------|-----------|
| Imports | Lines 534–540 | Lines 1–13 | All .py templates |
| managedattribute | Lines 251–275 | Lines 16–35 | flat/hierarchical templates |
| build_config signature | Lines 276–290 | Lines 37–56 | All .py templates |
| Child delegation | Lines 394–460 | Lines 92–99, 121–129 | hierarchical-template.py |
| Unconfig pattern | Lines 321–340, 746–770 | Lines 58–63 | All .py templates |
| 14-point checklist | Lines 631–660 | Lines 131–146 | — |
| File locations | Lines 570–580 | Lines 148–154 | — |

---

## Existing Conf Objects (for reference)

```
genielibs/pkgs/conf-pkg/src/genie/libs/conf/
├── isis/arcos/isis.py              (1417 lines) — 3-level, gold standard
├── interface/arcos/interface.py    (259 lines)  — 2-level, manual unconfig edge case
├── route_policy/arcos/route_policy.py (308 lines) — Flat with helper functions
├── segment_routing/arcos/segment_routing.py (282 lines) — Flat with nested dicts
└── static_routing/arcos/static_routing.py (287 lines) — 5-level, exception patterns
```

---

*Part of the ArcOS pyATS Orchestrator System*
