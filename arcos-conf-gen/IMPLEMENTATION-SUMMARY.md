# arcos-conf-gen — Implementation Summary

**Version:** 1.2 | **Date:** March 6, 2026

This document describes the design decisions, patterns, and verification process behind the arcos-conf-gen skill. It is intended for maintainers and contributors who need to understand *why* the skill works the way it does.

---

## 1. Design Process

The skill was built by systematically analyzing all 5 existing arcOS Genie configuration objects:

| Object | File | Lines | Hierarchy |
|--------|------|-------|-----------|
| ISIS | `isis/arcos/isis.py` | 1417 | 3-level (Device → AF/Interface) |
| Interface | `interface/arcos/interface.py` | 259 | 2-level (Device → Interface) |
| RoutePolicy | `route_policy/arcos/route_policy.py` | 308 | Flat + helper functions |
| SegmentRouting | `segment_routing/arcos/segment_routing.py` | 282 | Flat + nested dicts |
| StaticRouting | `static_routing/arcos/static_routing.py` | 287 | 5-level deep |

Every pattern, convention, and rule in SKILL.md was extracted from these real implementations. Where the 5 objects diverge (which they do in several places), explicit architectural decisions were made and documented below.

## 2. Architectural Decisions

Four key areas where the existing code diverges were resolved with explicit decisions:

### 2.1 Where device.configure() Is Called

**Divergence:** ISIS, Interface, RoutePolicy, and SegmentRouting call `device.configure()` only at the DeviceAttributes level. StaticRouting calls it at all 4 levels.

**Decision:** Standardize on the ISIS pattern — only DeviceAttributes calls `device.configure()`. Children return CliConfig for the parent to collect.

**Rationale:** The ISIS pattern is cleaner: configuration is assembled bottom-up and applied once at the top. StaticRouting's multi-level apply was likely an early design choice and is noted as the sole exception.

### 2.2 Child CliConfigBuilder Initialization

**Divergence:** ISIS, RoutePolicy, SegmentRouting, and StaticRouting use `CliConfigBuilder(unconfig=unconfig)` at child levels. Interface uses `CliConfigBuilder(unconfig=False)` with manual "no" lines.

**Decision:** Standard pattern is `CliConfigBuilder(unconfig=unconfig)` — pass through the unconfig flag. The Interface manual-unconfig approach is an edge case for when you need fine-grained control over which attributes get unconfigured.

**Rationale:** Passing `unconfig=unconfig` lets CliConfigBuilder auto-prepend "no" when unconfiguring, which is simpler and less error-prone. Manual "no" lines are only needed when the standard "no" prefix doesn't match arcOS CLI syntax.

### 2.3 fail_invalid=True on device.configure()

**Divergence:** Only StaticRouting uses `fail_invalid=True`. ISIS, Interface, RoutePolicy, and SegmentRouting omit it.

**Decision:** Standardize on `fail_invalid=True` for all new code.

**Rationale:** Failing on invalid configuration is strictly better — it surfaces errors immediately rather than silently accepting bad config. The older objects simply predate this practice.

### 2.4 __init__.py Pattern

**Divergence:** 4 of 5 objects use the simple `abstract.declare_token(os='arcos')` pattern. Interface uses a complex monkey-patching approach that replaces the base Interface class.

**Decision:** Use the simple abstract token pattern for all new code. Do not replicate monkey-patching.

**Rationale:** Monkey-patching was a workaround for Interface's special needs (transparent ArcOS detection). It's fragile and hard to maintain. The simple pattern is standard across the pyATS ecosystem.

## 3. Pattern Extraction

### 3.1 Class Structure

Every conf object follows this shape:

```
FeatureName(ABC)                        ← Root class, always ABC
└── DeviceAttributes(ABC)               ← Always present, always ABC
    └── ChildAttributes(ABC)            ← Optional, for hierarchical features
        └── GrandchildAttributes(ABC)   ← Optional, for deeper nesting
```

All classes inherit from ABC (Abstract Base Class). No conf object inherits from CliConfig or any Genie base class directly — they compose CliConfig objects instead.

### 3.2 managedattribute Pattern

Used by ISIS and StaticRouting for typed, validated configuration attributes. Always has 4 fields:

```python
attr_name = managedattribute(
    name='attr_name',                                    # Must match variable name
    default=None,                                        # Always None
    type=(None, managedattribute.test_istype(str)),     # (None, type_check)
    doc='Human readable description'                     # Required for new code
)
```

RoutePolicy, SegmentRouting, and Interface skip managedattribute entirely — they use dict-based or delegation-based configuration instead.

### 3.3 build_config() Signature

DeviceAttributes level: `(self, apply=True, attributes=None, unconfig=False, **kwargs)`
Child levels: `(self, apply=False, attributes=None, unconfig=False, **kwargs)`

The `apply=False` default at child levels ensures children never accidentally apply config directly. The parent calls `sub.build_config(apply=False, ...)` to collect child configs.

### 3.4 Unconfiguration Strategy

Standard pattern: `build_unconfig()` delegates to `build_config(..., unconfig=True)`. The `CliConfigBuilder(unconfig=unconfig)` then auto-prepends "no" to each `append_line()` call.

Edge case (Interface only): `CliConfigBuilder(unconfig=False)` with explicit "no" lines in an if/else branch. Use this only when the standard "no" prefix doesn't match the CLI syntax.

### 3.5 CLI Context Management

Network-instance and protocol contexts use nested `submode_context()`:

```python
with configurations.submode_context(f'network-instance {instance_name}'):
    with configurations.submode_context(f'protocol {PROTO} {pid}'):
        # configuration lines
```

The optional `cancel_empty=True` parameter (Interface pattern) skips empty blocks. Only use when an empty child block would cause issues.

## 4. Verification Process

### 4.1 14-Point Validation Checklist

Every generated conf object is validated against 14 points:

1. Root class inherits ABC
2. DeviceAttributes inner class inherits ABC
3. All managedattributes have: name, default, type, doc
4. build_config() signature matches standard
5. build_unconfig() delegates to build_config with unconfig=True
6. Both config and unconfig branches handle all attributes
7. Instance name from device.custom with 'default' fallback
8. append_line() uses f-strings
9. submode_context() for nesting
10. mapping_values(..., sort=True) for child delegation
11. CliConfig return wrapping correct
12. No device.configure() at child levels (DeviceAttributes only)
13. Imports complete (ABC, AttributesHelper, CliConfigBuilder, CliConfig; managedattribute if used)
14. No syntax errors

### 4.2 Audit History

The SKILL.md has been through two complete audit passes against all 5 existing conf objects:

**Audit 1 (v1.0 → v1.1):** Found 14 discrepancies. All fixed:
- Child class CliConfigBuilder pattern corrected (unconfig=False → unconfig=unconfig)
- keys= parameter documented for mapping_values
- assert not kwargs marked as recommended (not all objects use it)
- fail_invalid=True standardized for new code
- device.configure() restricted to DeviceAttributes only
- Unconfiguration decision tree corrected
- Conditional imports clarified
- Common mistakes section expanded

**Audit 2 (v1.1 → v1.2):** Found 2 minor issues:
- StaticRouting exception added to device.configure() rule (3 locations)
- Reference table line counts corrected (RoutePolicy 308, SegmentRouting 282, StaticRouting 287)

## 5. File Inventory

```
arcos-conf-gen/
├── SKILL.md                    (778 lines, v1.2) — Main skill instructions
├── README.md                   — Quick-start guide
├── IMPLEMENTATION-SUMMARY.md   — This file
├── INDEX.md                    — Reference index with line numbers
└── references/
    ├── feature-spec-template.md    (165 lines) — Feature spec input format + BFD example
    ├── flat-template.py            (100 lines) — Template for flat conf objects
    ├── hierarchical-template.py    (155 lines) — Template for 2+ level conf objects
    ├── test-template.py            (64 lines)  — Unit test skeleton
    ├── init-template.py            (7 lines)   — Standard __init__.py
    └── patterns-reference.md       (165 lines) — Quick reference card
```

## 6. Usage in the Orchestrator

The arcos-conf-gen skill is Skill 2 in the project's skills catalog (SKILLS-CATALOG.md). It fits into the development pipeline as follows:

```
arcos-parser-gen (Skill 1)   →  Parsers for show commands
arcos-conf-gen  (Skill 2)    →  Config objects for device state
arcos-api-gen   (Skill 3)    →  SDK APIs that use parsers + conf objects
arcos-script-gen (Skill 5)   →  Test scripts that use APIs
```

Each skill follows the same approval-gated workflow: propose → review → approve → generate. The orchestrator tracks progress in `orchestrator/tracker.md`.

---

*Part of the ArcOS pyATS Orchestrator System*
