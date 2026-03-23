# API Feature Specification Template

Fill out this template to define the APIs needed for a new arcOS feature. Leave sections blank if not applicable.

---

## Feature Metadata

```yaml
feature_name: ""          # snake_case (e.g., bfd, bgp, vrrp)
feature_display: ""       # Human-readable (e.g., BFD, BGP, VRRP)
protocol_token: ""        # CLI protocol name (e.g., ISIS, BGP, BFD)
complexity_tier: ""       # simple / moderate / complex
primary_parser: ""        # Parser class name (e.g., ShowBfdSession)
uses_network_instance: true  # Does feature use network-instance context?
uses_protocol_instance: true # Does feature use protocol instance?
```

---

## Configure Operations

List all configuration operations needed. Each configure_ should have a matching unconfigure_.

| Operation | Parameters | CLI Command | Description |
|-----------|-----------|-------------|-------------|
| configure_{feature}_{thing} | device, param1, ni, pi | `{context} {command} {param}` | {description} |
| unconfigure_{feature}_{thing} | device, ni, pi | `{context} no {command}` | {description} |

### Helper Functions (if needed)

| Helper | Parameters | Purpose |
|--------|-----------|---------|
| _build_{feature}_context | ni, pi | Build CLI context prefix |

---

## Get Operations

List all state retrieval operations.

| Operation | Returns | Parser Command | Description |
|-----------|---------|---------------|-------------|
| get_{feature}_{thing} | Dict[str, Any] | `show {feature} ...` | {description} |
| is_{feature}_{thing}_present | bool | (uses get function) | {description} |

### Helper Functions (if needed)

| Helper | Parameters | Purpose |
|--------|-----------|---------|
| _safe_get_{feature} | data, ni, instance | Navigate to feature data in parser output |
| _parse_{feature} | device, filter | Wrap device.parse with error handling |

---

## Verify Operations

List all verification operations. Each verify_ should call a get_/is_ function.

| Operation | Calls | Parameters | Description |
|-----------|-------|-----------|-------------|
| verify_{feature}_{thing} | get_{feature}_{thing} | device, expected, max_time, check_interval | {description} |

---

## Expected CLI Output Examples

### Configure command example:
```
network-instance default protocol {PROTO} default
  {cli command here}
!
```

### Show command JSON output (for get functions):
```json
{
  "data": {
    "network-instances": {
      "network-instance": [
        {
          "name": "default",
          "{feature}": {
          }
        }
      ]
    }
  }
}
```

---

## Test Cases

| Test | Type | Description |
|------|------|-------------|
| test_configure_{feature}_{thing}_basic | configure | Basic config applied successfully |
| test_unconfigure_{feature}_{thing}_basic | configure | Basic unconfig applied successfully |
| test_get_{feature}_{thing}_basic | get | Returns parsed data correctly |
| test_get_{feature}_{thing}_empty | get | Returns {} when no data |
| test_verify_{feature}_{thing}_success | verify | Returns True when state matches |
| test_verify_{feature}_{thing}_timeout | verify | Returns False on timeout |

---

## Example: BFD Feature Specification

```yaml
feature_name: "bfd"
feature_display: "BFD"
protocol_token: "BFD"
complexity_tier: "moderate"
primary_parser: "ShowBfdSession"
uses_network_instance: true
uses_protocol_instance: false
```

### Configure Operations

| Operation | Parameters | CLI Command |
|-----------|-----------|-------------|
| configure_bfd_interface | device, interface, ni | `interface {intf} bfd enabled true` |
| unconfigure_bfd_interface | device, interface, ni | `interface {intf} bfd enabled false` |
| configure_bfd_interval | device, interface, interval, ni | `interface {intf} bfd desired-minimum-tx-interval {interval}` |
| unconfigure_bfd_interval | device, interface, ni | `interface {intf} no bfd desired-minimum-tx-interval` |

### Get Operations

| Operation | Returns | Description |
|-----------|---------|-------------|
| get_bfd_sessions | Dict[str, Any] | All BFD sessions |
| get_bfd_session_state | Optional[str] | State of specific session |
| is_bfd_session_present | bool | Check if session exists |

### Verify Operations

| Operation | Calls | Description |
|-----------|-------|-------------|
| verify_bfd_session_present | is_bfd_session_present | Wait for session to appear |
| verify_bfd_session_state | get_bfd_session_state | Wait for session state |

---

*Part of the ArcOS pyATS Orchestrator System*
