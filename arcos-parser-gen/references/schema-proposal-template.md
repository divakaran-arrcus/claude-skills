# Parser Schema Proposal: `show <COMMAND>`

**Proposal ID:** `parser-<command-slug>-schema`
**Date:** YYYY-MM-DD
**Command:** `show <COMMAND> | display json`
**Status:** PENDING → APPROVED

---

## Executive Summary

Brief description of what this parser does and which feature/protocol it covers.

Example: "This parser extracts ISIS neighbor adjacency information from the JSON output of `show isis neighbors | display json`, normalizing OpenConfig JSON structure into a flat, intuitive Python dictionary."

---

## JSON Structure Overview

Describe the structure of the input JSON:
- Top-level namespaces (e.g., `data["openconfig-network-instance:network-instances"]`)
- Key hierarchies (arrays vs. dicts)
- Example keys and nesting

Example:
```
{
  "data": {
    "openconfig-network-instance:network-instances": {
      "network-instance": [
        {
          "name": "default",
          "protocols": {
            "protocol": [
              {
                "name": "default",
                "isis": {
                  "interface": [
                    {
                      "interface-id": "swp1",
                      "level": [
                        {
                          "level-number": 1,
                          "adjacency": [...]
                        }
                      ]
                    }
                  ]
                }
              }
            ]
          }
        }
      ]
    }
  }
}
```

---

## Proposed Schema

The following is the proposed pyATS MetaParser schema dict. This describes the structure of the parser's output (not the input JSON).

**Mandatory conventions applied:**
- ALL fields are `Optional()` (handles missing data gracefully)
- ALL field names KEEP hyphens from JSON (Convention 1 — `hold-time` stays `hold-time`)
- `state`/`config` wrappers are flattened (inner fields promoted up)
- ALL namespace prefixes stripped from keys and values
- `Or(str, int)` for fields that could be either type on live devices

```python
schema = {
    "network-instance": {
        Any(): {                              # network instance name
            "<protocol>": {
                Any(): {                      # protocol instance name
                    Optional("<container>"): {   # flattened — no "state" wrapper
                        Optional("field-one"): str,        # KEEPS hyphen from JSON
                        Optional("field-two"): int,        # KEEPS hyphen from JSON
                        Optional("nested-dict"): {
                            Optional("subfield"): str,
                            Optional("subfield-two"): Or(int, str),  # multi-type
                        },
                        Optional("array-field"): list,
                    }
                }
            }
        }
    }
}
```

## Value Cleaning Rules

Document which values need namespace prefixes stripped:

| JSON Value | Cleaned Value | Prefix Stripped |
|---|---|---|
| `openconfig-isis-types:LEVEL_1_2` | `LEVEL_1_2` | `openconfig-isis-types:` |
| `arcos-isis-types:LEVEL_1_2` | `LEVEL_1_2` | `arcos-isis-types:` |
| (add more as discovered) | | |

### Rationale for Key Decisions

1. **ALL fields are Optional()**
   - MANDATORY convention: Every single field must be Optional()
   - Reason: Devices may return incomplete data; features may not be configured; we handle missing data gracefully

2. **Use of `Any()`**
   - `Any()` is used for keys that vary based on the configuration or device state
   - Example: interface names, system IDs, protocol instance names
   - Reason: These keys are dynamic and can't be hardcoded in the schema

3. **Field Name Mapping (KEEP hyphens — Convention 1)**
   - MANDATORY convention: All JSON hyphenated names KEEP their hyphens
   - `level-capability` stays `level-capability`
   - `max-ecmp-paths` stays `max-ecmp-paths`
   - Reason: Matches existing arcOS parser conventions (show_isis.py, show_rib.py)

4. **Hierarchy Flattening (state/config removed)**
   - MANDATORY convention: `state` and `config` wrappers are removed
   - JSON: `global → state → level-capability` → Schema: `global → level_capability`
   - Reason: Matches existing arcOS parser conventions; simplifies script access

5. **Namespace Prefix Stripping**
   - MANDATORY convention: All prefixes stripped from both keys and values
   - Key: `arcos-openconfig-isis-augments:is-type` → `is-type` (keeps hyphen!)
   - Value: `arcos-isis-types:LEVEL_1_2` → `LEVEL_1_2`
   - Reason: Matches existing arcOS parser conventions

6. **Use of `Or()`** (if applicable)
   - Fields that can be multiple types use `Or()` — use sparingly
   - Reason: Some fields have inconsistent types across device variants

---

## Example Output

Here's an example of what the parser will produce, given sample JSON input:

```python
{
    "network-instance": {
        "default": {
            "isis": {
                "default": {
                    "interface": {
                        "swp1": {
                            "level": {
                                "1": {
                                    "adjacency": {
                                        "0000.0000.0001": {
                                            "state": "UP",
                                            "holdtime": 30,
                                            "adjacency-type": "L1_L2",
                                            "neighbor-ipv4-address": "10.0.0.1",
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

---

## Schema Validation (Convention Compliance)

- [ ] ALL fields are wrapped in `Optional()` (zero required fields)
- [ ] ALL field names KEEP hyphens from JSON (Convention 1 — zero underscores in structural keys)
- [ ] No `state` or `config` keys appear in the schema (flattened)
- [ ] All augment namespace prefixes stripped from field names
- [ ] Value cleaning rules documented for prefixed values
- [ ] Dynamic keys use `Any()` (instance names, interface names, system IDs)
- [ ] Field types match expected types from JSON (str, int, bool, list)
- [ ] `Or(str, int)` used for fields that could be either type (next-hop, pathid, nhid)
- [ ] Hierarchy is clear and navigable for end users (script writers)
- [ ] `cli_command` variables all match `cli()` parameter names
- [ ] Schema compared against existing parsers (show_isis.py, show_rib.py) for consistency

---

## Feedback Section (for review)

**Reviewer comments:**
(Empty until review)

**Proposed changes:**
(Reviewer suggests changes here)

**Accepted changes:**
(Claude confirms acceptance and updates schema)

---

## Approval

**Approved by:** (User name)
**Date approved:** YYYY-MM-DD
**Notes:** (Any final notes)

Once approved, this schema is frozen and code generation proceeds.

---

## Related Files

- **JSON sample:** `orchestrator/cli_outputs/<feature>/<command>.json`
- **Parser code location:** `genieparser/src/genie/libs/parser/arcos/show_<command>.py`
- **Test location:** `genieparser/src/genie/libs/parser/arcos/tests/test_arcos_<command>.py`
