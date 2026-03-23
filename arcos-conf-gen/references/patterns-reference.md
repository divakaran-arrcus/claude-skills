# arcos-conf-gen Patterns Quick Reference

## Standard Imports

```python
from abc import ABC                                       # Always
import logging                                            # Always
from genie.decorator import managedattribute              # Only when using managedattribute
from genie.conf.base.attributes import AttributesHelper   # Always
from genie.conf.base.cli import CliConfigBuilder          # Always
from genie.conf.base.config import CliConfig              # Always
logger = logging.getLogger(__name__)
```

## Managed Attribute Declaration

```python
attr_name = managedattribute(
    name='attr_name',                                    # Must match variable name
    default=None,                                        # Always None
    type=(None, managedattribute.test_istype(str)),     # (None, type_check)
    doc='Human readable description'                     # Required
)
```

## Type Mapping

| Input | Type Spec |
|-------|-----------|
| str | `managedattribute.test_istype(str)` |
| int | `managedattribute.test_istype(int)` |
| bool | `managedattribute.test_istype(bool)` |
| list | `managedattribute.test_istype(list)` |
| str or list | `managedattribute.test_istype((str, list))` |
| dict | `managedattribute.test_istype(dict)` |

## build_config() Standard Flow

```python
def build_config(self, apply=True, attributes=None, unconfig=False, **kwargs):
    assert not kwargs, f"Unexpected kwargs: {kwargs}"
    attributes = AttributesHelper(self, attributes)
    configurations = CliConfigBuilder(unconfig=unconfig)
    instance_name = getattr(self.device, 'custom', {}).get('instance_name', 'default')

    if unconfig:
        ...  # unconfig branch
    else:
        ...  # config branch

    if apply:
        if configurations:
            self.device.configure(str(configurations), fail_invalid=True)
    else:
        return CliConfig(device=self.device, unconfig=unconfig, cli_config=configurations)
```

## build_unconfig() Standard Delegation

```python
def build_unconfig(self, apply=True, attributes=None, **kwargs):
    return self.build_config(apply=apply, attributes=attributes, unconfig=True, **kwargs)
```

## CLI Line Patterns

```python
# Simple value
value = attributes.value('attr')
if value is not None:
    configurations.append_line(f'command {value}')

# Boolean
flag = attributes.value('enabled')
if flag is not None:
    configurations.append_line(f'enabled {"true" if flag else "false"}')

# Quoted string
desc = attributes.value('description')
if desc:
    configurations.append_line(f'description "{desc}"')

# List in brackets
items = attributes.value('items')
if items:
    if isinstance(items, (list, tuple)):
        configurations.append_line(f'cmd [ {" ".join(str(i) for i in items)} ]')
    else:
        configurations.append_line(f'cmd [ {items} ]')
```

## Child Delegation

```python
for sub, child_attrs in attributes.mapping_values('child_attr', sort=True):
    child_config = sub.build_config(apply=False, attributes=child_attrs, unconfig=unconfig)
    if child_config:
        configurations.append_block(child_config)
```

## Context Managers

```python
# Protocol context
with configurations.submode_context(f'network-instance {instance_name}'):
    with configurations.submode_context(f'protocol {PROTO} {pid}'):
        ...

# Child context (standard — no cancel_empty)
with configurations.submode_context(f'interface {name}'):
    ...

# Child context (optional — skip if empty, Interface-like pattern)
with configurations.submode_context(f'interface {name}', cancel_empty=True):
    ...

# Explicit close
configurations.append_line('!')
```

## Child Class Pattern (Standard)

```python
# Children use unconfig=unconfig (pass through the flag)
configurations = CliConfigBuilder(unconfig=unconfig)

# Children NEVER call device.configure() — only return CliConfig
return CliConfig(device=self.device, unconfig=unconfig, cli_config=configurations)
```

## Validation Checklist (14 Points)

1. Root class inherits ABC
2. DeviceAttributes inner class inherits ABC
3. All managedattributes have: name, default, type, doc
4. build_config() signature correct
5. build_unconfig() delegates properly
6. Both branches handle all attributes
7. Instance name from device.custom with fallback
8. append_line() uses f-strings
9. submode_context() for nesting
10. mapping_values(..., sort=True) for children; keys= optional
11. CliConfig return wrapping correct
12. No device.configure() at sub-levels (only DeviceAttributes)
13. Imports complete: ABC, AttributesHelper, CliConfigBuilder, CliConfig (always); managedattribute (if used)
14. No syntax errors

## File Locations

```
Conf object:  genielibs/pkgs/conf-pkg/src/genie/libs/conf/{feature}/arcos/{feature}.py
__init__.py:  genielibs/pkgs/conf-pkg/src/genie/libs/conf/{feature}/arcos/__init__.py
Test:         genielibs/pkgs/conf-pkg/tests/arcos/test_{feature}.py
```

## Existing Objects for Reference

| Feature | Hierarchy | Best For |
|---------|-----------|----------|
| ISIS | 3-level | Complex multi-level |
| Interface | 2-level | Manual unconfig, subinterface IPs |
| RoutePolicy | Flat + helpers | Helper functions, dict config |
| SegmentRouting | Flat + nested dicts | Mixed dict/object attrs |
| StaticRouting | 5-level | Deep cascading delegation |
