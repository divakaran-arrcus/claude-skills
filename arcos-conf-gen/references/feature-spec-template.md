# Feature Specification Template

Use this template to define a new ArcOS configuration object. Fill in all sections and provide to the arcos-conf-gen skill.

---

```yaml
# Feature Specification: {Feature Name}

## Metadata
- **Feature Name:** {snake_case}           # e.g., bfd, bgp, vrrp
- **Feature Display:** {Title Case}        # e.g., BFD, BGP, VRRP
- **Hierarchy Depth:** flat|2-level|3-level|n-level
- **Network-Instance Needed:** yes|no
- **Protocol Needed:** yes|no
- **Protocol Name:** {PROTO}|none          # e.g., ISIS, BGP, STATIC, BFD

## Device-Level Attributes

### {attribute_name}
- **Type:** str|int|bool|list|dict
- **Default:** None
- **Doc:** Plain English description of the attribute

### {another_attribute}
- **Type:** str|int|bool|list|dict
- **Default:** None
- **Doc:** Plain English description

[Repeat for each device-level attribute]

## Child Attributes (if hierarchical)

### Level 2: {ChildName}

**Collection Attribute:** {child}_attr     # e.g., interface_attr, vrf_attr
**Child Identifier:** self.{id_attr}       # e.g., self.interface.name, self.vrf
**Context Command:** {context_cmd}         # e.g., interface, address-family

#### {child_attribute_name}
- **Type:** str|int|bool|list
- **Default:** None
- **Doc:** Plain English description

[Repeat for each child attribute]

### Level 3: {GrandchildName} (if 3+ levels)

**Collection Attribute:** {grandchild}_attr
**Child Identifier:** self.{id_attr}
**Context Command:** {context_cmd}

#### {grandchild_attribute_name}
- **Type:** str|int|bool|list
- **Default:** None
- **Doc:** Plain English description

[Repeat for deeper levels as needed]

## Special Logic

[Describe any custom build_config() logic beyond standard patterns]
[e.g., "Need helper function for complex policy tree rendering"]
[e.g., "IPv6 addresses need prefix-length parsing from CIDR notation"]
[e.g., "Standard delegation pattern is sufficient" if no special logic]

## Example Configuration Output

```
[Example CLI commands this conf object should generate]
[e.g.:]
network-instance default
 protocol BFD default
  interface ethernet-1/1
   desired-minimum-tx-interval 300000
   required-minimum-receive 300000
   detection-multiplier 3
  !
 !
!
```

## Test Cases

[Any specific test scenarios to verify]
[e.g.:]
1. Basic config with all attributes set
2. Unconfiguration removes all attributes
3. Empty config (no attributes set) produces no output
4. Multiple children (e.g., multiple interfaces)
```

---

## Example: BFD Feature Specification

```yaml
# Feature Specification: BFD

## Metadata
- **Feature Name:** bfd
- **Feature Display:** BFD
- **Hierarchy Depth:** 2-level
- **Network-Instance Needed:** yes
- **Protocol Needed:** yes
- **Protocol Name:** BFD

## Device-Level Attributes

(none — all config is per-interface)

## Child Attributes

### Level 2: Interface

**Collection Attribute:** interface_attr
**Child Identifier:** self.interface.name
**Context Command:** interface

#### desired_minimum_tx_interval
- **Type:** int
- **Default:** None
- **Doc:** Desired minimum transmit interval in microseconds

#### required_minimum_receive
- **Type:** int
- **Default:** None
- **Doc:** Required minimum receive interval in microseconds

#### detection_multiplier
- **Type:** int
- **Default:** None
- **Doc:** Detection multiplier (number of missed packets before declaring down)

#### enabled
- **Type:** bool
- **Default:** None
- **Doc:** Enable or disable BFD on this interface

## Special Logic

Standard delegation pattern is sufficient.

## Example Configuration Output

```
network-instance default
 protocol BFD default
  interface ethernet-1/1
   desired-minimum-tx-interval 300000
   required-minimum-receive 300000
   detection-multiplier 3
  !
 !
!
```

## Test Cases

1. Single interface with all BFD attributes
2. Multiple interfaces with different settings
3. Unconfiguration of BFD interface
4. Empty config produces no output
```
