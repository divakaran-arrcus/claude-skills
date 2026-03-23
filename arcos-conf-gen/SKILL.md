---
name: arcos-conf-gen
description: Generate pyATS Genie configuration objects (Conf classes) for arcOS using an approval-gated workflow. Use when you need to create a conf object for an arcOS feature that generates CLI commands via build_config(). The skill enforces a two-stage process: Stage 1 proposes the class hierarchy and managedattribute declarations for review. Only after explicit approval does Stage 2 generate the actual conf object code, __init__.py, and unit test skeleton. All conf objects follow established patterns from 5 existing implementations (ISIS, Interface, RoutePolicy, SegmentRouting, StaticRouting).
---

# ArcOS Configuration Object Generator Skill

**Version:** 1.2
**Date:** 2026-03-06

This skill implements an approval-gated workflow for generating pyATS Genie configuration objects (Conf classes) for arcOS. These are Python classes that represent device configuration state and generate CLI commands via `build_config()`.

## Key Principles

- **Approval-gated workflow** — Class hierarchy must be proposed, reviewed, and approved before any code is written
- **Pattern-driven** — All conf objects follow established patterns extracted from 5 existing implementations
- **No code without review** — Proposals presented in conversation; code generated only after explicit approval
- **Reusable templates** — Flat, hierarchical, and deep-nesting templates cover all hierarchy depths

## Scope Boundaries

### What This Skill DOES

- Generate fully-functional conf objects from a feature specification
- Follow all established patterns and conventions from existing code
- Validate generated code against a 14-point checklist
- Present code for human review before writing files
- Write approved files to correct repo locations
- Handle hierarchies from flat to 5+ levels
- Generate unit test skeletons

### What This Skill DOES NOT

- Write parser code (use arcos-parser-gen instead)
- Write API code (use arcos-api-gen instead)
- Write test implementations (user writes tests)
- Push to git or create commits (user does this)
- Create feature specifications (user provides spec)
- Validate against live devices (unit tests only)

---

## STAGE 1: PROPOSAL (Schema Review)

### Step 1: Parse Feature Specification

The user provides a feature specification. Extract:

1. **Feature Name** — snake_case (e.g., `bfd`, `bgp`, `vrrp`)
2. **Feature Display** — Title Case (e.g., `BFD`, `BGP`, `VRRP`)
3. **Hierarchy Depth** — flat, 2-level, 3-level, or n-level
4. **Network-Instance Needed** — yes/no
5. **Protocol Name** — if needed (e.g., `ISIS`, `BGP`, `STATIC`)
6. **Attributes** — For each attribute: name, type, default, doc
7. **Children** — For each nesting level: child name, collection attr, identifier, context command, child attributes
8. **Special Logic** — Any custom build_config() logic beyond standard patterns

If the user hasn't provided a formal spec, ask them to provide one using the template in `references/feature-spec-template.md`, or help them create one interactively.

### Step 2: Validate Input

Run this checklist before proceeding:

```
□ Feature name is snake_case
□ Feature class name is valid PascalCase (auto-derived)
□ All attribute names are snake_case
□ All attribute types are valid: str, int, bool, list, dict, or combinations
□ All attributes have documentation
□ Hierarchy structure is acyclic
□ Child collection names follow {child}_attr pattern
□ Child identifiers are valid: self.{attr}
□ CLI context commands match ArcOS patterns
□ No conflicting attribute names between levels
□ Special logic is syntactically valid Python
```

If validation fails, report specific errors and ask user to fix.

### Step 3: Choose Template

Use this decision tree:

```
Is the configuration object FLAT (single level)?
├─ YES → Use FLAT template
│        Single DeviceAttributes class
│        No nested *Attributes classes
│        Example: RoutePolicy, SegmentRouting
│
└─ NO → How many nesting levels?
    ├─ 2 LEVELS → Use TWO-LEVEL template
    │             DeviceAttributes + one ChildAttributes class
    │             Example: Interface (Device→InterfaceAttributes)
    │
    ├─ 3 LEVELS → Use THREE-LEVEL template
    │             DeviceAttributes + 2 nested classes
    │             Example: ISIS (Device→AddressFamily→Interface)
    │
    └─ 4+ LEVELS → Use DEEP-NESTING template
                   Cascade pattern with many levels
                   Example: StaticRouting (Device→VRF→AF→Route→NextHop)
```

Then determine CLI context:

```
Does configuration go under network-instance + protocol?
├─ YES → Wrap in:
│        with configurations.submode_context(f'network-instance {instance_name}'):
│            with configurations.submode_context(f'protocol {PROTO} {pid}'):
│                [config]
│
├─ NO (network-instance only) → Wrap in:
│     with configurations.submode_context(f'network-instance {instance_name}'):
│         [config]
│
└─ NO (global/other) → Direct append_line() calls
```

Then determine unconfiguration strategy:

```
Does the feature need per-attribute 'no' logic (like Interface)?
├─ YES (rare) → Build both branches in build_config()
│               Use CliConfigBuilder(unconfig=False) at child levels
│               Manually emit 'no' lines in unconfig branch
│               Use cancel_empty=True on submode_context
│
└─ NO (standard — use this for almost all new conf objects)
    → Use delegation pattern
      build_unconfig() delegates to build_config(..., unconfig=True)
      CliConfigBuilder(unconfig=unconfig) at all levels
      CliConfigBuilder handles 'no' prefix automatically
```

### Step 4: Generate Proposal

Present a proposal that includes:

1. **Feature summary** — Name, hierarchy diagram, attribute count
2. **Class hierarchy** — Visual tree of classes
3. **Attribute declarations** — Full list with types and docs
4. **CLI output example** — What build_config() should produce
5. **Comparison** — Which existing conf object is most similar

Format:

```markdown
## Conf Object Proposal: {FeatureName}

### Hierarchy
{FeatureName}
 └─ DeviceAttributes
     ├─ [global attributes]
     ├─ {Child1Name}Attributes
     │   └─ [child1 attributes]
     └─ {Child2Name}Attributes
         └─ [child2 attributes]

### Attributes ({count} total)

**Device Level:**
- `attribute_name` (str) — Description

**{Child} Level:**
- `child_attribute` (int) — Description

### Expected CLI Output
```
network-instance default
 protocol {PROTO} default
  attribute value
  !
```

### Most Similar Existing Object: {name} ({why})
```

### Step 5: Wait for Approval

Ask the user:
- **A) Approve** — Proceed to Stage 2
- **B) Request changes** — User provides specific feedback, iterate
- **C) Start over** — New specification

Do NOT proceed to Stage 2 until the user explicitly approves.

---

## STAGE 2: CODE GENERATION (After Approval)

### Step 1: Generate Conf Object File

Generate `{feature}.py` following these rules:

#### File Header (Standard)

```python
#!/usr/bin/env python3
"""
Native ArcOS {FeatureDisplay} configuration plugin for Genie.

Implements device-specific DeviceAttributes for ArcOS routers.
Handles {brief description of what this generates}.
"""

from abc import ABC
import logging

from genie.decorator import managedattribute          # Include when class declares managedattributes
from genie.conf.base.attributes import AttributesHelper
from genie.conf.base.cli import CliConfigBuilder
from genie.conf.base.config import CliConfig

logger = logging.getLogger(__name__)
```

Import rules:
- `ABC`, `logging`, `AttributesHelper`, `CliConfigBuilder`, `CliConfig` — ALWAYS required
- `managedattribute` — Include ONLY when the class declares `managedattribute` attributes (e.g., ISIS, StaticRouting). Omit for dict-based conf objects (e.g., RoutePolicy, SegmentRouting, Interface)
- `from typing import Any, Dict` — Include when using helper functions with type hints (e.g., RoutePolicy pattern)
- `from __future__ import annotations` — Optional; use when you need forward-reference type hints (RoutePolicy uses this)

#### Root Class

```python
class {FeatureName}(ABC):
    """ArcOS-specific {FeatureDisplay} implementation for Genie."""

    class DeviceAttributes(ABC):
        """Device-level {FeatureDisplay} attributes for ArcOS."""
```

Rules:
- Root class ALWAYS inherits from `ABC`
- Root class is named after the feature in PascalCase
- MUST contain a `DeviceAttributes` inner class that also inherits from `ABC`
- Root class is never instantiated directly

#### Managed Attribute Declarations

Every attribute MUST have all 4 fields:

```python
attribute_name = managedattribute(
    name='attribute_name',
    default=None,
    type=(None, managedattribute.test_istype(str)),
    doc='Human readable description'
)
```

Type mapping:

| Input Type | Type Spec |
|------------|-----------|
| `str` | `managedattribute.test_istype(str)` |
| `int` | `managedattribute.test_istype(int)` |
| `bool` | `managedattribute.test_istype(bool)` |
| `list` | `managedattribute.test_istype(list)` |
| `str\|list` | `managedattribute.test_istype((str, list))` |
| `dict` | `managedattribute.test_istype(dict)` |

Rules:
- Default is ALWAYS `None` (never `[]`, `{}`, `""`, or `False`)
- Type spec ALWAYS starts with `(None, ...)` to allow None
- `name=` MUST match the Python attribute name exactly
- `doc=` is MANDATORY — never omit

#### build_config() Method

Standard signature (NEVER deviate):

```python
def build_config(self, apply=True, attributes=None, unconfig=False, **kwargs):
```

Standard flow:

```python
def build_config(self, apply=True, attributes=None, unconfig=False, **kwargs):
    """Build {feature} configuration for ArcOS device."""
    assert not kwargs, f"Unexpected kwargs: {kwargs}"
    attributes = AttributesHelper(self, attributes)
    configurations = CliConfigBuilder(unconfig=unconfig)

    # Extract network instance name
    instance_name = getattr(self.device, 'custom', {}).get('instance_name', 'default')

    if unconfig:
        # Unconfiguration branch
        ...
    else:
        # Configuration branch
        ...

    # Apply or return
    if apply:
        if configurations:
            self.device.configure(str(configurations), fail_invalid=True)
    else:
        return CliConfig(
            device=self.device,
            unconfig=unconfig,
            cli_config=configurations,
        )
```

Rules:
- `assert not kwargs` — Recommended first line (ISIS uses this; Interface and StaticRouting omit it). Include in all new code.
- `AttributesHelper(self, attributes)` — ALWAYS next line after assert
- `CliConfigBuilder(unconfig=unconfig)` — Standard; use `unconfig=False` only for Interface-like manual unconfig
- Instance name from `self.device.custom` with `'default'` fallback — ALWAYS
- `fail_invalid=True` on `device.configure()` — ALWAYS for new code (only StaticRouting has this currently; ISIS doesn't — but we standardize on it going forward)
- Return `CliConfig` wrapper when `apply=False` — ALWAYS
- `device.configure()` — ONLY at DeviceAttributes level. Children NEVER call `device.configure()` — they return CliConfig for the parent to collect. (Note: StaticRouting is the one exception — it calls device.configure() at all 4 levels. Do NOT follow that pattern for new code.)

#### build_unconfig() Method

Standard delegation (use for almost all conf objects):

```python
def build_unconfig(self, apply=True, attributes=None, **kwargs):
    """Build unconfiguration for {FeatureDisplay}."""
    return self.build_config(
        apply=apply,
        attributes=attributes,
        unconfig=True,
        **kwargs,
    )
```

#### CLI Line Generation Patterns

**Simple line:**
```python
value = attributes.value('attribute_name')
if value is not None:
    configurations.append_line(f'command {value}')
```

**Boolean to true/false:**
```python
flag = attributes.value('enabled')
if flag is not None:
    flag_str = 'true' if flag else 'false'
    configurations.append_line(f'enabled {flag_str}')
```

**Quoted string:**
```python
description = attributes.value('description')
if description:
    configurations.append_line(f'description "{description}"')
```

**List in brackets:**
```python
items = attributes.value('item_list')
if items:
    if isinstance(items, (list, tuple)):
        items_str = ' '.join(str(i) for i in items)
        configurations.append_line(f'command [ {items_str} ]')
    else:
        configurations.append_line(f'command [ {items} ]')
```

**Dictionary iteration:**
```python
policies = attributes.value('policy_definitions')
if policies:
    for name in sorted(policies.keys()):
        entry = policies[name]
        configurations.append_line(f'policy {name}')
```

#### Child Delegation Pattern

For hierarchical conf objects, delegate to children:

```python
for sub, child_attributes in attributes.mapping_values('child_attr', sort=True):
    child_config = sub.build_config(
        apply=False,
        attributes=child_attributes,
        unconfig=unconfig,
    )
    if child_config:
        configurations.append_block(child_config)
```

Rules:
- ALWAYS use `sort=True` in `mapping_values()` for deterministic output
- ALWAYS use `apply=False` for child levels
- Check `if child_config:` before appending block
- **`keys=` parameter** — Use `keys=self.{collection}` to filter which children to iterate. ISIS uses `keys=self.interfaces` to iterate only configured interfaces; Interface uses `keys=self.interfaces`. Omit `keys=` to iterate all children (StaticRouting pattern).

#### Child Attributes Class Pattern

**Standard pattern** (ISIS, StaticRouting — use this by default):

```python
class {ChildName}Attributes(ABC):
    """Per-{child} attributes for ArcOS."""

    # managedattribute declarations...

    def build_config(self, apply=False, attributes=None, unconfig=False, **kwargs):
        """Build configuration for a specific {child}."""
        assert not kwargs, f"Unexpected kwargs: {kwargs}"
        attributes = AttributesHelper(self, attributes)
        configurations = CliConfigBuilder(unconfig=unconfig)

        child_id = self.{identifier_attr}

        with configurations.submode_context(f'{context_cmd} {child_id}'):
            # Config lines
            value = attributes.value('some_attr')
            if value is not None:
                configurations.append_line(f'command {value}')

            # Delegate to sub-children if any
            for sub, sub_attrs in attributes.mapping_values('sub_child_attr', sort=True):
                configurations.append_block(
                    sub.build_config(apply=False, attributes=sub_attrs, unconfig=unconfig)
                )

        return CliConfig(
            device=self.device,
            unconfig=unconfig,
            cli_config=configurations,
        )
```

Rules:
- `apply=False` in signature — children NEVER apply directly; only DeviceAttributes calls `device.configure()`
- `CliConfigBuilder(unconfig=unconfig)` — pass through the unconfig flag (standard pattern)
- `cancel_empty=True` — OPTIONAL; use when child blocks might be empty and you want to suppress them (Interface pattern uses this)
- `assert not kwargs` — recommended best practice (ISIS uses this; Interface and StaticRouting omit it)
- ALWAYS return `CliConfig` wrapper
- Children NEVER call `device.configure()` — they always return config for the parent to collect (StaticRouting is the sole exception; don't replicate that pattern)

**Interface-like manual unconfig** (edge case — use only when `CliConfigBuilder(unconfig=True)` doesn't produce correct output):

```python
configurations = CliConfigBuilder(unconfig=False)  # Always False for manual unconfig

with configurations.submode_context(f'{context_cmd} {child_id}', cancel_empty=True):
    if unconfig:
        # Manually emit 'no' lines
        value = attributes.value('description')
        if value:
            configurations.append_line('no description')
    else:
        value = attributes.value('description')
        if value:
            configurations.append_line(f'description "{value}"')
```

### Step 2: Generate __init__.py

Standard content (same for all features):

```python
# Enable abstraction using this directory name as the abstraction token
try:
    from genie import abstract
    abstract.declare_token(os='arcos')
except Exception as e:
    import warnings
    warnings.warn('Could not declare abstraction token: ' + str(e))
```

No explicit imports needed — Genie's abstract system auto-discovers by name matching.

### Step 3: Generate Test Skeleton

```python
from unittest import TestCase
from unittest.mock import Mock

from genie.libs.conf.{feature} import {FeatureName}


class Test{FeatureName}(TestCase):
    """Unit tests for {FeatureName} configuration object."""

    def setUp(self):
        """Set up test fixtures."""
        self.device = Mock()
        self.device.name = 'test-device'
        self.device.custom = {'instance_name': 'default'}

    def test_{feature}_basic_config(self):
        """Test basic {feature} configuration generates expected CLI."""
        # TODO: Create {feature} object with attributes
        # TODO: Call build_config(apply=False)
        # TODO: Assert expected CLI lines in output
        pass

    def test_{feature}_unconfig(self):
        """Test {feature} unconfiguration generates expected CLI."""
        # TODO: Create {feature} object with attributes
        # TODO: Call build_unconfig(apply=False)
        # TODO: Assert expected 'no' CLI lines in output
        pass

    def test_{feature}_empty_config(self):
        """Test {feature} with no attributes generates empty config."""
        # TODO: Create {feature} object with no attributes set
        # TODO: Verify config is empty or minimal
        pass
```

### Step 4: Validate Generated Code

Run this 14-point checklist against the generated code:

```
□  1. Root class inherits from ABC
□  2. DeviceAttributes inner class present and inherits from ABC
□  3. All managedattribute declarations have: name, default, type, doc
□  4. build_config() signature: (self, apply=True, attributes=None, unconfig=False, **kwargs)
□  5. build_unconfig() delegates to build_config(..., unconfig=True)
□  6. Both config and unconfig branches handle all attributes
□  7. Instance name extracted from device.custom with 'default' fallback
□  8. All append_line() calls use f-strings with appropriate quoting
□  9. Nested contexts use submode_context() correctly
□ 10. All child delegations use mapping_values(..., sort=True)
□ 11. CliConfig return wrapping uses device, unconfig, cli_config params
□ 12. No device.configure() at sub-levels (only at DeviceAttributes with apply=True)
□ 13. Imports are complete: ABC, AttributesHelper, CliConfigBuilder, CliConfig (always); managedattribute (if used)
□ 14. No syntax errors (verify with Python ast.parse)
```

If any check fails, fix before presenting to user.

### Step 5: Present Generated Code

Show all 3 files:

```
File 1: {feature}.py (full conf object)
File 2: __init__.py (registration)
File 3: test_{feature}.py (test skeleton)
```

Show comparison with the most similar existing conf object.

Ask user:
- **A) Approve and write files** — Write to repos
- **B) Make changes** — User provides feedback, iterate
- **C) Start over** — New specification

### Step 6: Write Files (After Approval)

Write to these locations:

```
1. genielibs/pkgs/conf-pkg/src/genie/libs/conf/{feature}/arcos/{feature}.py
2. genielibs/pkgs/conf-pkg/src/genie/libs/conf/{feature}/arcos/__init__.py
3. genielibs/pkgs/conf-pkg/tests/arcos/test_{feature}.py
```

Confirm all files written and show paths.

### Step 7: Completion Summary

```
## Completion Summary

- **Feature:** {feature_name}
- **Files created:** 3
- **Lines of code:** {count}
- **Classes generated:** {count}
- **Attributes defined:** {count}
- **Hierarchy depth:** {depth}
- **Ready for:** Manual test, code review, upstream submission

### Files
1. {path to conf object}
2. {path to __init__.py}
3. {path to test skeleton}
```

---

## EDGE CASES & SPECIAL PATTERNS

### Edge Case 1: Interface-like Manual Unconfig

When `CliConfigBuilder(unconfig=True)` doesn't produce correct output for a child class (e.g., Interface needs explicit 'no' lines for per-attribute unconfig rather than deleting the whole block), use this pattern:

```python
configurations = CliConfigBuilder(unconfig=False)  # Always False — we emit 'no' manually

with configurations.submode_context(f'interface {intf_name}', cancel_empty=True):
    if unconfig:
        description = attributes.value('description')
        if description:
            configurations.append_line('no description')
    else:
        description = attributes.value('description')
        if description:
            configurations.append_line(f'description "{description}"')
```

NOTE: This is the exception, not the default. Most conf objects should use the standard `CliConfigBuilder(unconfig=unconfig)` pattern. Only use this when you need fine-grained per-attribute unconfiguration.

### Edge Case 2: Subinterface IP Hierarchy

For IP address configuration with prefix-length nesting:

```python
if ipv6_addr:
    with configurations.submode_context('subinterface 0'):
        with configurations.submode_context(f'ipv6 address {ipv6_ip}'):
            configurations.append_line(f'prefix-length {prefix_len}')
        configurations.append_line('!')
```

### Edge Case 3: Nested Dict Access (SegmentRouting Pattern)

When attributes can be dicts or objects, use the `_get()` helper:

```python
def _get(attr_name):
    if isinstance(locator_attrs, dict):
        return locator_attrs.get(attr_name)
    return getattr(locator_attrs, attr_name, None)

node_len = _get('locator_node_length')
```

### Edge Case 4: Helper Functions (RoutePolicy Pattern)

When build_config() logic is complex, extract to standalone helpers:

```python
def _build_defined_sets(cfg: CliConfigBuilder, defined_sets: Dict[str, Any]) -> None:
    """Render defined-sets configuration."""
    prefix_sets = defined_sets.get("prefix_sets") or {}
    for name in sorted(prefix_sets):
        entry = prefix_sets.get(name) or {}
        # ... build config lines
```

Rules for helpers:
- Take `cfg: CliConfigBuilder` as first parameter
- Operate on dicts, not genie attributes
- No return value — mutate cfg in place
- Called from build_config()

### Edge Case 5: Deep Nesting (StaticRouting Pattern)

For 4+ levels, each level delegates to the next:

```python
# Level 1 (Device) → Level 2 (VRF)
for sub, vrf_attrs in attributes.mapping_values('vrf_attr', sort=True):
    configurations.append_block(sub.build_config(apply=False, ...))

# Level 2 (VRF) → Level 3 (AF) → Level 4 (Route)
with configurations.submode_context(f'network-instance {vrf_name}'):
    for af_sub, af_attrs in attributes.mapping_values('address_family_attr', sort=True):
        for route_sub, route_attrs in af_attrs.mapping_values('route_attr', sort=True):
            configurations.append_block(route_sub.build_config(apply=False, ...))
```

---

## COMMON MISTAKES TO AVOID

```
❌ DON'T: Use managedattribute.test_istype((str,))  ← trailing comma creates tuple
✓ DO:     Use managedattribute.test_istype(str)

❌ DON'T: Write default=[] or default={}
✓ DO:     Always use default=None

❌ DON'T: Skip sort=True in mapping_values()
✓ DO:     Always use sort=True for deterministic output

❌ DON'T: Forget CliConfig wrapping on return
✓ DO:     Always return CliConfig(device=..., unconfig=..., cli_config=...)

❌ DON'T: Use string concatenation for CLI commands
✓ DO:     Use CliConfigBuilder.append_line() exclusively

❌ DON'T: Forget to extract instance_name from device.custom
✓ DO:     getattr(self.device, 'custom', {}).get('instance_name', 'default')

❌ DON'T: Use unconfig=False by default at child levels
✓ DO:     Use CliConfigBuilder(unconfig=unconfig) — pass through (standard)
           Only use unconfig=False for Interface-like manual 'no' edge cases

❌ DON'T: Omit doc= parameter on managedattribute
✓ DO:     Always include doc='Human readable description'

❌ DON'T: Forget assert not kwargs at start of build_config
✓ DO:     Include assert not kwargs (recommended; ISIS uses it)

❌ DON'T: Call device.configure() at child levels
✓ DO:     Only DeviceAttributes calls device.configure(); children return CliConfig

❌ DON'T: Use type-annotated signatures inconsistently
✓ DO:     Either use type hints throughout (RoutePolicy style) or plain signatures
           (ISIS style) — both are acceptable, just be consistent within a file
```

---

## REFERENCE OBJECTS (Compare Against These)

When generating a new conf object, compare against the most similar existing one:

| Feature | File | Hierarchy | Lines | Use As Reference For |
|---------|------|-----------|-------|---------------------|
| **ISIS** | `isis/arcos/isis.py` | 3-level (Device→AF→Interface) | 1417 | Complex multi-level with many attributes |
| **Interface** | `interface/arcos/interface.py` | 2-level (Device→Interface) | 259 | Manual unconfig, subinterface IPs |
| **RoutePolicy** | `route_policy/arcos/route_policy.py` | Flat + helpers | 308 | Helper functions, dict-based config |
| **SegmentRouting** | `segment_routing/arcos/segment_routing.py` | Flat + nested dicts | 282 | Mixed dict/object attributes |
| **StaticRouting** | `static_routing/arcos/static_routing.py` | 5-level deep | 287 | Cascading delegation, device.configure at all levels (exception — don't follow) |

Full paths:
```
genielibs/pkgs/conf-pkg/src/genie/libs/conf/isis/arcos/isis.py
genielibs/pkgs/conf-pkg/src/genie/libs/conf/interface/arcos/interface.py
genielibs/pkgs/conf-pkg/src/genie/libs/conf/route_policy/arcos/route_policy.py
genielibs/pkgs/conf-pkg/src/genie/libs/conf/segment_routing/arcos/segment_routing.py
genielibs/pkgs/conf-pkg/src/genie/libs/conf/static_routing/arcos/static_routing.py
```

---

## REFERENCE FILES

Templates and references bundled with this skill:

```
references/
├── feature-spec-template.md    ← Input format for users
├── flat-template.py            ← Template: flat conf object (1 level)
├── hierarchical-template.py    ← Template: 2+ level conf object
├── test-template.py            ← Unit test skeleton
├── init-template.py            ← __init__.py template
└── patterns-reference.md       ← Quick reference for all patterns
```

Additional analysis documents (in .claude/plans/):
```
conf-object-pattern-analysis.md   ← Full pattern extraction (~1000 lines)
conf-object-code-templates.md     ← 9 ready-to-use templates
conf-gen-skill-specification.md   ← Complete skill specification
conf-gen-quick-reference.md       ← One-page reference card
```

---

## OUTPUT FILE LOCATIONS

Generated files go to:

```
1. Conf object:
   genielibs/pkgs/conf-pkg/src/genie/libs/conf/{feature}/arcos/{feature}.py

2. Registration:
   genielibs/pkgs/conf-pkg/src/genie/libs/conf/{feature}/arcos/__init__.py

3. Test skeleton:
   genielibs/pkgs/conf-pkg/tests/arcos/test_{feature}.py
```

---

**End of Skill Instructions**
