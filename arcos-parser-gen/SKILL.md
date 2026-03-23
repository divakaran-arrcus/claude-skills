---
name: arcos-parser-gen
description: Generate pyATS Genie parsers for arcOS using an approval-gated workflow. Use when you need to create or regenerate a parser for an arcOS show command that outputs JSON. The skill enforces a two-stage process: Stage 1 proposes and iterates on the parser schema (the expected output structure), which goes into orchestrator/proposals/pending/ for review. Only after explicit approval does Stage 2 generate the actual parser code and unit tests. All parsers parse JSON only—no regex, no CLI text. Reference the PLAN.md for full context on the arcOS pyATS orchestration system.
---

# ArcOS Parser Generator Skill

This skill implements an approval-gated workflow for generating pyATS Genie parsers for arcOS that parse `| display json` output. The process enforces human review at every stage to ensure quality and correctness.

## Key Principles

- **JSON-only parsing** — All arcOS parsers parse OpenConfig JSON, never regex or raw CLI text
- **Approval-gated workflow** — Schema must be proposed, reviewed, and approved before any code is written
- **No code without review** — Proposals are saved to disk; approval happens in conversation; code is only generated after explicit "approved"
- **Reusable patterns** — All parsers follow the same structure and imports from existing arcOS parsers

## CRITICAL: Lessons Learned (Mandatory Reading)

These lessons were learned the hard way from real parser builds and live device testing. **Read these before generating any parser.**

### Lesson 1: `cli_command` Variable Wildcards Cause Cross-Parser Ambiguity

MetaParser treats **every `{variable}`** in `cli_command` as a **wildcard** that matches ANY token during command resolution. This has three critical consequences:

**Rule 1: Every `{variable}` MUST match a `cli()` parameter name.**
If `cli_command` contains `{foo}` but `cli()` doesn't have a `foo` parameter, MetaParser will call `cli(foo=...)` and you get `TypeError: unexpected keyword argument`.

**Rule 2: Use LITERAL TEXT for tokens that distinguish parser classes.**
When multiple parser classes handle similar commands (e.g., `ShowFibPrefixEntries`, `ShowFibNexthopEntries`, `ShowFibLabelEntries`), the tokens that distinguish them (like `ipv4-prefix-entry` vs `ipv4-nexthop-entry` vs `ipv4-label-entry`) **MUST be literal text**, not `{variables}`. If they're variables, MetaParser's wildcard matching makes ALL classes match ALL commands — and the last registered class wins silently.

**Rule 3: Keep `{af}` as a variable (not literal).**
Address-family tokens like `IPV4`/`IPV6` must stay as `{af}` so MetaParser captures the value and passes it to `cli()`. If you hardcode `IPV4` as literal text, the parser always uses the default `af="IPV4"` — IPv6 commands silently return IPv4 data.

```python
# CORRECT — entry-type is LITERAL, {af} is a VARIABLE
# ShowFibPrefixEntries
cli_command = [
    "show network-instance {network_instance} fib {af} ipv4-prefix-entry",
    "show network-instance {network_instance} fib {af} ipv4-prefix-entry {prefix}",
    "show network-instance {network_instance} fib {af} ipv6-prefix-entry",
    "show network-instance {network_instance} fib {af} ipv6-prefix-entry {prefix}",
]
def cli(self, network_instance="default", af="IPV4", prefix=None, output=None):

# ShowFibNexthopEntries — different LITERAL entry-type
cli_command = [
    "show network-instance {network_instance} fib {af} ipv4-nexthop-entry",
    "show network-instance {network_instance} fib {af} ipv6-nexthop-entry",
]
def cli(self, network_instance="default", af="IPV4", index=None, output=None):

# WRONG — {af_prefix_entry} is a variable wildcard, matches ALL entry types
cli_command = [
    "show network-instance {network_instance} fib {af} {af_prefix_entry}",
]
# This matches "fib IPV4 ipv4-nexthop-entry" too! Last class wins.
```

**Pattern for multi-class, multi-AF parsers (RIB/FIB):**
Each parser class enumerates all AF variants with literal entry-type tokens. The `{af}` variable captures IPv4/IPv6 selection. Only `{network_instance}`, `{af}`, and entry-specific filter params (like `{prefix}`, `{index}`, `{label}`) are variables.

**Reference:** `show_fib.py` (3 classes, 4 commands each) and `show_rib.py` (2 classes, 4 commands each) demonstrate this pattern.

### Lesson 2: Use `Or(str, int)` for Fields with Ambiguous Types
Collected JSON samples may show string values (like IP addresses), but **live device data** can return integers for the same fields. This is common for:
- `next-hop` — can be IP string `"10.0.0.1"` or integer NH-ID like `630`
- `pathid` — can be string `"0"` or integer `0`
- `nhid` — can be string or integer

**Always** use `Or(str, int)` for fields that could plausibly be either type. It's better to be permissive in the schema than to fail on live devices.

```python
# CORRECT — defensive typing for ambiguous fields
Optional("next-hop"): Or(str, int),
Optional("pathid"): Or(str, int),
Optional("nhid"): Or(str, int),

# WRONG — too strict, will fail on live devices
Optional("next-hop"): str,
```

### Lesson 3: `parsers.json` Stale Cache After `cli_command` Changes
MetaParser uses `parsers.json` for command-to-parser resolution. When you change `cli_command` in a parser class, the old patterns persist in `parsers.json` until you regenerate it. This causes confusing errors where the wrong parser class is called, or old `{variable}` names appear in error messages even though the source code is correct.

**ALWAYS run `make json`** from the genieparser directory after any `cli_command` change:
```bash
cd genieparser && make json
```

**Also clear `.pyc` bytecode caches** to avoid stale compiled code:
```bash
find genieparser/ -name "*.pyc" -delete
find genieparser/ -name "__pycache__" -type d -exec rm -rf {} +
```

**Debugging tip:** If you get `TypeError: unexpected keyword argument 'foo'` but `foo` doesn't appear anywhere in the source code, search `parsers.json` for the parser class name — you'll likely find stale `{foo}` patterns from a previous `cli_command` definition.

### Lesson 4: `__init__.py` is Required for Parser Discovery
The arcOS parser package **must** have an `__init__.py` with:
```python
from genie import abstract
abstract.declare_token(os='arcos')
```
Without this, `make json` and `pyats parse` cannot discover arcOS parsers.

### Lesson 5: `parsers.json` Registration
After creating new parsers **or changing `cli_command` in existing parsers**, run `make json` from the genieparser directory to regenerate `parsers.json`. This file is a symlink to `sdk_generator/outputs/github_parser.json`. The `make_genieparser()` function resolves the `sdk_generator` path from the genie core install location (not from genieparser), so you may need a symlink:
```bash
ln -s /path/to/genieparser/sdk_generator /path/to/venv/lib/python3.x/sdk_generator
```

**CRITICAL:** Always clear `.pyc` caches after parser changes and before running `make json`:
```bash
find genieparser/ -name "*.pyc" -delete && find genieparser/ -name "__pycache__" -type d -exec rm -rf {} +
cd genieparser && make json
```

### Lesson 6: Non-Protocol Hierarchy Parsers
Not all features live under `network-instance → protocols → protocol`. Some features have their own containers directly under `network-instance`:
- **RIB**: `network-instance → arcos-rib:rib[]` (uses `address-family` to distinguish IPv4/IPv6)
- **FIB**: `network-instance → arcos-fib:fib[]` (uses `address-family` to distinguish IPv4/IPv6)

For these, do NOT use the `_get_protocol_data()` helper. Instead, navigate directly:
```python
data = json_output.get("data", {})
ni_container = data.get(OPENCONFIG_NETWORK_INSTANCES, {})
for ni in ni_container.get("network-instance", []):
    for rib in ni.get(ARCOS_RIB, []):
        # Process RIB data directly
    for fib in ni.get(ARCOS_FIB, []):
        # Process FIB data directly
```

**Key patterns for RIB/FIB parsers:**
- Multiple parser classes per file (e.g., `ShowFibPrefixEntries`, `ShowFibNexthopEntries`, `ShowFibLabelEntries`)
- Each class uses literal entry-type tokens + `{af}` variable (see Lesson 1, Rule 2)
- Constants: `ARCOS_RIB = "arcos-rib:rib"`, `ARCOS_FIB = "arcos-fib:fib"` in constants.py
- Only `cli()` parameters that appear as `{variables}` in `cli_command` — remove any unused derived variables

## CRITICAL: Parser Output Conventions (Mandatory)

These conventions were validated against the existing arcOS parser codebase and MUST be followed for every parser:

### Convention 1: Hyphenated Field Names (Keep Original JSON Keys)
All field names in the parsed output schema **keep their original hyphens** from the JSON. Keys are NEVER converted to underscores. Only **values** use underscores where applicable.

- `level-capability` stays `level-capability` (key keeps hyphen)
- `max-ecmp-paths` stays `max-ecmp-paths` (key keeps hyphen)
- `hold-time` stays `hold-time` (key keeps hyphen)
- `neighbor-ipv4-address` stays `neighbor-ipv4-address` (key keeps hyphen)

**Values** use underscores: `LEVEL_1_2`, `SIMPLE_KEY`, `POINT_TO_POINT` (enum-style constants).

**Compound keys constructed from values:** When building dict keys from AFI+SAFI or similar compound values, join with **hyphens** (NOT underscores):
```python
# CORRECT — hyphen between components
af_key = f"{afi_name}-{safi_name}"   # produces "IPV6-UNICAST"

# WRONG — never underscore in constructed keys
af_key = f"{afi_name}_{safi_name}"   # produces "IPV6_UNICAST" ← WRONG
```

**Values-used-as-keys:** When ALL_CAPS enum values become dict keys (e.g., TLV type names used to index a dict), these keep their original form with underscores since they are values:
```python
# These are values used as dict keys — underscores are OK
tlv_data["AREA_ADDRESSES"] = ...      # value, not structural key
tlv_data["IS_REACHABILITY"] = ...     # value, not structural key
label_db["ISIS-SRGB"] = ...           # hyphen (compound structural key)
```

**Note:** Keys that have no hyphens in the original JSON stay as-is (e.g., `passive`, `enabled`, `metric`, `priority`). The top-level `"network-instance"` key also keeps its hyphen (standard pyATS convention).

**Quick test:** If a key looks like `some_thing` (lowercase with underscores), it's WRONG. Convert to `some-thing`. If a value looks like `SOME_THING` (ALL_CAPS with underscores), it's CORRECT.

### Convention 2: Flatten `state`/`config` Wrappers
OpenConfig JSON nests operational data inside `state` or `config` containers. The parser **removes** these intermediate wrappers and promotes the inner fields up one level.

- JSON path: `global → state → level-capability` → Parsed: `global → level-capability`
- JSON path: `interface → state → oper-status` → Parsed: `interface → oper-status`

The `state` and `config` keys should **never** appear in the parsed output schema.

### Convention 3: ALL Fields Optional
**Every single field** in the parsed output schema must be wrapped in `Optional()`. This handles cases where devices return incomplete data, features are not configured, or fields are absent. The only exceptions are `Any()` keys (which are already dynamic).

```python
# CORRECT — every field Optional, keys keep hyphens
Optional("global"): {
    Optional("net"): list,
    Optional("level-capability"): str,
    Optional("max-ecmp-paths"): int,
}

# WRONG — never use required fields
"global": {
    "net": list,              # ← WRONG: not Optional
    "level-capability": str,  # ← WRONG: not Optional
}
```

### Convention 4: Strip ALL Known Prefixes from Keys AND Values
Both OpenConfig standard prefixes and ArcOS augment prefixes must be stripped from field names and field values.

**Key prefixes to strip (by feature):**

*ISIS:*
- `arcos-openconfig-isis-augments:` (e.g., `arcos-openconfig-isis-augments:is-type` → `is-type`)

*Segment Routing:*
- `arcos-openconfig-segment-routing-augments:` (e.g., `arcos-openconfig-segment-routing-augments:sid` → `sid`)

*Interfaces:*
- `openconfig-if-ethernet:` and `openconfig-if-ip:`

*Routing Policy:*
- `arcos-openconfig-routing-policy-augments:`
- `openconfig-routing-policy:`
- `openconfig-isis-policy:`
- `arcos-ospf-policy:`

*Static Routing:*
- `arcos-openconfig-local-routing-augments:`

*System/Version:*
- `arcos-openconfig-system-augments:`
- `openconfig-system:`

*BGP (expected — verify with actual JSON):*
- `openconfig-bgp:` or `openconfig-bgp-types:`
- `arcos-openconfig-bgp-augments:` (if present)
- `openconfig-bgp-policy:`

*Generic rule:* Any `arcos-*:`, `openconfig-*:`, `oc-*:` prefix on keys → strip.

**Value prefixes to strip:**
- `openconfig-isis-types:` (e.g., `openconfig-isis-types:LEVEL_1_2` → `LEVEL_1_2`)
- `oc-isis-types:` (e.g., `oc-isis-types:LEVEL_2` → `LEVEL_2`)
- `arcos-isis-types:` (e.g., `arcos-isis-types:LEVEL_1_2` → `LEVEL_1_2`)
- `arcos-openconfig-isis-augments:` on values
- `oc-pol-types:` / `openconfig-policy-types:` (e.g., `oc-pol-types:ISIS` → `ISIS`)
- `openconfig-keychain-types:` on values
- `arcos-mpls:` on values
- `openconfig-network-instance:` on values
- `openconfig-bgp-types:` on values (for BGP)
- Any `openconfig-*:`, `oc-*:`, `arcos-*:` namespace prefix on values

**Implementation:** Use the constants from `constants.py` and build a prefix-stripping utility. Add new constants for each feature:
```python
# constants.py — add as needed for new features
ARCOS_BGP_AUGMENTS = "arcos-openconfig-bgp-augments"       # verify with actual JSON
OPENCONFIG_BGP = "openconfig-bgp:bgp"                       # verify with actual JSON
OPENCONFIG_BGP_TYPES = "openconfig-bgp-types"
```

## Workflow Overview

```
User provides:
  - JSON output from show command (| display json)
  - Command name (e.g., "show isis neighbors")
  - Optional: reference parser or pre-approved schema

         ↓

STAGE 1 — SCHEMA PROPOSAL
  1. Analyze JSON structure
  2. Propose expected parsed schema (pyATS schema dict)
  3. Save proposal to orchestrator/proposals/pending/
  4. User reviews and provides feedback
  5. Iterate until "approved"

         ↓ (APPROVED)

STAGE 2 — CODE GENERATION
  6. Generate parser class with approved schema
  7. Generate unit test with JSON as golden data
  8. Validate test passes
  9. Save to genieparser/src/genie/libs/parser/arcos/
```

## Stage 1: Schema Proposal

### User Input

The user provides:
1. **JSON output** — Either as a file path or pasted directly. The output must be from `show <command> | display json`
2. **Command name** — E.g., "show isis neighbors", "show bgp summary"
3. **Optional reference** — Path to another OS's parser (IOS-XR, IOS-XE) to use as a starting point
4. **Optional:** Pre-approved schema (if reusing an existing schema, skip to Stage 2)

### Pre-Check: Does This Parser Already Exist?

Before proposing a schema, **always search the existing codebase** first:

1. Search `genieparser/src/genie/libs/parser/arcos/show_isis.py` (and other `show_*.py` files) for a parser that already handles this command
2. Search for the command name or keywords in existing parser `cli_command` attributes
3. If a parser already exists, **report this to the user** instead of creating a duplicate
4. If it exists but needs updating, propose schema changes to the existing parser

### Proposal Process

1. Validate the JSON is well-formed
2. Analyze the structure and identify:
   - Top-level keys
   - Nested hierarchies
   - Array vs. dict patterns
   - Field types (string, int, bool, list, dict)
   - OpenConfig namespace prefixes (e.g., "arcos-openconfig-isis-augments")
3. Propose a pyATS schema dictionary following MetaParser conventions:
   - Use `Any()` for dynamic keys (like system IDs, interface names)
   - Use `Optional()` for conditional fields
   - Use `Or()` for fields that can be multiple types
   - Align field names with OpenConfig where applicable
4. Create a markdown proposal file at:
   ```
   orchestrator/proposals/pending/parser-<command-slug>-schema.md
   ```
   The proposal includes:
   - Command being parsed
   - JSON structure overview
   - Proposed schema dict (as a Python code block)
   - Rationale for key decisions (e.g., why something is Optional)
5. Ask the user to review and provide feedback

### Iteration

The user may suggest:
- Renaming fields to match OpenConfig better
- Making optional fields required or vice versa
- Changing type hints (str vs. int vs. list)
- Adding/removing fields based on domain knowledge
- Simplifying or flattening the hierarchy

Claude revises the proposal and repeats until the user says "approved".

### Approval

When the user says "approved" (or confirms the schema is ready), the proposal is locked. The file stays in `orchestrator/proposals/pending/` as an audit trail.

---

## Stage 2: Code Generation (after approval only)

### Parser Class Generation

Generate the parser class following EXACT patterns from existing arcOS parsers. Use the reference parsers in `/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/genieparser/src/genie/libs/parser/arcos/` as the template.

#### Key Components

**Imports:**
```python
import json
import logging
from typing import Any as TypeAny, Dict, Optional as TypeOptional

from genie.metaparser import MetaParser
from genie.metaparser.util.schemaengine import Any, Optional, Or
from genie.metaparser.util.exceptions import SchemaEmptyParserError

from genie.libs.parser.arcos.constants import (
    ARCOS_ISIS_AUGMENTS,
    OPENCONFIG_NETWORK_INSTANCES,
    # ... other constants as needed
)
from genie.libs.parser.arcos.utils import load_json_robust, validate_input

logger = logging.getLogger(__name__)
```

**Schema Class:**
```python
class Show<Command>Schema(MetaParser):
    """Schema for ArcOS ``<show command>`` output.

    Brief description of the structure.
    """
    schema = {
        # ... approved schema dict from Stage 1
    }
```

**Parser Class:**

**CRITICAL: `cli_command` Variable Rules (see Lesson 1)**
- Every `{variable}` in `cli_command` MUST match a `cli()` parameter name exactly
- Use LITERAL TEXT for tokens that distinguish parser classes (e.g., `ipv4-prefix-entry`)
- Keep `{af}` as a variable so MetaParser captures IPv4/IPv6 selection
- `cli_command` can be a string (single command) or list of strings (multiple variants)

```python
class Show<Command>(Show<Command>Schema):
    """Parser for ArcOS <show command> (JSON format).

    Command pattern::

        show <command> | display json
    """

    # Single command — simple case
    cli_command = "show <command>"

    # OR: Multi-AF with literal entry-type tokens
    # cli_command = [
    #     "show network-instance {network_instance} fib {af} ipv4-prefix-entry",
    #     "show network-instance {network_instance} fib {af} ipv4-prefix-entry {prefix}",
    #     "show network-instance {network_instance} fib {af} ipv6-prefix-entry",
    #     "show network-instance {network_instance} fib {af} ipv6-prefix-entry {prefix}",
    # ]
    # NOTE: Only {network_instance}, {af}, {prefix} are variables (cli() params).
    # Entry-type tokens (ipv4-prefix-entry) are LITERAL to avoid cross-parser ambiguity.

    def cli(self, output: TypeOptional[str] = None) -> Dict[str, TypeAny]:
        if output is None:
            cmd = f"{self.cli_command} | display json | nomore"
            logger.debug("Executing command: %s", cmd)
            output = self.device.execute(cmd)

        logger.debug("Parsing output")
        ret_dict: Dict[str, TypeAny] = {}

        try:
            parsed_json = load_json_robust(output)
            # Extract and transform JSON into ret_dict using the approved schema
            # Navigate the JSON structure and populate ret_dict

        except Exception as e:
            logger.error("Error parsing output: %s", e)
            raise

        return ret_dict
```

#### JSON Parsing Pattern

Always use `load_json_robust()` from `utils.py`:
```python
parsed_json = load_json_robust(output)
```

This handles both raw JSON strings and pre-decoded dicts, and tolerates trailing output.

#### Field Extraction Pattern

For OpenConfig JSON, follow these steps strictly:

1. Navigate to the data container: `data = parsed_json.get("data", {})`
2. Navigate to the relevant namespace: `system = data.get("openconfig-system:system", {})`
3. **Flatten:** Access the `state` or `config` wrapper but **do not** include it in the output hierarchy
4. **Keep field names:** Keep hyphenated JSON keys as-is (do NOT convert to underscores)
5. **Strip prefixes:** Remove all namespace prefixes from both keys and values
6. **Optional handling:** Every field extraction uses `.get()` with safe defaults

Example from ISIS global parser:
```python
data = parsed_json.get("data", {})
ni_container = data.get(OPENCONFIG_NETWORK_INSTANCES, {})

for ni in ni_container.get("network-instance", []):
    ni_name = ni.get("name")
    for protocol in ni.get("protocols", {}).get("protocol", []):
        isis_data = protocol.get("isis", {})
        global_data = isis_data.get("global", {})
        state = global_data.get("state", {})  # Access state...

        # ...but flatten it into the "global" dict (no "state" key in output)
        global_dict = {}
        if "net" in state:
            global_dict["net"] = state["net"]
        if "level-capability" in state:
            # Strip prefix from VALUE, keep hyphen in KEY
            val = state["level-capability"]
            val = val.replace("openconfig-isis-types:", "").replace("oc-isis-types:", "")
            global_dict["level-capability"] = val  # key keeps hyphen
        if "max-ecmp-paths" in state:
            global_dict["max-ecmp-paths"] = state["max-ecmp-paths"]  # key keeps hyphen

        # Handle augmented fields — strip augment prefix from key but keep hyphen
        aug_prefix = f"{ARCOS_ISIS_AUGMENTS}:"
        if f"{aug_prefix}is-type" in state:
            val = state[f"{aug_prefix}is-type"]
            val = val.replace("arcos-isis-types:", "")
            global_dict["is-type"] = val  # key keeps hyphen after prefix strip
```

**Key rules in this pattern:**
- `state` is accessed but NOT included as a key in `global_dict`
- Keys KEEP hyphens: `max-ecmp-paths` stays `max-ecmp-paths` (NOT converted to underscores)
- All namespace prefixes stripped from values: `arcos-isis-types:LEVEL_1_2` → `LEVEL_1_2`
- Augment prefixes stripped from keys but hyphens kept: `arcos-openconfig-isis-augments:is-type` → `is-type`

#### Class Naming Convention

- **Schema class:** `Show<Command>Schema` (e.g., `ShowIsisNeighborsSchema`)
- **Parser class:** `Show<Command>` (e.g., `ShowIsisNeighbors`)
- File name: `show_<command>.py` (e.g., `show_isis_neighbors.py`)
- OS token in pyATS: `arcos`

### Unit Test Generation

Generate a test file in the same directory as the parser, following the pattern from existing tests.

**Test file location:**
```
genieparser/src/genie/libs/parser/arcos/tests/test_arcos_<command>.py
```

**Test structure:**
```python
from pathlib import Path
import pytest

from genie.libs.parser.arcos.show_<command> import Show<Command>

# Use the local ArcOS test_samples directory
SAMPLES_DIR = Path(__file__).parent / "test_samples"

pytestmark = pytest.mark.skipif(
    not SAMPLES_DIR.exists(),
    reason="ArcOS local test_samples directory not available",
)

def test_show_<command>_sample():
    """Validate parsing of ArcOS show <command> using local sample JSON."""

    sample_file = SAMPLES_DIR / "<command>.json"
    if not sample_file.exists():
        pytest.skip(f"Sample file not found: {sample_file}")

    output = sample_file.read_text()

    parser = Show<Command>(device="dummy")
    result = parser.cli(output=output)

    # Assert top-level structure
    assert isinstance(result, dict)
    assert "<key>" in result

    # Assert specific parsed values from the JSON
    assert result["<key>"]["<field>"] == "<expected_value>"
    # ... more assertions for key fields
```

**Golden Data (test sample JSON):**
Save the user-provided JSON to:
```
genieparser/src/genie/libs/parser/arcos/tests/test_samples/<command>.json
```

### Test Validation

Before finalizing:
1. Run the unit test to ensure it passes
2. Verify the parser produces output matching the approved schema
3. Check for any parse errors or edge cases

---

## How to Use This Skill

### Scenario 1: New parser from JSON output

**User input:**
```
I need a parser for "show isis neighbors | display json".
Here's the JSON output [paste or file path]
```

**Claude:**
1. Reads the JSON
2. Analyzes structure
3. Proposes schema to orchestrator/proposals/pending/parser-isis-neighbors-schema.md
4. Asks for review
5. Iterates based on feedback
6. Once approved, generates code and test
7. Validates test passes
8. Saves to genieparser/

### Scenario 2: Parser with pre-approved schema

**User input:**
```
Use this schema (paste schema dict) to generate a parser for "show bgp summary | display json"
JSON output: [paste]
```

**Claude:**
1. Skips Stage 1 (schema already approved)
2. Generates parser code directly
3. Creates and validates unit test
4. Saves files

### Scenario 3: Regenerate existing parser

**User input:**
```
Can you regenerate the show_isis parser?
Here's the updated JSON output from the device.
```

**Claude:**
1. Reads the JSON
2. May propose an updated schema (showing what changed)
3. After approval, generates the new parser code
4. Tests against the JSON
5. Replaces the old parser

---

## Key File Locations

**Workspace paths:**
- Proposals: `/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/orchestrator/proposals/pending/`
- Parser code: `/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/genieparser/src/genie/libs/parser/arcos/`
- Parser tests: `/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/genieparser/src/genie/libs/parser/arcos/tests/`
- Test samples: `/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/genieparser/src/genie/libs/parser/arcos/tests/test_samples/`

**Reference materials:**
- Patterns doc: `/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/orchestrator/patterns-extracted.md`
- Utils: `/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/genieparser/src/genie/libs/parser/arcos/utils.py`
- Constants: `/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/genieparser/src/genie/libs/parser/arcos/constants.py`
- Example parsers: `show_isis.py`, `show_version.py`, `show_interface.py`, etc.

---

## Implementation Checklist

When executing this skill:

**Stage 1 — Schema Proposal:**
- [ ] Read and validate input JSON (well-formed, not empty)
- [ ] Analyze JSON structure (identify arrays, nested dicts, field types)
- [ ] Identify OpenConfig namespaces and ARCOS augments
- [ ] Draft proposed schema dict with proper Optional/Any/Or usage
- [ ] Create proposal file in orchestrator/proposals/pending/
- [ ] Ask user for review and feedback
- [ ] Iterate on schema based on feedback (don't move to Stage 2 until approved)

**Stage 2 — Code Generation (only after approval):**
- [ ] Generate parser class following exact patterns from reference parsers
- [ ] Include proper imports (MetaParser, utils, constants)
- [ ] Implement cli() method with JSON parsing using load_json_robust()
- [ ] Add docstrings and logging
- [ ] Generate unit test with golden data from provided JSON
- [ ] Create test_samples directory if needed and save JSON
- [ ] Run test to validate parser works
- [ ] Save parser code to genieparser/src/genie/libs/parser/arcos/show_<command>.py
- [ ] Save test code to genieparser/src/genie/libs/parser/arcos/tests/test_arcos_<command>.py
- [ ] Report success and locations of generated files

---

## Schema Design Guidelines

When proposing a schema in Stage 1:

**MANDATORY: All fields must be `Optional()`** — There are NO required fields in arcOS parser schemas. Every field, every nested dict, every leaf value must be wrapped in `Optional()`. The only exception is `Any()` keys which are dynamic by nature.

**MANDATORY: Keep hyphens in keys** — All field names in the schema keep their original hyphens from JSON. Do NOT convert to underscores. Only values use underscores where applicable.

**MANDATORY: Flatten `state`/`config` wrappers** — Never include `state` or `config` as keys in the schema. Promote inner fields up.

**MANDATORY: Strip all namespace prefixes** — Field names and values must have all `openconfig-*:`, `oc-*:`, and `arcos-*:` prefixes stripped (but keep hyphens in resulting keys).

**Use `Any()` for:**
- Dynamic keys like system IDs, interface names, network instance names
- Keys that vary based on configuration (e.g., protocol instance names)

**Use `Or()` for:**
- Fields that can be different types (e.g., uptime as int OR string)
- Fields with multiple possible value types (use sparingly)

**Example (correct):**
```python
schema = {
    "network-instance": {
        Any(): {                              # network instance name
            "isis": {
                Any(): {                      # protocol instance name
                    Optional("global"): {     # flattened — no "state" wrapper
                        Optional("net"): list,
                        Optional("level-capability"): str,   # keeps hyphen from JSON
                        Optional("max-ecmp-paths"): int,     # keeps hyphen from JSON
                        Optional("is-type"): str,            # prefix stripped, keeps hyphen
                    }
                }
            }
        }
    }
}
```

**Example (WRONG — do NOT do this):**
```python
schema = {
    "network-instance": {
        Any(): {
            "isis": {
                Any(): {
                    "global": {                    # ← WRONG: not Optional
                        "state": {                 # ← WRONG: state wrapper included
                            "level_capability": str,  # ← WRONG: underscore in key
                            Optional("max_ecmp_paths"): int,  # ← WRONG: underscore in key
                        }
                    }
                }
            }
        }
    }
}
```

---

## Error Handling

If the user provides:
- **Invalid JSON:** Report the error, ask them to verify the JSON output
- **Empty output:** Ask them to run the show command again on a device
- **CLI text instead of JSON:** Remind them to append `| display json` to the show command
- **Incomplete output:** Ask for the full output from a lab device

If code generation fails:
- Capture the error message
- Suggest adjustments to the schema (e.g., missing fields, wrong types)
- Do NOT write broken code to disk

---

## Multi-Feature Support (Beyond ISIS)

This skill supports ALL arcOS features, not just ISIS. Each feature follows the same conventions but has its own namespace prefixes and JSON structure.

### Feature-Specific Guidance

#### BGP Parsers
BGP uses the same `network-instance → protocols → protocol` hierarchy as ISIS, but with `bgp` instead of `isis`:

```
data → network-instances → network-instance[] → protocols → protocol[] → bgp
```

**Key BGP JSON paths (expected — verify with actual device JSON):**
- `bgp → global → state` → global BGP config (AS number, router-id)
- `bgp → neighbors → neighbor[]` → BGP peer list
- `bgp → neighbors → neighbor → state` → peer state (session-state, established-transitions)
- `bgp → neighbors → neighbor → afi-safis → afi-safi[]` → per-AFI/SAFI counters
- `bgp → peer-groups → peer-group[]` → peer group definitions

**BGP protocol identifier:** `"BGP"` (not `"ISIS"`)
```python
for protocol in ni.get("protocols", {}).get("protocol", []):
    # Check for BGP protocol
    if "bgp" in protocol:
        bgp_data = protocol["bgp"]
        # ...
```

**BGP namespace prefixes (add to constants.py as discovered):**
```python
ARCOS_BGP_AUGMENTS = "arcos-openconfig-bgp-augments"     # verify
OPENCONFIG_BGP_TYPES = "openconfig-bgp-types"
```

**Common BGP commands to parse:**
- `show network-instance {ni} protocol BGP {instance} neighbor | display json`
- `show network-instance {ni} protocol BGP {instance} neighbor {address} | display json`
- `show network-instance {ni} protocol BGP {instance} rib afi-safi {afi} {safi} | display json`
- `show network-instance {ni} protocol BGP {instance} summary | display json`

#### BFD Parsers
BFD may appear under `bfd` in the protocol hierarchy or as a standalone container.

#### Interface Parsers
Interfaces use `openconfig-interfaces:interfaces → interface[]` at the top level (not nested under network-instance protocols).

**Known interface namespace prefixes:**
- `openconfig-if-ethernet:`
- `openconfig-if-ip:`

#### Routing Policy Parsers
Routing policy uses `openconfig-routing-policy:routing-policy` at the top level.

**Known routing policy namespace prefixes:**
- `openconfig-routing-policy:`
- `arcos-openconfig-routing-policy-augments:`
- `openconfig-isis-policy:`
- `openconfig-bgp-policy:`
- `arcos-ospf-policy:`

#### RIB Parsers (Non-Protocol Hierarchy)
RIB does NOT use the `protocols → protocol` hierarchy. Instead, it has its own container directly under network-instance:

```
data → network-instances → network-instance[] → arcos-rib:rib[]
    .address-family == "openconfig-types:IPV4" or "openconfig-types:IPV6"
    .ipv4-entries / .ipv6-entries → entry[]
    .ipv4-label-entries / .ipv6-label-entries → entry[]
```

**Key RIB patterns (see `show_rib.py` as reference):**
- `cli_command` uses `{af}` as a variable + literal entry-type tokens (see Lesson 1, Rules 2-3)
- `Or(str, int)` for `next-hop`, `pathid`, `nhid` fields (see Lesson 2)
- Constants: `ARCOS_RIB = "arcos-rib:rib"` in constants.py
- Two parser classes in one file: `ShowRibEntries` (routes) and `ShowRibLabelEntries` (MPLS labels)

**Common RIB commands (literal entry-types, {af} variable):**
- `show network-instance {ni} rib {af} ipv4-entries | display json`
- `show network-instance {ni} rib {af} ipv6-entries entry {prefix} | display json`
- `show network-instance {ni} rib {af} ipv4-label-entries | display json`
- `show network-instance {ni} rib {af} ipv6-label-entries entry {label} | display json`

#### FIB Parsers (Non-Protocol Hierarchy)
FIB follows the same pattern as RIB with its own container under `arcos-fib:fib[]`:

**Key FIB patterns (see `show_fib.py` as reference):**
- Three parser classes: `ShowFibPrefixEntries`, `ShowFibNexthopEntries`, `ShowFibLabelEntries`
- Each class uses literal entry-type tokens to avoid cross-parser ambiguity (see Lesson 1, Rule 2)
- `{af}` is a variable, entry-type tokens are literal
- Constants: `ARCOS_FIB = "arcos-fib:fib"` in constants.py
- `Or(str, int)` for `next-hop` fields (see Lesson 2)

### Parser Convention 1 Status

All parsers are Convention 1 compliant:

| Parser File | Status | Notes |
|---|---|---|
| show_isis.py | COMPLIANT | Gold standard reference |
| show_interface.py | COMPLIANT | |
| show_routing_policy.py | COMPLIANT | |
| show_static_routing.py | COMPLIANT | |
| show_segment_routing.py | COMPLIANT | |
| show_srv6.py | COMPLIANT | |
| show_version.py | COMPLIANT | |
| show_mpls.py | COMPLIANT | |
| show_rib.py | COMPLIANT | Non-protocol hierarchy, multi-class, Or(str,int), literal entry-type tokens |
| show_fib.py | COMPLIANT | Non-protocol hierarchy, 3 classes, literal entry-type tokens, Or(str,int) |

Any of these parsers can now be used as reference templates for new parser generation.

**Best references by pattern:**
- **Protocol hierarchy (ISIS/BGP):** `show_isis.py`
- **Non-protocol hierarchy (RIB/FIB):** `show_rib.py`, `show_fib.py`
- **Simple flat output:** `show_version.py`
- **Multi-class with literal entry-type disambiguation:** `show_fib.py` (3 classes: prefix, nexthop, label)
- **AF as variable with literal entry-types:** `show_rib.py`, `show_fib.py` (uses `{af}` variable + literal `ipv4-*-entry`/`ipv6-*-entry`)

---

## Post-Generation Verification Checklist

After generating any parser, run these 5 checks before declaring it complete:

### CHECK 1: Schema Key Compliance
Every key in `Optional("...")` or string literal key in the schema must use hyphens, not underscores.
```python
# Scan for violations
import re
violations = re.findall(r'Optional\(["\']([a-z][a-z0-9]*(?:_[a-z0-9]+)+)["\']', schema_code)
assert len(violations) == 0, f"Schema keys with underscores: {violations}"
```

### CHECK 2: Parser Method Dict Key Assignments
Every `result[key]`, `.setdefault(key)`, `.get(key)` in parser methods must use hyphenated keys.
```python
key_pattern = re.compile(r'''(?:setdefault|\.get|\[)\s*\(['"](([a-z][a-z0-9]*(?:_[a-z0-9]+)+))['"]\)''')
# Violations = lowercase_with_underscore keys
```

### CHECK 3: Top-Level Container Keys
Container keys like `"fast-reroute"`, `"redistribute-routes"` etc. must use hyphens.

### CHECK 4: Test File Compliance
All dict key access in test assertions must match the parser output (hyphenated keys).

### CHECK 5: AF Key Construction
Any `f"{afi}-{safi}"` compound key construction uses hyphens:
```python
# Verify: search for f-string key construction
# Must be f"{afi_name}-{safi_name}" (hyphen), NEVER f"{afi_name}_{safi_name}" (underscore)
```

### CHECK 6: `cli_command` Variable Safety
Every `{variable}` in `cli_command` must correspond to a parameter in the `cli()` method signature.
```python
import re
# Extract {variables} from cli_command
if isinstance(cli_command, list):
    all_vars = set()
    for cmd in cli_command:
        all_vars.update(re.findall(r'\{(\w+)\}', cmd))
else:
    all_vars = set(re.findall(r'\{(\w+)\}', cli_command))

# These must all be parameters of cli()
# Failure means MetaParser will pass unexpected kwargs → TypeError
```

### CHECK 7: `Or(str, int)` for Ambiguous Fields
Fields like `next-hop`, `pathid`, `nhid` that could be string or integer on live devices must use `Or(str, int)`, not plain `str`.

### CHECK 8: `__init__.py` Package Registration
Verify `genieparser/src/genie/libs/parser/arcos/__init__.py` exists and contains:
```python
from genie import abstract
abstract.declare_token(os='arcos')
```

**Automated check:** Run the standalone verification script pattern from `dry_run_standalone.py` (adapted for the new parser file).

---

## Approval is Final

Once the user says "approved" for a schema:
- The proposal file is locked (audit trail)
- Code generation proceeds without further schema questions
- If Stage 2 reveals issues, the user can request a new proposal to refine the schema
- Never silently change the schema after approval

---

## Quality Standards

All generated code must:
- Follow PEP 8 style (as seen in existing parsers)
- Include docstrings for classes and methods
- Include logger.debug() calls for clarity
- Use type hints (TypeAny, Dict, Optional, TypeOptional)
- Handle JSON parsing errors gracefully (log and re-raise or return empty dict as appropriate)
- Have 100% test coverage of core parsing logic (at minimum, assert key fields are parsed)
- Never use regex (JSON only)
- Never call device.configure() or other config methods (parsers only parse)

---

## References

For detailed code patterns and conventions, read:
- `/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/orchestrator/patterns-extracted.md` — Complete extracted patterns
- **`show_isis.py`** — Gold standard reference (fully Convention 1 compliant after v1.3 fixes)
- **`show_mpls.py`** — Clean non-ISIS reference (Convention 1 compliant)
- `/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/PLAN.md` — Full orchestration context
- `/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/Command_Line_Interface/Border_Gateway_Protocol.adoc` — BGP CLI reference
- `/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/Command_Line_Interface/BFD.adoc` — BFD CLI reference

All 10 arcOS parser files are Convention 1 compliant and can be used as reference templates.

---

## Next Steps After Parser Generation

Once a parser is generated and tested:
1. Run the **Post-Generation Verification Checklist** (all 5 checks must pass)
2. The parser is ready to be used by API generation (Skill 4: `arcos-api-gen`)
3. The parser can be referenced in test plans (Skill 5: `arcos-testplan-gen`)
4. The parser can be used in test scripts (Skill 6: `arcos-script-gen`)
5. Add the parser to the feature task tracking in `orchestrator/tasks/<feature>/feature-plan.yaml`

---

*Version: 1.7 — 2026-03-09*
*Lesson 1 rewritten: 3 rules for cli_command — variables match cli() params, literal tokens distinguish parser classes, {af} stays variable. Lesson 3 replaced: parsers.json stale cache debugging. Lesson 5 updated: always clear .pyc and run make json after cli_command changes. Lesson 6 updated: FIB added alongside RIB. Parser table: show_fib.py added. FIB parser section added. 10 parser files now Convention 1 compliant.*
