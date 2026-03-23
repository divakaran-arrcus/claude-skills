# ArcOS Parser Schema Patterns

Quick reference for common schema patterns in arcOS parsers. Use these as starting points when proposing schemas.

## MANDATORY CONVENTIONS (apply to ALL patterns)

Before using any pattern below, remember these rules:

1. **ALL fields must be `Optional()`** — No exceptions. Every leaf, every nested dict.
2. **Keep hyphens in keys** — `level-capability` stays `level-capability`, NOT `level_capability`. Keys KEEP their original JSON hyphens.
3. **Flatten `state`/`config` wrappers** — Never include `state` or `config` as keys in the output schema. Promote inner fields up.
4. **Strip ALL namespace prefixes** — Remove `openconfig-*:`, `oc-*:`, `arcos-*:` from both keys and values.
5. **Use `Or(str, int)` for ambiguous types** — Fields like `next-hop`, `pathid`, `nhid` that could be string or integer on live devices must use `Or(str, int)`.

**Key vs Value rule:**
- **Keys** keep hyphens: `max-ecmp-paths`, `hold-time`, `next-hop` (structural field names)
- **Values** use underscores: `LEVEL_1_2`, `SIMPLE_KEY`, `POINT_TO_POINT` (enum-style constants)

---

## Pattern 1: Simple Flat Output

Used for commands that return a single-level structure with no repetition (e.g., `show version`).

**JSON Example:**
```json
{
  "data": {
    "openconfig-system:system": {
      "arcos-openconfig-system-augments:version": {
        "state": {
          "platform": "Virtual",
          "sw-version": "8.2.1A",
          "software": "Arrcus ArcOS"
        }
      }
    }
  }
}
```

**Schema (flattened — no `state` wrapper, all Optional, hyphens kept):**
```python
schema = {
    Optional("version"): {
        Optional("platform"): str,
        Optional("sw-version"): str,       # keeps hyphen from JSON
        Optional("software"): str,
        Optional("uptime"): str,
    }
}
```

**Key Points:**
- Top-level key is a condensed version of the command name
- `state` wrapper from JSON is flattened out
- ALL fields are `Optional()`
- Hyphens KEPT in keys (`sw-version` stays `sw-version`)

---

## Pattern 2: Network Instance + Protocol Hierarchy

Used for protocol commands that navigate the network-instance hierarchy (ISIS, BGP, etc.).

**JSON Structure:**
```
data["openconfig-network-instance:network-instances"]
  -> network-instance[name="default"]
    -> protocols.protocol[name="default"]
      -> <protocol> (e.g., "isis", "bgp")
        -> <container>
          -> state -> {actual fields}   ← FLATTEN THIS
```

**Schema (correct — flattened, hyphens kept, all Optional):**
```python
schema = {
    "network-instance": {
        Any(): {                              # network instance name
            "isis": {
                Any(): {                      # protocol instance name
                    Optional("global"): {     # flattened — no "state" wrapper
                        Optional("net"): list,
                        Optional("level-capability"): str,   # keeps hyphen
                        Optional("max-ecmp-paths"): int,     # keeps hyphen
                        Optional("is-type"): str,            # prefix stripped, keeps hyphen
                        Optional("table-id"): int,           # prefix stripped, keeps hyphen
                        Optional("area-address"): list,      # prefix stripped, keeps hyphen
                        Optional("system-id"): str,          # prefix stripped, keeps hyphen
                    }
                }
            }
        }
    }
}
```

**Key Points:**
- Use `Any()` for network instance names and protocol instance names
- The `"isis"` key (or `"bgp"`, etc.) appears directly under the protocol instance
- `state`/`config` wrappers are **removed** — fields promoted up
- ALL field names KEEP hyphens
- ALL leaf fields wrapped in `Optional()`
- Namespace prefixes stripped from augmented keys (`arcos-openconfig-isis-augments:is-type` → `is-type`)

---

## Pattern 3: Interface with Sub-Resources

Used for interface commands with nested levels, adjacencies, or statistics.

**JSON Structure:**
```
isis -> interfaces -> interface[interface-id="swp1"]
  -> levels -> level[level-number="1"]
    -> adjacencies -> adjacency[system-id="0000.0000.0001"]
      -> state -> {adjacency-state, hold-time, ...}   ← FLATTEN
```

**Schema:**
```python
schema = {
    "network-instance": {
        Any(): {
            "isis": {
                Any(): {
                    Optional("interface"): {
                        Any(): {                         # interface name
                            Optional("level"): {
                                Any(): {                 # level number as string
                                    Optional("adjacency"): {
                                        Any(): {         # system ID
                                            Optional("adjacency-state"): str,  # keeps hyphen
                                            Optional("hold-time"): int,        # keeps hyphen
                                            Optional("neighbor-ipv4-address"): str,
                                            Optional("usable"): bool,          # augment, prefix stripped
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
```

**Key Points:**
- `state` wrapper from JSON adjacency is flattened — fields promoted up
- All keys KEEP hyphens: `hold-time`, `adjacency-state`, `neighbor-ipv4-address`
- Augment fields have prefix stripped: `arcos-openconfig-isis-augments:usable` → `usable`
- Every single field is `Optional()`

---

## Pattern 4: Non-Protocol Hierarchy (RIB, FIB)

Used for features that have their own containers directly under network-instance, NOT under `protocols → protocol`. **This is a different navigation pattern from Protocol Hierarchy parsers.**

**JSON Structure (RIB):**
```
data["openconfig-network-instance:network-instances"]
  -> network-instance[name="default"]
    -> arcos-rib:rib[]
      -> address-family == "openconfig-types:IPV4"
      -> ipv4-entries -> entry[]
        -> prefix, best-protocol, origins -> origin[] -> next-hops -> next-hop[]
```

**Schema:**
```python
schema = {
    "network-instance": {
        Any(): {  # NI name ("default")
            Optional("address-family"): str,  # "IPV4" or "IPV6"
            Optional("entries"): {
                Any(): {  # prefix key ("5.5.5.5/32")
                    Optional("prefix"): str,
                    Optional("best-protocol"): str,  # namespace stripped
                    Optional("origins"): {
                        Any(): {  # origin index ("0", "1", ...)
                            Optional("origin-protocol"): str,
                            Optional("metric"): int,
                            Optional("pref"): int,
                            Optional("nhid"): Or(str, int),  # can be string or integer!
                            Optional("next-hops"): {
                                Any(): {  # next-hop index ("0", "1", ...)
                                    Optional("next-hop"): Or(str, int),  # IP or NH-ID
                                    Optional("pathid"): Or(str, int),
                                    Optional("interface"): str,
                                    Optional("weight"): int,
                                    Optional("pushed-mpls-label-stack"): list,
                                }
                            },
                        }
                    },
                }
            },
        }
    }
}
```

**Key Points:**
- NO `protocols → protocol` hierarchy — RIB is directly under network-instance
- Use `Or(str, int)` for `next-hop`, `pathid`, `nhid` — live devices return either type
- Arrays are indexed by stringified index ("0", "1", ...) using `Any()`
- `cli_command` must enumerate all AF variants explicitly (see Lesson 1 in SKILL.md)
- Need `_detect_af_from_json()` auto-detection helper (see Lesson 3 in SKILL.md)

---

## Pattern 5: Statistics and Counters

Used for commands that return numeric counters and statistics.

**JSON Example:**
```json
{
  "data": {
    "openconfig-interfaces:interfaces": {
      "interface": [
        {
          "name": "swp1",
          "state": {
            "oper-status": "UP"
          },
          "statistics": {
            "counters": {
              "in-octets": 12345,
              "in-pkts": 100,
              "out-octets": 54321
            }
          }
        }
      ]
    }
  }
}
```

**Schema (flattened state, all Optional, hyphens kept):**
```python
schema = {
    Optional("interface"): {
        Any(): {                         # interface name
            Optional("oper-status"): str,   # flattened from state, keeps hyphen
            Optional("admin-status"): str,  # flattened from state, keeps hyphen
            Optional("statistics"): {
                Optional("counters"): {
                    Optional("in-octets"): int,    # keeps hyphen
                    Optional("in-pkts"): int,      # keeps hyphen
                    Optional("out-octets"): int,   # keeps hyphen
                    Optional("out-pkts"): int,     # keeps hyphen
                }
            }
        }
    }
}
```

**Key Points:**
- `state` wrapper flattened — `oper-status` sits directly under the interface
- Counter fields ALL `Optional()` (may not be collected)
- All keys KEEP hyphens
- Use int type for numeric counters

---

## Pattern 6: Multi-Type Fields (Or)

Used when a field can legitimately be different types based on device state.

**Common cases requiring `Or(str, int)`:**
- `next-hop` — can be IP address string `"10.0.0.1"` or integer NH-ID `630`
- `pathid` — can be string `"0"` or integer `0`
- `nhid` — can be string or integer next-hop ID
- `uptime` — can be numeric timestamp (int) or human-readable string

**Schema:**
```python
schema = {
    Optional("entries"): {
        Any(): {
            Optional("next-hops"): {
                Any(): {
                    Optional("next-hop"): Or(str, int),  # IP or NH-ID
                    Optional("pathid"): Or(str, int),    # string or integer
                    Optional("nhid"): Or(str, int),      # flexible
                }
            },
            Optional("uptime"): Or(int, str),  # seconds (int) or "2d 3h 4m" (str)
        }
    }
}
```

**Key Points:**
- Use `Or()` for fields that live devices return as different types
- This is NOT theoretical — the RIB parser had live failures because `next-hop` returned `630` (int) instead of an IP string
- Document why a field has multiple types in the schema proposal rationale
- Fields with `Or()` are still `Optional()`

---

## Pattern 7: Sparse/Optional Arrays

Used for commands where some devices return arrays, others return empty/missing.

**Schema:**
```python
schema = {
    Optional("adjacency"): {
        Any(): {
            Optional("adjacency-state"): str,
            Optional("nlpid"): list,  # List of strings, may be empty or missing
        }
    }
}
```

**Key Points:**
- Mark array fields as `Optional()` if they may be absent
- In the parser code, normalize single values to a list for consistency
- Use `list` type (not `[str]`) for lists in the schema

---

## Pattern 8: ArcOS Augments

Used for fields that arcOS adds to OpenConfig via augmentations.

**JSON Keys (before stripping):**
```
"arcos-openconfig-isis-augments:usable"
"arcos-openconfig-isis-augments:last-state-change-timestamp"
"arcos-openconfig-segment-routing-augments:sid"
"arcos-openconfig-isis-augments:is-type"
```

**Schema (prefixes stripped, hyphens KEPT):**
```python
schema = {
    Optional("adjacency"): {
        Any(): {
            Optional("adjacency-state"): str,     # OpenConfig standard field
            Optional("usable"): bool,              # augment prefix stripped
            Optional("last-state-change-timestamp"): str,  # prefix stripped, keeps hyphen
            Optional("is-type"): str,              # prefix stripped, keeps hyphen
        }
    }
}
```

**Value cleaning (also strip prefixes from values):**
```python
# JSON: "arcos-isis-types:LEVEL_1_2"
# Parsed: "LEVEL_1_2"

# JSON: "openconfig-isis-types:LEVEL_1_2"
# Parsed: "LEVEL_1_2"

# JSON: "oc-pol-types:ISIS"
# Parsed: "ISIS"
```

**Key Points:**
- Strip namespace prefix from key: `arcos-openconfig-isis-augments:usable` → `usable`
- Strip namespace prefix from value: `arcos-isis-types:LEVEL_1_2` → `LEVEL_1_2`
- Keys KEEP hyphens: `last-state-change-timestamp` (NOT `last_state_change_timestamp`)
- The namespace prefix is handled via constants.py (e.g., `ARCOS_ISIS_AUGMENTS`)

---

## Pattern 9: Conditional Feature Blocks

Used for features that may or may not be configured (BFD, SR, etc.).

**Schema:**
```python
schema = {
    Optional("adjacency"): {
        Any(): {
            Optional("adjacency-state"): str,
            Optional("bfd"): {                  # entire block Optional
                Optional("required"): bool,
                Optional("up"): bool,
                Optional("diagnostic"): str,
            }
        }
    }
}
```

**Key Points:**
- Entire feature blocks are `Optional()`
- Sub-fields within feature blocks are also `Optional()`
- Document in the rationale which features are conditional

---

## Pattern 10: Multi-Command Variant Parser

Used when one parser class handles multiple command variations (e.g., IPv4/IPv6, with/without prefix filter).

**CRITICAL:** Every `{variable}` in `cli_command` MUST match a `cli()` parameter name.

```python
# CORRECT — enumerate all variants, only use cli() params as variables
cli_command = [
    "show network-instance {network_instance} rib IPV4 ipv4-entries",
    "show network-instance {network_instance} rib IPV4 ipv4-entries entry {prefix}",
    "show network-instance {network_instance} rib IPV6 ipv6-entries",
    "show network-instance {network_instance} rib IPV6 ipv6-entries entry {prefix}",
]

def cli(self, network_instance="default", af="ipv4", prefix=None, output=None):
    # Build actual command from params (af is used internally, not in cli_command)
    af_token = "IPV4" if af == "ipv4" else "IPV6"
    af_entries_key = "ipv4-entries" if af == "ipv4" else "ipv6-entries"
    exec_cmd = f"show network-instance {network_instance} rib {af_token} {af_entries_key}"
    if prefix:
        exec_cmd += f" entry {prefix}"
    ...
```

**Key Points:**
- `{af_token}` in `cli_command` would cause `TypeError: unexpected keyword argument`
- Enumerate all command variants explicitly instead
- Internal logic in `cli()` computes the actual command from parameters
- Add auto-detection helpers for parameters like AF (see Lesson 3)

---

## Common Field Name Handling

**RULE: Keys KEEP hyphens from JSON. Only values use underscores.**

| OpenConfig (JSON key) | Schema field name | Notes |
|---|---|---|
| `hold-time` | `hold-time` | Keeps hyphen |
| `neighbor-ipv4-address` | `neighbor-ipv4-address` | Keeps hyphen |
| `adjacency-state` | `adjacency-state` | Keeps hyphen |
| `oper-status` | `oper-status` | Keeps hyphen |
| `form-factor` | `form-factor` | Keeps hyphen |
| `max-ecmp-paths` | `max-ecmp-paths` | Keeps hyphen |
| `level-capability` | `level-capability` | Keeps hyphen |
| `arcos-openconfig-isis-augments:is-type` | `is-type` | Strip prefix, keep hyphen |
| `arcos-openconfig-isis-augments:table-id` | `table-id` | Strip prefix, keep hyphen |
| `arcos-openconfig-isis-augments:system-id` | `system-id` | Strip prefix, keep hyphen |

---

## Convention Validation Checklist

Before finalizing ANY schema, verify:

- [ ] Every leaf field is wrapped in `Optional()`
- [ ] Every nested dict key is wrapped in `Optional()` (except `Any()` keys)
- [ ] All field names KEEP hyphens (zero underscores in structural field names)
- [ ] No `state` or `config` keys appear in the schema (flattened)
- [ ] All `arcos-*:` prefixes are stripped from field names
- [ ] All `openconfig-*:`, `oc-*:` prefixes are stripped from values (documented in value cleaning rules)
- [ ] `Any()` is used for dynamic keys (instance names, interface names, system IDs)
- [ ] `Or(str, int)` used for fields that could be either type (next-hop, pathid, nhid)
- [ ] `cli_command` variables all match `cli()` parameter names
- [ ] Non-protocol features (RIB, FIB) use direct navigation, not protocol hierarchy

---

*Version 2.0 — 2026-03-09. Fixed Convention 1 compliance (hyphens not underscores). Added RIB pattern (Pattern 4), multi-command pattern (Pattern 10), Or(str,int) guidance, cli_command variable safety.*
