---
name: arcos-api-gen
description: Generate pyATS Genie SDK API functions (configure, get, verify) for arcOS features using an approval-gated workflow. Use when you need to create API functions for a new arcOS feature. The skill enforces a two-stage process: Stage 1 proposes function signatures and structure for review. Only after explicit approval does Stage 2 generate the actual API code, __init__.py, and unit test skeleton. All APIs follow established patterns from 8 existing implementations (ISIS, Interface, StaticRouting, RoutePolicy, Version, RIB, FIB).
---

# ArcOS API Generator Skill

**Version:** 1.2
**Date:** 2026-03-10

This skill implements an approval-gated workflow for generating pyATS Genie SDK API functions for arcOS. These are Python functions organized into three categories: configure (with unconfigure), get (state retrieval), and verify (polling verification).

## Key Principles

- **Approval-gated workflow** — Function signatures must be proposed, reviewed, and approved before any code is written
- **Pattern-driven** — All APIs follow established patterns extracted from 8 existing feature implementations
- **No code without review** — Proposals presented in conversation; code generated only after explicit approval
- **Three file categories** — configure.py (configure + unconfigure), get.py, verify.py, plus __init__.py for exports

## Scope Boundaries

### What This Skill DOES

- Generate configure.py with configure_ and unconfigure_ functions
- Generate get.py with get_ functions wrapping parsers
- Generate verify.py with verify_ functions using Timeout polling
- Generate __init__.py with proper exports and __all__ list
- Generate unit test skeletons
- Validate function signatures against established patterns
- Present code for human review before writing files
- Write approved files to correct repo locations

### What This Skill DOES NOT

- Write parser code (use arcos-parser-gen instead)
- Write conf object code (use arcos-conf-gen instead)
- Write test script implementations (user writes AEtest scripts)
- Push to git or create commits (user does this)
- Create feature specifications from scratch (user provides spec or CLI docs)
- Validate against live devices (unit tests only)

---

## Feature Complexity Tiers

Before starting, classify the feature:

| Tier | Example Features | Configure Funcs | Get Funcs | Verify Funcs | Est. Total Lines |
|------|-----------------|----------------|-----------|-------------|-----------------|
| **Simple** | version, static-route | 2–4 | 2–3 | 1 | 100–250 |
| **Moderate** | interface, route-policy | 4–8 | 6–10 | 3–5 | 300–600 |
| **Complex** | isis, bgp | 30–74+ | 10–15 | 5+ | 2000–4000+ |
| **Read-Only** | rib, fib | 0 | 8–10 | 4 | 400–700 |

**Decision guide:**
- Simple → Features with few config knobs and minimal hierarchy
- Moderate → Features with multiple config knobs and some filtering in get
- Complex → Features with many config knobs, deep hierarchies, multiple helpers
- Read-Only → Operational state only (no configure/unconfigure). Skip configure.py entirely. Uses `af`/`ni` short params instead of `network_instance`/`protocol_instance`

---

## STAGE 1: PROPOSAL (Function Signature Review)

**Nothing is generated until you approve.** The proposal can go through multiple review-revise cycles.

### Step 1: Parse Feature Specification

The user provides a feature specification. Extract:

1. **Feature Name** — snake_case (e.g., `bfd`, `bgp`, `vrrp`)
2. **Feature Display** — Human-readable (e.g., `BFD`, `BGP`, `VRRP`)
3. **Protocol Token** — CLI protocol name (e.g., `ISIS`, `BGP`, `BFD`)
4. **Complexity Tier** — simple / moderate / complex
5. **Primary Parser** — Which parser to wrap for get functions (e.g., `ShowBfdSession`)
6. **CLI Context** — Whether feature uses network-instance/protocol context
7. **Read-Only** — Whether the feature has no configure APIs (e.g., RIB, FIB). If yes, skip configure.py entirely
8. **Configure Operations** — List of configure_ and unconfigure_ pairs (skip if read-only)
9. **Get Operations** — List of get_ functions to retrieve state
10. **Verify Operations** — List of verify_ functions for polling
11. **Helper Functions** — Any private _ helper functions needed

If the user provides CLI docs (.adoc files), extract operations from them. If the user provides JSON output, use it to design get function return types.

### Step 2: Validate Input

Check ALL of the following:

```
□ Feature name is snake_case, 3–30 characters
□ Feature name matches parser naming convention
□ Every configure_ function has a matching unconfigure_ counterpart (skip for read-only features)
□ Parser exists (or will be created) for each get_ operation
□ All verify_ functions are polling-based (return bool)
□ All function names follow naming convention:
    configure_{feature}_{thing}
    unconfigure_{feature}_{thing}
    get_{feature}_{thing}
    verify_{feature}_{thing}
□ All helper functions are prefixed with _ (private)
□ Default parameters are consistent:
    network_instance='default'
    protocol_instance='default'
    max_time=60
    check_interval=10
```

### Step 3: Decide Templates

Based on complexity tier and feature characteristics:

```
Does the feature use network-instance/protocol context?
├── YES → Use context-builder helper (_build_{feature}_context)
│   ├── Single context level → Simple context builder
│   └── Multiple context levels → Nested context builders (like ISIS interface)
│
└── NO → Direct interface/global commands (like Interface shut/unshut)

Does the get function need filtering?
├── YES → Use _safe_get_{feature} helper + filter logic in get function
└── NO → Direct device.parse() wrapper

Does verify need negation?
├── YES → Generate verify_{thing}_present AND verify_{thing}_not_present
└── NO → Single verify function
```

### Step 4: Generate Proposal

Present a markdown proposal to the user with this structure:

```markdown
## API Proposal: {FeatureDisplay}

### Feature Summary
- **Name**: {feature_name}
- **Display**: {FeatureDisplay}
- **Complexity**: {simple|moderate|complex}
- **CLI Context**: {yes/no} — {context pattern if yes}
- **Primary Parser**: {parser_class}
- **Total Functions**: {count} ({N} configure, {N} unconfigure, {N} get, {N} verify)

### configure.py ({N} functions, est. {X} lines)

**Helpers:**
- _build_{feature}_context() — {description}

**Public Functions:**
| Function | Parameters | Description |
|----------|-----------|-------------|
| configure_{feature}_{thing} | device, param, ni='default', pi='default' | {desc} |
| unconfigure_{feature}_{thing} | device, ni='default', pi='default' | {desc} |

### get.py ({N} functions, est. {Y} lines)

**Helpers:**
- _safe_get_{feature}() — {description}

**Public Functions:**
| Function | Returns | Description |
|----------|---------|-------------|
| get_{feature}_{thing} | Dict[str, Any] | {desc} |
| is_{feature}_{thing} | bool | {desc} |

### verify.py ({N} functions, est. {Z} lines)

**Public Functions:**
| Function | Parameters | Description |
|----------|-----------|-------------|
| verify_{feature}_{thing} | device, expected, max_time=60, check_interval=10 | {desc} |

### __init__.py ({N} exports)
- All public functions exported
- Organized by category: get, verify, configure

### Most Similar Existing Implementation
- **{feature_name}** — {why similar, what to reference}

### Next Steps
A) **Approve** — Proceed to Stage 2 (code generation)
B) **Request Changes** — Provide feedback, we iterate
```

### Step 5: Wait for Explicit Approval

Ask the user: "Does this proposal look correct? Should I proceed to code generation?"

**DO NOT** proceed to Stage 2 until the user explicitly approves.

---

## PATTERN LIBRARY

This section documents every pattern found in the existing API code. Follow these patterns exactly when generating new APIs.

### Standard Imports

#### configure.py imports
```python
"""Common configure functions for {FeatureDisplay} on ArcOS"""

# Python
import logging

# Unicon
from unicon.core.errors import SubCommandFailure

log = logging.getLogger(__name__)
```

#### get.py imports
```python
"""ArcOS {FeatureDisplay} get APIs.

High-level helpers built on top of the upstream ArcOS {FeatureDisplay} parser
``genie.libs.parser.arcos.show_{feature}.Show{Feature}``.

These functions wrap ``device.parse("show {feature} ...")`` and return
simplified dictionaries for common use cases.
"""

from __future__ import annotations

from typing import Dict, Any, Optional, List
import logging
from genie.metaparser.util.exceptions import SchemaEmptyParserError
from unicon.core.errors import SubCommandFailure

log = logging.getLogger(__name__)
```

#### verify.py imports
```python
"""ArcOS {FeatureDisplay} verify APIs.

Verification helpers built on top of the ArcOS {FeatureDisplay} get APIs in
``genie.libs.sdk.apis.arcos.{feature}.get``.

These functions typically poll the device for a bounded amount of time
and return a boolean result.
"""

from __future__ import annotations

import logging
from typing import Optional

from genie.utils.timeout import Timeout

from genie.libs.sdk.apis.arcos.{feature}.get import (
    get_{feature}_{thing},
    # ... other get functions used by verify
)

log = logging.getLogger(__name__)
```

### Helper Function Patterns

#### Context Builder (for features using network-instance/protocol)

```python
def _build_{feature}_context(network_instance='default', protocol_instance='default'):
    """Helper to build {feature} configuration context path.

    Args:
        network_instance (str, optional): Network instance name. Defaults to 'default'.
        protocol_instance (str, optional): Protocol instance name. Defaults to 'default'.

    Returns:
        str: Configuration context path

    Example:
        >>> _build_{feature}_context('default', '{feature}1')
        'network-instance default protocol {PROTO} {feature}1'
    """
    return f'network-instance {network_instance} protocol {PROTO} {protocol_instance}'
```

If the feature has interface-level context too:

```python
def _build_{feature}_interface_context(interface, network_instance='default', protocol_instance='default'):
    """Helper to build {feature} interface configuration context path."""
    return f'{_build_{feature}_context(network_instance, protocol_instance)} interface {interface}'
```

#### Safe Navigation Helper (for get functions)

```python
def _safe_get_{feature}(
    data: Dict[str, Any], ni: str = "default", instance: str = "default"
) -> Dict[str, Any]:
    """Helper to navigate to {feature} instance data."""

    ni_root = data.get("network-instance", {}).get(ni, {})
    feature_root = ni_root.get("{feature}", {})
    return feature_root.get(instance, {}) or {}
```

#### Parse Helper (for get functions wrapping device.parse)

```python
def _parse_{feature}(device, filter_param: Optional[str] = None) -> Dict[str, Any]:
    """Internal helper to run the ArcOS Show{Feature} parser via device.parse.

    Args:
        device: pyATS device object.
        filter_param: Optional filter parameter.

    Returns:
        Parsed dict, or empty dict on error.
    """

    try:
        if filter_param:
            parsed = device.parse(f"show {feature} {filter_param}")
        else:
            parsed = device.parse("show {feature}")
    except SchemaEmptyParserError:
        return {}
    except Exception as exc:  # pragma: no cover - defensive
        log.error("Failed to parse ArcOS show {feature}: %s", exc)
        return {}

    return parsed or {}
```

#### Non-Protocol Parse Helper (for features outside protocol hierarchy)

For read-only features like RIB and FIB that sit directly under `network-instance`
(not under `protocols → protocol`), use short parameter names and AF-dependent
command tokens. These features typically need **multiple parse helpers** — one per
command type (e.g., prefix entries, nexthop entries, label entries).

```python
def _parse_{feature}_{type}_entries(
    device,
    af: str = "IPV4",
    ni: str = "default",
    filter_value: Optional[str] = None,
) -> Dict[str, Any]:
    """Wrap ``device.parse`` for ``Show{Feature}{Type}Entries``.

    Args:
        device: pyATS device object.
        af: Address family — ``"IPV4"`` or ``"IPV6"`` (default ``"IPV4"``).
        ni: Network instance name (default ``"default"``).
        filter_value: Optional specific value to filter.

    Returns:
        Parsed dict matching ``Show{Feature}{Type}EntriesSchema``, or ``{}`` on error.
    """
    af_upper = af.upper()
    entry_type = "ipv4-{type}-entry" if af_upper == "IPV4" else "ipv6-{type}-entry"
    cmd = f"show network-instance {ni} {feature} {af_upper} {entry_type}"
    if filter_value:
        cmd += f" {filter_value}"

    try:
        parsed = device.parse(cmd)
        return parsed
    except SchemaEmptyParserError:
        log.debug("_parse_{feature}_{type}_entries: no data for NI=%s AF=%s", ni, af_upper)
        return {}
    except SubCommandFailure as exc:
        log.debug("_parse_{feature}_{type}_entries: SubCommandFailure — %s", exc)
        return {}
    except Exception as exc:  # pragma: no cover - defensive
        log.warning("_parse_{feature}_{type}_entries: unexpected error — %s", exc)
        return {}
```

**Key differences from protocol-based Parse Helper:**
- Uses short params: `af: str = "IPV4"` and `ni: str = "default"` (not `network_instance`/`protocol_instance`)
- Computes AF-dependent command tokens: `ipv4-prefix-entry` vs `ipv6-prefix-entry`
- Multiple helpers per feature: `_parse_{feature}_prefix_entries`, `_parse_{feature}_nexthop_entries`, `_parse_{feature}_label_entries`
- Navigation is flat: `parsed.get("network-instance", {}).get(ni, {}).get("{type}-entries", {})` — no protocol hierarchy
- Filter syntax varies by feature: FIB appends filter directly, RIB uses `entry` keyword before the filter value

### Configure Function Pattern

Every configure function follows this exact structure:

```python
def configure_{feature}_{thing}(device, param1, param2=None,
                                network_instance='default',
                                protocol_instance='default'):
    """Configure {feature} {description}.

    Args:
        device (obj): Device object
        param1 (str): {description}
        param2 (str, optional): {description}. Defaults to None.
        network_instance (str, optional): Network instance name. Defaults to 'default'.
        protocol_instance (str, optional): Protocol instance name. Defaults to 'default'.

    Returns:
        None

    Raises:
        SubCommandFailure: Failed to configure {feature} {thing}

    Example:
        >>> configure_{feature}_{thing}(device, 'value1')
    """

    log.info(
        f"Configuring {feature} {thing} {param1} on {device.name} "
        f"(network-instance: {network_instance})"
    )

    context = _build_{feature}_context(network_instance, protocol_instance)
    config = [
        context,
        f'{cli_command} {param1}',
        '!'
    ]

    try:
        device.configure(config)
    except SubCommandFailure as e:
        raise SubCommandFailure(
            f"Could not configure {feature} {thing} {param1} on {device.name}. "
            f"Error:\n{e}"
        )
```

**Critical rules for configure functions:**
- `device.configure()` receives a **list** of strings, not a single string
- Config list always ends with `'!'`
- Always wrap in `try/except SubCommandFailure`
- Always re-raise with a descriptive message including device.name and the parameter
- Always log.info at the start with what's being configured
- Docstring must have Args, Returns (None), Raises, Example sections
- network_instance and protocol_instance parameters only when feature uses them

### Unconfigure Function Pattern

Unconfigure functions mirror their configure counterpart:

```python
def unconfigure_{feature}_{thing}(device, param1=None,
                                  network_instance='default',
                                  protocol_instance='default'):
    """Remove {feature} {description}.

    Args:
        device (obj): Device object
        param1 (str, optional): {description}. If None, removes all.
        network_instance (str, optional): Network instance name. Defaults to 'default'.
        protocol_instance (str, optional): Protocol instance name. Defaults to 'default'.

    Returns:
        None

    Raises:
        SubCommandFailure: Failed to remove {feature} {thing}

    Example:
        >>> unconfigure_{feature}_{thing}(device)
    """

    log.info(
        f"Removing {feature} {thing} from {device.name} "
        f"(network-instance: {network_instance})"
    )

    context = _build_{feature}_context(network_instance, protocol_instance)
    config = [
        context,
        f'no {cli_command}',
        '!'
    ]

    try:
        device.configure(config)
    except SubCommandFailure as e:
        raise SubCommandFailure(
            f"Could not remove {feature} {thing} from {device.name}. "
            f"Error:\n{e}"
        )
```

**Unconfigure variations:**
- Simple no-prefix: `f'no {cli_command}'`
- With parameter: `f'{cli_command} no {param}'`  (some arcOS commands use inline no)
- Check the feature's CLI docs for the correct unconfiguration syntax

### Configure without Protocol Context (Interface-style)

For features that don't use network-instance/protocol (like Interface shut/unshut):

```python
def configure_{feature}_{thing}(device, param1):
    """Configure {description}.

    Args:
        device (obj): Device object.
        param1 (str): {description}.

    Raises:
        SubCommandFailure: If the configuration fails.
    """

    if not device.is_connected():
        connect_device(device=device)

    log.info("Configuring %s %s on device %s", "{feature}", param1, device.name)

    try:
        device.configure([
            f'{context_command} {param1}',
            '{config_command}',
        ])
    except SubCommandFailure as e:
        msg = (
            "Could not configure {thing} {param} on device {dev}. Error:\n{error}".format(
                param=param1, dev=device.name, error=e,
            )
        )
        log.error(msg)
        raise SubCommandFailure(msg)
```

**Note:** This pattern uses `connect_device()` check and `.format()` instead of f-strings. Both styles exist in the codebase. For new code, prefer f-strings and context builders.

### Get Function Pattern

#### Simple Get (wrapping device.parse directly)

```python
def get_{feature}_{thing}(device, filter_param: Optional[str] = None) -> Dict[str, Any]:
    """Get {feature} {description} on ArcOS.

    Uses the upstream ArcOS {Feature} parser via
    ``device.parse("show {feature} ...")``.

    Args:
        device: pyATS device object.
        filter_param: Optional {description} filter.

    Returns:
        Dict with {description of structure}.
        Returns empty dict if no data found or on error.
    """

    try:
        cmd = f"show network-instance * protocol {PROTO} * {thing}"
        log.debug(f"get_{feature}_{thing}: executing command: {cmd}")
        parsed = device.parse(cmd)

        data = _safe_get_{feature}(parsed, ni="default")
        log.debug(f"get_{feature}_{thing}: found data")

    except SchemaEmptyParserError:
        log.debug("get_{feature}_{thing}: SchemaEmptyParserError - no data found")
        data = {}
    except SubCommandFailure as exc:
        log.debug(f"get_{feature}_{thing}: SubCommandFailure - {exc}")
        data = {}
    except Exception as exc:  # pragma: no cover - defensive
        log.warning(f"get_{feature}_{thing}: Unexpected exception - {exc}")
        import traceback
        log.warning(f"Traceback: {traceback.format_exc()}")
        data = {}

    return data
```

#### Scalar Get (returns single value)

```python
def get_{feature}_{scalar}(device, filter_param: str) -> Optional[str]:
    """Get {description} for a specific {item}.

    Returns ``None`` if the {item} is not found.
    """

    data = _parse_{feature}(device, filter_param=filter_param)
    item_data = data.get(filter_param)
    if not item_data:
        return None
    return item_data.get("{field_name}")
```

#### Boolean Get (checks presence)

```python
def is_{feature}_{thing}_present(
    device, target: str, instance: str = "default"
) -> bool:
    """Check if {feature} {thing} is present.

    Returns:
        True if present, False otherwise.
    """

    data = get_{feature}_{thing}(device, instance=instance)
    return target in data
```

**Critical rules for get functions:**
- Always return empty dict `{}` on error (never None for dict-returning functions)
- Always return `None` for scalar-returning functions on not-found
- Always handle `SchemaEmptyParserError` (empty parser output)
- Always handle `SubCommandFailure` (command execution failure)
- Always handle generic `Exception` for defensive coverage with `# pragma: no cover - defensive` comment
- Use `log.debug` for normal flow, `log.warning` for unexpected errors
- Return type hints are **required**: `Dict[str, Any]`, `Optional[str]`, `List[str]`, `bool`
- Import `from __future__ import annotations` at top of file

### Verify Function Pattern

Every verify function follows this exact structure:

```python
def verify_{feature}_{thing}(
    device,
    expected_value: str,
    instance: str = "default",
    max_time: int = 60,
    check_interval: int = 10,
) -> bool:
    """Verify {feature} {description} reaches expected state.

    This uses :func:`get_{feature}_{thing}` to poll the device.

    Args:
        device: pyATS device object.
        expected_value: Expected state value.
        instance: {Feature} instance name (default: "default").
        max_time: Maximum time to wait (seconds).
        check_interval: Poll interval (seconds).

    Returns:
        True if the {thing} reaches the expected state within the
        timeout, False otherwise.
    """

    timeout = Timeout(max_time, check_interval)
    expected_value = expected_value.upper()

    while timeout.iterate():
        try:
            value: Optional[str] = get_{feature}_{thing}(device, instance=instance)
        except Exception as exc:  # pragma: no cover - defensive
            log.error("get_{feature}_{thing} failed: %s", exc)
            value = None

        log.debug(
            "verify_{feature}_{thing}(): current=%s, expected=%s",
            value,
            expected_value,
        )

        if value is not None and str(value).upper() == expected_value:
            return True

        timeout.sleep()

    return False
```

#### Verify Presence (thing exists)

```python
def verify_{feature}_{thing}_present(
    device,
    target: str,
    instance: str = "default",
    max_time: int = 60,
    check_interval: int = 10,
) -> bool:
    """Verify that {feature} {thing} is present."""

    timeout = Timeout(max_time, check_interval)

    while timeout.iterate():
        try:
            present = is_{feature}_{thing}_present(
                device, target=target, instance=instance
            )
        except Exception as exc:  # pragma: no cover - defensive
            log.error("is_{feature}_{thing}_present failed for %s: %s", target, exc)
            present = False

        log.debug("verify_{feature}_{thing}_present(%s): present=%s", target, present)

        if present:
            return True

        timeout.sleep()

    return False
```

#### Verify Absence (thing does NOT exist)

```python
def verify_{feature}_{thing}_not_present(
    device,
    target: str,
    instance: str = "default",
    max_time: int = 60,
    check_interval: int = 10,
) -> bool:
    """Verify that {feature} {thing} is NOT present."""

    timeout = Timeout(max_time, check_interval)

    while timeout.iterate():
        try:
            present = is_{feature}_{thing}_present(
                device, target=target, instance=instance
            )
        except Exception as exc:  # pragma: no cover - defensive
            log.error("is_{feature}_{thing}_present failed for %s: %s", target, exc)
            present = True  # Assume present on error (safe default for not_present)

        log.debug("verify_{feature}_{thing}_not_present(%s): present=%s", target, present)

        if not present:
            return True

        timeout.sleep()

    return False
```

#### Verify with Convenience Wrappers

For common states, provide convenience wrappers:

```python
def verify_{feature}_state_up(device, target: str, max_time: int = 60, check_interval: int = 10) -> bool:
    """Verify {feature} is operationally up."""
    return verify_{feature}_state(
        device=device, target=target, expected_state="up",
        max_time=max_time, check_interval=check_interval,
    )

def verify_{feature}_state_down(device, target: str, max_time: int = 60, check_interval: int = 10) -> bool:
    """Verify {feature} is operationally down."""
    return verify_{feature}_state(
        device=device, target=target, expected_state="down",
        max_time=max_time, check_interval=check_interval,
    )
```

**Critical rules for verify functions:**
- Always return `bool` (True on success, False on timeout)
- Always use `Timeout` from `genie.utils.timeout`
- Always have `max_time=60` and `check_interval=10` as defaults
- Always call get_ or is_ functions (never device.parse directly)
- Always catch `Exception` in the polling loop with `# pragma: no cover - defensive` comment
- Always `log.error` on caught exception
- Always `log.debug` each iteration with current and expected values
- Always call `timeout.sleep()` at end of loop body
- For `not_present` verify: default to `True` (present) on error
- For `present` verify: default to `False` (not present) on error
- Import verify dependencies from same-feature get module

### __init__.py Pattern

```python
from .get import (
    get_{feature}_{thing},
    is_{feature}_{thing}_present,
    # ... all public get functions
)
from .verify import (
    verify_{feature}_{thing},
    verify_{feature}_{thing}_present,
    # ... all public verify functions
)
from .configure import (
    configure_{feature}_{thing},
    unconfigure_{feature}_{thing},
    # ... all public configure/unconfigure functions
)

__all__ = [
    # Get APIs
    "get_{feature}_{thing}",
    "is_{feature}_{thing}_present",
    # Verify APIs
    "verify_{feature}_{thing}",
    "verify_{feature}_{thing}_present",
    # Configure APIs
    "configure_{feature}_{thing}",
    "unconfigure_{feature}_{thing}",
]
```

**Rules:**
- Import order: get → verify → configure
- __all__ order: Get → Verify → Configure
- Section comments in __all__ list
- Every public function must appear in both imports and __all__
- Helper functions (prefixed with _) are NOT exported

### Docstring Rules

All functions use Google-style docstrings. The exact sections depend on API type:

**configure_ functions:** Args, Returns (None), Raises (SubCommandFailure), Example
**unconfigure_ functions:** Args, Returns (None), Raises (SubCommandFailure), Example
**get_ functions:** Args, Returns (with type and structure description)
**is_ functions:** Args, Returns (bool)
**verify_ functions:** Args, Returns (bool with timeout behavior description)
**helper _ functions:** Args, Returns, Example (shorter form)

Example of a complete configure docstring:

```python
def configure_isis_net_address(device, net_address, network_instance='default',
                                protocol_instance='default'):
    """Configure ISIS network address (NET).

    Args:
        device (obj): Device object
        net_address (str): NET address (e.g., '49.0001.1921.6800.1001.00')
        network_instance (str, optional): Network instance name. Defaults to 'default'.
        protocol_instance (str, optional): ISIS protocol instance name. Defaults to 'default'.

    Returns:
        None

    Raises:
        SubCommandFailure: Failed to configure ISIS NET address

    Example:
        >>> configure_isis_net_address(device, '49.0001.1921.6800.1001.00')
    """
```

---

## BATCH CONFIGURE SPECIFICATION

For complex features with many configure/unconfigure pairs (10+), use a YAML-based
batch specification instead of describing functions one at a time.

### Batch Spec Format

The user provides a YAML table where each entry defines one configure/unconfigure pair:

```yaml
batch_configure:
  feature: isis
  protocol_token: ISIS
  context_builder: _build_isis_context   # helper already exists or will be generated

  functions:
    # --- Simple: single-line command ---
    - name: net_address
      params:
        - { name: net_address, type: str, doc: "NET address (e.g., '49.0001.0001.0001.0001.00')" }
      command: "address family ipv4 unicast net {net_address}"
      unconfigure: "address family ipv4 unicast no net"

    # --- Parameterised unconfigure ---
    - name: interface_metric
      params:
        - { name: interface, type: str, doc: "Interface name (e.g., 'ethernet-1/1')" }
        - { name: level, type: int, doc: "ISIS level (1 or 2)" }
        - { name: metric, type: int, doc: "Metric value" }
      context_suffix: "interface {interface}"    # appended to context_builder output
      command: "level {level} metric {metric}"
      unconfigure: "level {level} no metric"

    # --- Boolean toggle ---
    - name: interface_enabled
      params:
        - { name: interface, type: str, doc: "Interface name" }
      context_suffix: "interface {interface}"
      command: "enabled true"
      unconfigure: "enabled false"

    # --- Multi-block (multiple config lines) ---
    - name: spf_intervals
      params:
        - { name: initial_delay, type: int, doc: "Initial delay (ms)" }
        - { name: max_delay, type: int, doc: "Maximum delay (ms)" }
        - { name: second_delay, type: int, doc: "Second delay (ms)" }
      command:
        - "timers spf initial-delay {initial_delay}"
        - "timers spf max-delay {max_delay}"
        - "timers spf second-delay {second_delay}"
      unconfigure:
        - "no timers spf initial-delay"
        - "no timers spf max-delay"
        - "no timers spf second-delay"
```

### Batch Generation Rules

1. For each entry, generate `configure_{feature}_{name}` and `unconfigure_{feature}_{name}`
2. All functions follow the standard configure pattern from the PATTERN LIBRARY section
3. If `context_suffix` is present, build context as `{context_builder}(...) + ' ' + context_suffix`
4. If `command` is a list, generate multiple lines in the config list (before the final `'!'`)
5. If `unconfigure` is a list, generate multiple `no` lines in the unconfig list
6. Docstring `Args` section is auto-generated from `params` + standard `network_instance`/`protocol_instance`
7. Docstring `Example` uses the first param's doc example value
8. Ordering: group related functions together, emit configure_ then unconfigure_ for each

### When to Use Batch vs Individual

| Scenario | Use |
|----------|-----|
| 1–5 configure functions | Describe individually in the proposal |
| 6–15 configure functions | Batch YAML preferred |
| 16+ configure functions | Batch YAML required |
| Functions with complex logic (conditionals, loops) | Describe individually — batch can't express logic |

---

## GET PATTERN LIBRARY (5 Patterns)

All get functions fall into one of five patterns. Classify each function before generating.

### Pattern 1: Simple Dict Get → `Dict[str, Any]`

Returns all data for a feature concept. Wraps `device.parse()` + safe navigation.

```python
def get_{feature}_{thing}(
    device, instance: str = "default",
) -> Dict[str, Any]:
    """Get {feature} {description} on ArcOS."""
    try:
        parsed = device.parse(f"show network-instance * protocol {PROTO} {instance} {thing}")
    except SchemaEmptyParserError:
        return {}
    except Exception as exc:  # pragma: no cover - defensive
        log.error("Failed to get {feature} {thing}: %s", exc)
        return {}
    return _safe_get_{feature}(parsed, ni="default", instance=instance)
```

**Use when:** Caller needs the full parsed dict for a feature concept.
**Real example:** `get_isis_adjacency()`, `get_isis_global()`

### Pattern 2: Scalar Get → `Optional[str]`

Returns a single value extracted from the parsed data. Builds on a Simple Dict Get.

```python
def get_{feature}_{scalar}(device, target: str, instance: str = "default") -> Optional[str]:
    """Get {scalar} for {target} in {feature}."""
    data = get_{feature}_{thing}(device, instance=instance)
    item = data.get(target)
    if not item:
        return None
    return item.get("{field_name}")
```

**Use when:** Caller needs one specific field from a nested structure.
**Real example:** `get_isis_adjacency_state()`, `get_isis_system_id()`

### Pattern 3: Boolean Check → `bool`

Checks if an item exists in the parsed data. Builds on a Simple Dict Get.

```python
def is_{feature}_{thing}_present(device, target: str, instance: str = "default") -> bool:
    """Check if {thing} is present in {feature}."""
    data = get_{feature}_{thing}(device, instance=instance)
    return target in data
```

**Use when:** Caller only needs to know if something exists, not its details.
**Real example:** `is_isis_adjacency_present()`

### Pattern 4: Filtered Dict Get → `Optional[Dict[str, Any]]`

Returns a single item from a collection, filtered by a required parameter. Calls
`device.parse()` directly (not through the Simple Dict Get) because it may use
a different parser command or needs to navigate differently.

```python
def get_{feature}_{item}(
    device,
    target: str,
    instance: str = "default",
) -> Optional[Dict[str, Any]]:
    """Get a specific {item} from {feature}.

    Args:
        device: pyATS device object.
        target: {Item} identifier to look up.
        instance: {Feature} instance name (default: "default").

    Returns:
        Dict with {item} info, or None if not found.
    """

    try:
        parsed = device.parse(
            f"show network-instance default protocol {PROTO} {instance} {thing}"
        )
    except SchemaEmptyParserError:
        log.debug("No {thing} found for %s", target)
        return None
    except Exception as exc:  # pragma: no cover - defensive
        log.error("Failed to get {feature} {item} for %s: %s", target, exc)
        return None

    feature_data = _safe_get_{feature}(parsed, ni="default", instance=instance)
    items = feature_data.get("{collection_key}", {})
    return items.get(target)
```

**Use when:** Caller wants one specific item out of a parsed collection keyed by name/ID.
**Real examples:** `get_isis_interface()`, `get_isis_redis_route()`, `get_isis_route()`

### Pattern 5: Count Get → `int`

Returns a count of items. May call another get function or parse directly.

Two sub-variants:

**5a: Simple count (flat collection):**
```python
def get_{feature}_{thing}_count(device, instance: str = "default") -> int:
    """Get count of {thing} in {feature}."""
    try:
        parsed = device.parse(f"show ... {thing}")
    except SchemaEmptyParserError:
        return 0
    except Exception as exc:  # pragma: no cover - defensive
        log.error("Failed to get {feature} {thing} count: %s", exc)
        return 0
    feature_data = _safe_get_{feature}(parsed, ni="default", instance=instance)
    items = feature_data.get("{collection_key}", {})
    return len(items)
```

**5b: Nested count (requires traversal):**
```python
def get_{feature}_{thing}_count(
    device, instance: str = "default",
    filter_param: Optional[str] = None,
) -> int:
    """Get count of {thing} across nested levels in {feature}."""
    data = get_{feature}_{thing}(device, instance=instance)
    containers = data.get("{top_key}", {})
    count = 0
    for container_data in containers.values():
        for level_data in container_data.get("{nested_key}", {}).values():
            items = level_data.get("{items_key}", {})
            count += len(items)
    return count
```

**Use when:** Caller needs a count for assertions or thresholds.
**Real examples:** `get_isis_adjacency_count()` (nested), `get_isis_lsp_count()` (simple)

### Pattern 4b: Filtered Dict Get with Fallback → `Optional[Dict[str, Any]]`

For single-entry getters where the parser may normalize keys (e.g., prefix
format changes, int vs str), add fallback logic:

```python
def get_{feature}_{item}(
    device,
    target: str,
    af: str = "IPV4",
    ni: str = "default",
) -> Optional[Dict[str, Any]]:
    """Get a single {feature} {item} by key.

    Returns:
        Dict with the {item} data, or ``None`` if not found.
    """
    parsed = _parse_{feature}_{item}_entries(device, af=af, ni=ni, filter_value=target)
    ni_data = parsed.get("network-instance", {}).get(ni, {})
    entries = ni_data.get("{item}-entries", {})

    if target in entries:
        return entries[target]

    # Fallback: if parser returned a single entry (possibly normalized key)
    if len(entries) == 1:
        return next(iter(entries.values()))

    log.debug("get_{feature}_{item}: target %s not found", target)
    return None
```

**Fallback variations:**
- **String key only:** Direct `.get(target)` then single-entry fallback (used by RIB, FIB prefix/label)
- **Int/str key:** Try both `int` and `str` versions when parser may normalize differently (used by FIB nexthop):
  ```python
  for key in (index, str(index)):
      if key in entries:
          return entries[key]
  ```

**Use when:** The parser might normalize the lookup key differently from how the caller provides it.
**Real examples:** `get_fib_prefix_entry()`, `get_fib_nexthop_entry()`, `get_rib_entry()`

### Pattern Selection Guide

```
What does the caller need?
│
├── Full dict of a concept → Pattern 1: Simple Dict Get
├── One field from a concept → Pattern 2: Scalar Get
├── Yes/No existence check → Pattern 3: Boolean Check
├── One item from collection → Pattern 4: Filtered Dict Get
└── How many items → Pattern 5: Count Get
```

---

## AUTO-GENERATE `__init__.py`

After generating API files, automatically produce `__init__.py`.

### Algorithm

```
1. For each generated file (get.py, verify.py, configure.py):
   a. Scan for lines matching: def {name}(
   b. Skip private functions (name starts with _)
   c. Collect public function names

2. Group imports by module (order: get → verify → configure):
   from .get import (
       {sorted get functions}
   )
   from .verify import (
       {sorted verify functions}
   )
   from .configure import (
       {grouped configure/unconfigure pairs with section comments}
   )

3. Generate __all__ with section comments:
   __all__ = [
       # Get APIs
       {get function names as strings}
       # Verify APIs
       {verify function names as strings}
       # Configure APIs
       {configure function names as strings}
   ]

4. Validate: every name in __all__ must appear in an import statement.
```

### Configure Import Grouping

For features with many configure functions, group by sub-feature with section comments:

```python
from .configure import (
    # Core
    configure_{feature}_instance,
    unconfigure_{feature}_instance,
    # Interface
    configure_{feature}_interface,
    unconfigure_{feature}_interface,
    configure_{feature}_interface_metric,
    unconfigure_{feature}_interface_metric,
    # Timers
    configure_{feature}_spf_intervals,
    unconfigure_{feature}_spf_intervals,
)
```

Group boundaries come from:
- The batch YAML spec (if used) — each group in the spec becomes a section
- Logical sub-feature boundaries for individually-specified functions
- Always keep configure/unconfigure pairs adjacent

### Example Output (moderate feature, 12 functions)

```python
from .get import (
    get_rib_entries,
    get_rib_entry,
    get_rib_entry_count,
    get_route_best_protocol,
    is_route_in_rib,
)
from .verify import (
    verify_route_in_rib,
    verify_route_not_in_rib,
    verify_route_protocol,
)

__all__ = [
    # Get APIs
    "get_rib_entries",
    "get_rib_entry",
    "get_rib_entry_count",
    "get_route_best_protocol",
    "is_route_in_rib",
    # Verify APIs
    "verify_route_in_rib",
    "verify_route_not_in_rib",
    "verify_route_protocol",
]
```

Note: no configure section because RIB is read-only. Skip empty sections entirely.

---

## STAGE 2: GENERATION (After Approval)

Only proceed here after explicit user approval of the Stage 1 proposal.

### Step 1: Generate configure.py

1. Write module docstring listing all APIs
2. Write standard imports (logging, SubCommandFailure)
3. Write helper functions at top of file (if needed)
4. Write configure_ functions in logical grouping order
5. Write matching unconfigure_ functions after each configure_ function
6. Ensure all config lists end with `'!'`
7. Ensure all functions have complete Google-style docstrings

### Step 2: Generate get.py

1. Write module docstring describing the parser dependency
2. Write standard imports (typing, logging, SchemaEmptyParserError, SubCommandFailure)
3. Write `from __future__ import annotations`
4. Write helper functions (_safe_get, _parse helper)
5. Write get_ functions in order: helpers → complex getters → simple getters → boolean is_ functions
6. Ensure all dict-returning functions return `{}` on error
7. Ensure all scalar-returning functions return `None` on not-found
8. Ensure all functions have return type hints

### Step 3: Generate verify.py

1. Write module docstring referencing the get module
2. Write standard imports (logging, Timeout)
3. Write imports from the get module (same-feature get functions)
4. Write verify_ functions: state verifiers → presence verifiers → convenience wrappers
5. Ensure all functions return bool
6. Ensure all functions use Timeout polling
7. Ensure all functions call get_ or is_ functions (never device.parse)

### Step 4: Generate __init__.py

1. Import all public functions from get, verify, configure
2. Write __all__ list with section comments
3. Verify no circular imports
4. Verify every public function is exported

### Step 5: Generate Unit Test Skeleton

Write to `genielibs/pkgs/sdk-pkg/tests/arcos/{feature}/test_{feature}_apis.py`:

```python
"""Unit tests for ArcOS {FeatureDisplay} APIs."""

import unittest
from unittest.mock import Mock, patch, MagicMock

from genie.libs.sdk.apis.arcos.{feature}.configure import (
    configure_{feature}_{thing},
    unconfigure_{feature}_{thing},
)
from genie.libs.sdk.apis.arcos.{feature}.get import (
    get_{feature}_{thing},
)
from genie.libs.sdk.apis.arcos.{feature}.verify import (
    verify_{feature}_{thing},
)


class TestConfigure{Feature}(unittest.TestCase):
    """Test configure_{feature} functions."""

    def setUp(self):
        self.device = Mock()
        self.device.name = "test_device"

    def test_configure_{feature}_{thing}_basic(self):
        """Test basic configuration."""
        configure_{feature}_{thing}(self.device, param1="value")
        self.device.configure.assert_called_once()

    def test_unconfigure_{feature}_{thing}_basic(self):
        """Test basic unconfiguration."""
        unconfigure_{feature}_{thing}(self.device)
        self.device.configure.assert_called_once()


class TestGet{Feature}(unittest.TestCase):
    """Test get_{feature} functions."""

    def setUp(self):
        self.device = Mock()

    def test_get_{feature}_{thing}_basic(self):
        """Test basic get operation."""
        self.device.parse.return_value = {
            # TODO: Add sample parser output
        }
        result = get_{feature}_{thing}(self.device)
        self.assertIsInstance(result, dict)

    def test_get_{feature}_{thing}_empty(self):
        """Test get with no data."""
        from genie.metaparser.util.exceptions import SchemaEmptyParserError
        self.device.parse.side_effect = SchemaEmptyParserError
        result = get_{feature}_{thing}(self.device)
        self.assertEqual(result, {})


class TestVerify{Feature}(unittest.TestCase):
    """Test verify_{feature} functions."""

    def setUp(self):
        self.device = Mock()

    @patch('genie.libs.sdk.apis.arcos.{feature}.verify.get_{feature}_{thing}')
    def test_verify_{feature}_{thing}_success(self, mock_get):
        """Test successful verification."""
        mock_get.return_value = "expected_value"
        result = verify_{feature}_{thing}(
            self.device, expected_value="expected_value", max_time=5, check_interval=1
        )
        self.assertTrue(result)

    @patch('genie.libs.sdk.apis.arcos.{feature}.verify.get_{feature}_{thing}')
    def test_verify_{feature}_{thing}_timeout(self, mock_get):
        """Test verification timeout."""
        mock_get.return_value = "wrong_value"
        result = verify_{feature}_{thing}(
            self.device, expected_value="expected_value", max_time=5, check_interval=1
        )
        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()
```

### Step 6: Run Validation Checklist

Before writing any files, validate ALL of the following:

```
CONFIGURE.PY VALIDATION:
 1. □ Every configure_ function has a matching unconfigure_ counterpart
 2. □ All functions wrap device.configure() in try/except SubCommandFailure
 3. □ All functions re-raise SubCommandFailure with descriptive message
 4. □ All functions log.info at start describing the operation
 5. □ All config lists end with '!'
 6. □ All docstrings have: Args, Returns (None), Raises, Example sections
 7. □ Helper functions start with _ and are not exported

GET.PY VALIDATION:
 8. □ All dict-returning functions return {} on error (never None)
 9. □ All scalar-returning functions return None on not-found
10. □ All functions have return type hints
11. □ SchemaEmptyParserError is handled (returns empty)
12. □ SubCommandFailure is handled (returns empty)
13. □ Generic Exception is handled with log.warning

VERIFY.PY VALIDATION:
14. □ All functions return bool
15. □ All functions use Timeout(max_time, check_interval)
16. □ All functions call get_/is_ functions (never device.parse)
17. □ All functions catch Exception in polling loop
18. □ All functions log.debug each iteration (current vs expected)
19. □ All functions call timeout.sleep() at end of loop

GENERAL VALIDATION:
20. □ __init__.py exports all public functions
21. □ __all__ list matches imports exactly
22. □ No circular imports
23. □ Logging uses log = logging.getLogger(__name__)
24. □ Default parameters consistent (network_instance='default', max_time=60, check_interval=10)
25. □ File locations correct: genielibs/pkgs/sdk-pkg/src/genie/libs/sdk/apis/arcos/{feature}/
26. □ No syntax errors (run python3 -c "compile(...)")
```

### Step 7: Write Files

Write generated files to correct locations:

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

## COMMON MISTAKES

### DO

- ✅ Use `device.configure([context, command, '!'])` — list of strings
- ✅ Return `{}` from get functions on error
- ✅ Return `bool` from verify functions
- ✅ Use `Timeout(max_time, check_interval)` for polling
- ✅ Call `get_` functions from `verify_` functions
- ✅ Handle `SchemaEmptyParserError` in get functions
- ✅ Log at start of every public function
- ✅ Include `'!'` at end of config lists
- ✅ Use `from __future__ import annotations` in get.py and verify.py
- ✅ Prefix helper functions with `_`
- ✅ Add `# pragma: no cover - defensive` to except clauses in verify and get functions
- ✅ Preserve trailing whitespace on blank lines within multi-line docstrings (match original style)
- ✅ Skip configure.py entirely for read-only features (RIB, FIB) — only generate get.py and verify.py
- ✅ Use short params (`af`, `ni`) for non-protocol features instead of `network_instance`/`protocol_instance`
- ✅ Add single-entry fallback logic in filtered getters when parser may normalize keys
- ✅ Try both int and str key lookups when the key type is ambiguous (e.g., nexthop index)

### DON'T

- ❌ Use `device.configure("single string")` — always use list
- ❌ Return `None` from dict-returning get functions — return `{}`
- ❌ Call `device.parse()` in verify functions — call get functions
- ❌ Use bare `except:` — always catch specific exceptions
- ❌ Forget `'!'` at end of config lists
- ❌ Put configure and get imports in verify.py — only import from get
- ❌ Export helper functions in `__init__.py`
- ❌ Skip docstrings on any public function
- ❌ Use inconsistent default parameter values
- ❌ Forget `timeout.sleep()` in verify polling loop
- ❌ Create configure.py for read-only features (RIB, FIB) — these have no configuration
- ❌ Use `network_instance`/`protocol_instance` params for non-protocol features — use `af`/`ni` instead
- ❌ Assume filter syntax is the same across features — check if feature uses `entry {prefix}` (RIB) vs direct append (FIB)

---

## REFERENCE TABLE: Existing API Implementations

| Feature | configure.py | get.py | verify.py | __init__.py | Best For |
|---------|-------------|--------|-----------|------------|----------|
| **ISIS** | 3,929 lines, 74 funcs | 739 lines, 15 funcs | 263 lines, 5 funcs | 217 lines, 52 exports | Complex: context builder, many pairs, filtering |
| **Interface** | 85 lines, 2 funcs | 114 lines, 6 funcs | 162 lines, 5 funcs | — | Moderate: no protocol context, parse helper |
| **StaticRouting** | 120 lines, 2 funcs | — | — | — | Simple: configure only, no get/verify |
| **RoutePolicy** | — | 238 lines, 13 funcs | — | — | Get-heavy: many extraction functions |
| **Version** | — | 71 lines, 2 funcs | 35 lines, 1 func | — | Simple: minimal get + verify |
| **RIB** | — (read-only) | ~350 lines, 8 funcs | ~150 lines, 4 funcs | 36 lines, 12 exports | Read-only: non-protocol hierarchy, short params, multiple parse helpers |
| **FIB** | — (read-only) | ~454 lines, 10 funcs | ~200 lines, 4 funcs | 38 lines, 14 exports | Read-only: 3 entry types (prefix/nexthop/label), AF-dependent tokens, fallback logic |

All files at: `genielibs/pkgs/sdk-pkg/src/genie/libs/sdk/apis/arcos/{feature}/`

**Best references by pattern:**
- **Protocol hierarchy (ISIS/BGP):** ISIS — context builder, many configure pairs, filtering
- **Non-protocol read-only (RIB/FIB):** RIB or FIB — short params, multiple parse helpers, no configure
- **Simple get + verify:** Version — minimal implementation
- **Get-heavy (many extractors):** RoutePolicy — many get functions, no verify/configure
- **Configure-only:** StaticRouting — no get/verify needed

---

## UNCONFIGURATION DECISION TREE

```
What does the arcOS CLI use for unconfiguration?
│
├── "no {command}" prefix
│   → Standard: f'no {cli_command}'
│   → Example: 'no net' removes NET address
│
├── "{command} no {subcommand}" inline
│   → Inline no: f'{cli_command} no {sub}'
│   → Example: 'address family ipv4 unicast no metric-style'
│
├── Delete the entire context
│   → Context delete: f'no {context}'
│   → Example: 'no interface ethernet-1/1' removes interface from feature
│
└── Set to default/disabled value
    → Value reset: f'{cli_command} false' or f'{cli_command} none'
    → Example: 'enabled false' for interface shut
```

Always check the feature's CLI documentation (.adoc) for the correct unconfiguration syntax. When in doubt, ask the user.

---

## FINAL CHECKLIST

Before delivering generated code:

1. ✅ All files pass syntax check: `python3 -c "compile(open(f).read(), f, 'exec')"`
2. ✅ All 26 validation checklist items pass
3. ✅ configure/unconfigure pairs match 1:1
4. ✅ verify calls get (never device.parse)
5. ✅ __init__.py exports everything, __all__ matches
6. ✅ Docstrings complete on all public functions
7. ✅ File paths correct for upstream contribution

---

*Part of the ArcOS pyATS Orchestrator System*
