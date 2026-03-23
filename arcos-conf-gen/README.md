# arcos-conf-gen — ArcOS Configuration Object Generator

**Version:** 1.2 | **Status:** Built, verified against all 5 existing conf objects

Generate pyATS Genie configuration objects (Conf classes) for arcOS features using an approval-gated two-stage workflow.

---

## Quick Start

Describe your feature and Claude will pick up this skill automatically:

```
"Generate a conf object for BFD. Here's the feature spec: [paste]"
```

Or explicitly invoke:

```
"Use the arcos-conf-gen skill to create a conf object for VRRP"
```

Or provide CLI docs and let the skill extract what it needs:

```
"Create a conf object for BGP based on the CLI docs in Command_Line_Interface/Border_Gateway_Protocol.adoc"
```

---

## Workflow

### Stage 1 — PROPOSE (requires human approval)

1. Parse feature specification (or build one interactively)
2. Decide hierarchy depth (flat vs. 2-level vs. 3-level vs. deep)
3. Declare `managedattribute` definitions with type validation
4. Map CLI commands to `build_config()` patterns
5. Present proposal in conversation for review

### Stage 2 — GENERATE (only after explicit "approved")

1. Generate conf object Python file from template
2. Generate `__init__.py` with abstraction token registration
3. Generate unit test skeleton
4. Run 14-point validation checklist
5. Write files to correct repo locations

**Nothing is generated until you approve.** The proposal can go through multiple review-revise cycles.

---

## Input Format

Fill out `references/feature-spec-template.md` with your feature details, or provide the information interactively. The template covers:

- Feature name and display name
- Hierarchy depth and children
- Attribute definitions (name, type, CLI command, description)
- Unconfiguration strategy
- Expected CLI output examples
- Test cases

See the BFD example in the template for a complete sample.

---

## Output Locations

Generated files go to standard pyATS paths:

```
Conf object:  genielibs/pkgs/conf-pkg/src/genie/libs/conf/{feature}/arcos/{feature}.py
__init__.py:  genielibs/pkgs/conf-pkg/src/genie/libs/conf/{feature}/arcos/__init__.py
Unit test:    genielibs/pkgs/conf-pkg/tests/arcos/test_{feature}.py
```

---

## Files in This Skill

```
arcos-conf-gen/
├── SKILL.md                              ← Main instructions (778 lines, v1.2)
├── README.md                             ← This file
├── IMPLEMENTATION-SUMMARY.md             ← Design decisions & verification history
├── INDEX.md                              ← Reference index with section line numbers
└── references/
    ├── feature-spec-template.md          ← Input format + BFD example
    ├── flat-template.py                  ← Template: single-level conf object
    ├── hierarchical-template.py          ← Template: 2+ level with children
    ├── test-template.py                  ← Unit test skeleton
    ├── init-template.py                  ← Standard __init__.py
    └── patterns-reference.md             ← Quick reference card (patterns, types, checklist)
```

---

## Key Design Decisions

These decisions were made by analyzing divergences across the 5 existing conf objects:

| Decision | Rule for New Code | Exception |
|----------|-------------------|-----------|
| device.configure() location | DeviceAttributes only | StaticRouting (all levels) |
| Child CliConfigBuilder | `CliConfigBuilder(unconfig=unconfig)` | Interface (`unconfig=False` + manual "no") |
| fail_invalid parameter | Always `fail_invalid=True` | Older objects omit it |
| __init__.py pattern | Simple `abstract.declare_token(os='arcos')` | Interface (monkey-patching) |

---

## Reference Implementations

| Feature | Path | Lines | Hierarchy | Best For |
|---------|------|-------|-----------|----------|
| **ISIS** | `isis/arcos/isis.py` | 1417 | 3-level | Complex multi-level, gold standard |
| **Interface** | `interface/arcos/interface.py` | 259 | 2-level | Manual unconfig, subinterface IPs |
| **RoutePolicy** | `route_policy/arcos/route_policy.py` | 308 | Flat + helpers | Helper functions, dict config |
| **SegmentRouting** | `segment_routing/arcos/segment_routing.py` | 282 | Flat + nested dicts | Mixed dict/object attributes |
| **StaticRouting** | `static_routing/arcos/static_routing.py` | 287 | 5-level deep | Cascading delegation |

All reference objects are in `genielibs/pkgs/conf-pkg/src/genie/libs/conf/`.

---

## 14-Point Validation Checklist

Every generated conf object is validated against:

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
12. No device.configure() at child levels
13. Imports complete
14. No syntax errors

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-03-05 | Initial build from 5 conf object analysis |
| 1.1 | 2026-03-06 | 14 fixes from first audit pass (child patterns, keys=, fail_invalid, etc.) |
| 1.2 | 2026-03-06 | Second audit pass — StaticRouting exceptions noted, line counts corrected |

---

*Part of the ArcOS pyATS Orchestrator System*
