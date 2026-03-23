# arcos-api-gen — Patterns Quick Reference

Condensed reference card for all API generation patterns. For full details, see SKILL.md.

---

## Standard Imports

### configure.py
```python
import logging
from unicon.core.errors import SubCommandFailure
log = logging.getLogger(__name__)
```

### get.py
```python
from __future__ import annotations
from typing import Dict, Any, Optional, List
import logging
from genie.metaparser.util.exceptions import SchemaEmptyParserError
from unicon.core.errors import SubCommandFailure
log = logging.getLogger(__name__)
```

### verify.py
```python
from __future__ import annotations
import logging
from typing import Optional
from genie.utils.timeout import Timeout
from genie.libs.sdk.apis.arcos.{feature}.get import (
    get_{feature}_{thing},
    is_{feature}_{thing}_present,
)
log = logging.getLogger(__name__)
```

---

## Helper Patterns

### Context Builder (configure.py)
```python
def _build_{feature}_context(network_instance='default', protocol_instance='default'):
    return f'network-instance {network_instance} protocol {PROTO} {protocol_instance}'
```

### Safe Navigation (get.py)
```python
def _safe_get_{feature}(data, ni="default", instance="default"):
    ni_root = data.get("network-instance", {}).get(ni, {})
    feature_root = ni_root.get("{feature}", {})
    return feature_root.get(instance, {}) or {}
```

### Parse Helper (get.py)
```python
def _parse_{feature}(device, filter_param=None):
    try:
        parsed = device.parse(f"show {feature} {filter_param}" if filter_param else "show {feature}")
    except SchemaEmptyParserError:
        return {}
    except Exception as exc:
        log.error("Failed to parse: %s", exc)
        return {}
    return parsed or {}
```

---

## Function Pattern Summary

### configure_{feature}_{thing}
```
1. log.info(f"Configuring ...")
2. context = _build_{feature}_context(ni, pi)
3. config = [context, f'{command}', '!']
4. try: device.configure(config)
5. except SubCommandFailure as e: raise SubCommandFailure(f"Could not ... Error:\n{e}")
```

### unconfigure_{feature}_{thing}
```
Same as configure but:
- config = [context, f'no {command}', '!']
- Error msg: "Could not remove ..."
```

## Get Pattern Quick Reference (5 Patterns)

| # | Pattern | Signature | Returns | Use When |
|---|---------|-----------|---------|----------|
| 1 | Simple Dict Get | `get_{f}_{thing}(device, instance)` | `Dict[str, Any]` | Full dict for a concept |
| 2 | Scalar Get | `get_{f}_{scalar}(device, target, instance)` | `Optional[str]` | One field from nested data |
| 3 | Boolean Check | `is_{f}_{thing}_present(device, target, instance)` | `bool` | Existence check only |
| 4 | Filtered Dict Get | `get_{f}_{item}(device, target, instance)` | `Optional[Dict]` | One item from collection |
| 5 | Count Get | `get_{f}_{thing}_count(device, instance)` | `int` | Count for assertions |

### Pattern 1: get_{feature}_{thing} → Dict[str, Any]
```
1. try: parsed = device.parse(cmd)
2. data = _safe_get_{feature}(parsed, ...)
3. except SchemaEmptyParserError: data = {}
4. except SubCommandFailure: data = {}
5. except Exception: log.warning(...); data = {}
6. return data
```

### Pattern 2: get_{feature}_{scalar} → Optional[str]
```
1. data = get_{feature}_{thing}(device, ...)
2. item = data.get(target)
3. return item.get("{field}") if item else None
```

### Pattern 3: is_{feature}_{thing}_present → bool
```
1. data = get_{feature}_{thing}(device, ...)
2. return target in data
```

### Pattern 4: get_{feature}_{item} → Optional[Dict[str, Any]]
```
1. try: parsed = device.parse(cmd)
2. except SchemaEmptyParserError: return None
3. except Exception: log.error(...); return None
4. feature_data = _safe_get_{feature}(parsed, ...)
5. items = feature_data.get("{collection_key}", {})
6. return items.get(target)
```

### Pattern 5: get_{feature}_{thing}_count → int
```
5a (flat):
1. try: parsed = device.parse(cmd)
2. except SchemaEmptyParserError: return 0
3. except Exception: log.error(...); return 0
4. items = feature_data.get("{collection_key}", {})
5. return len(items)

5b (nested):
1. data = get_{feature}_{parent}(device, ...)
2. for container in containers.values():
3.   for level in container.get("{nested_key}", {}).values():
4.     count += len(level.get("{items_key}", {}))
5. return count
```

### verify_{feature}_{thing} → bool
```
1. timeout = Timeout(max_time, check_interval)
2. while timeout.iterate():
3.   try: value = get_{feature}_{thing}(device, ...)
4.   except Exception: log.error(...); value = None
5.   log.debug("current=%s, expected=%s", value, expected)
6.   if value matches expected: return True
7.   timeout.sleep()
8. return False
```

### verify_{feature}_{thing}_present → bool
```
Same polling loop but:
- Call is_{feature}_{thing}_present(device, target, ...)
- On exception: present = False (safe for presence check)
- if present: return True
```

### verify_{feature}_{thing}_not_present → bool
```
Same polling loop but:
- Call is_{feature}_{thing}_present(device, target, ...)
- On exception: present = True (safe for absence check)
- if not present: return True
```

---

## Default Parameters

| Parameter | Default | Used In |
|-----------|---------|---------|
| network_instance | 'default' | configure, get |
| protocol_instance | 'default' | configure, get |
| instance | 'default' | get, verify |
| max_time | 60 | verify |
| check_interval | 10 | verify |
| filter_param | None | get |

---

## Return Type Rules

| Function Type | Return Type | On Error | On Not Found |
|--------------|-------------|----------|--------------|
| configure_ | None | raise SubCommandFailure | N/A |
| unconfigure_ | None | raise SubCommandFailure | N/A |
| get_{dict} (P1) | Dict[str, Any] | {} | {} |
| get_{scalar} (P2) | Optional[str] | None | None |
| is_{present} (P3) | bool | False | False |
| get_{item} (P4) | Optional[Dict] | None | None |
| get_{count} (P5) | int | 0 | 0 |
| verify_ | bool | continue polling | return False (timeout) |

---

## Docstring Templates

### configure_ / unconfigure_
```python
"""Configure/Remove {feature} {description}.

Args:
    device (obj): Device object
    param (str): {description}
    network_instance (str, optional): Network instance name. Defaults to 'default'.
    protocol_instance (str, optional): Protocol instance name. Defaults to 'default'.

Returns:
    None

Raises:
    SubCommandFailure: Failed to configure/remove {feature} {thing}

Example:
    >>> configure_{feature}_{thing}(device, 'value')
"""
```

### get_
```python
"""Get {feature} {description} on ArcOS.

Args:
    device: pyATS device object.
    filter_param: Optional filter.
    instance: Instance name (default: "default").

Returns:
    Dict with {structure description}.
    Returns empty dict if no data found or on error.
"""
```

### verify_
```python
"""Verify {feature} {description} reaches expected state.

Args:
    device: pyATS device object.
    expected_value: Expected state value.
    max_time: Maximum time to wait (seconds).
    check_interval: Poll interval (seconds).

Returns:
    True if {condition} within the timeout, False otherwise.
"""
```

---

## __init__.py Pattern

```python
from .get import (get_{feature}_{thing}, is_{feature}_{thing}_present)
from .verify import (verify_{feature}_{thing}, verify_{feature}_{thing}_present, verify_{feature}_{thing}_not_present)
from .configure import (configure_{feature}_{thing}, unconfigure_{feature}_{thing})

__all__ = [
    # Get APIs
    "get_{feature}_{thing}", "is_{feature}_{thing}_present",
    # Verify APIs
    "verify_{feature}_{thing}", "verify_{feature}_{thing}_present", "verify_{feature}_{thing}_not_present",
    # Configure APIs
    "configure_{feature}_{thing}", "unconfigure_{feature}_{thing}",
]
```

**Import order:** get → verify → configure
**__all__ order:** Get → Verify → Configure
**Never export:** _ prefixed helper functions

---

## Validation Checklist (26 points)

### configure.py (7)
1. Every configure_ has matching unconfigure_
2. All functions wrap device.configure() in try/except SubCommandFailure
3. All functions re-raise SubCommandFailure with descriptive message
4. All functions log.info at start
5. All config lists end with '!'
6. All docstrings have: Args, Returns, Raises, Example
7. Helper functions start with _ and are not exported

### get.py (6)
8. Dict-returning functions return {} on error
9. Scalar-returning functions return None on not-found
10. All functions have return type hints
11. SchemaEmptyParserError handled
12. SubCommandFailure handled
13. Generic Exception handled with log.warning

### verify.py (6)
14. All functions return bool
15. All use Timeout(max_time, check_interval)
16. All call get_/is_ (never device.parse)
17. All catch Exception in polling loop
18. All log.debug each iteration
19. All call timeout.sleep() at end of loop

### General (7)
20. __init__.py exports all public functions
21. __all__ matches imports exactly
22. No circular imports
23. Logging uses log = logging.getLogger(__name__)
24. Default parameters consistent
25. File locations correct
26. No syntax errors

---

## File Locations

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

## Existing Implementations

| Feature | configure.py | get.py | verify.py | Best For |
|---------|-------------|--------|-----------|----------|
| ISIS | 3929 lines, 74 funcs | 739 lines, 15 funcs | 263 lines, 5 funcs | Complex |
| Interface | 85 lines, 2 funcs | 114 lines, 6 funcs | 162 lines, 5 funcs | Moderate |
| StaticRouting | 120 lines, 2 funcs | — | — | Simple configure |
| RoutePolicy | — | 238 lines, 13 funcs | — | Get-heavy |
| Version | — | 71 lines, 2 funcs | 35 lines, 1 func | Simple get+verify |

---

*Part of the ArcOS pyATS Orchestrator System*
