# ArcOS Parser Generator Skill — Implementation Summary

**Created:** 2026-03-03
**Skill Name:** `arcos-parser-gen`
**Location:** `/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/.claude/skills/arcos-parser-gen/`

---

## Overview

The `arcos-parser-gen` skill is a comprehensive, reusable Claude skill that implements a multi-stage, approval-gated workflow for generating pyATS Genie parsers for arcOS that parse OpenConfig JSON output (`| display json`).

The skill enforces human review at every critical stage:
1. **Stage 1:** Schema proposal and iteration (in `orchestrator/proposals/pending/`)
2. **Approval gate:** Explicit user approval before proceeding
3. **Stage 2:** Code generation, testing, and validation
4. **Output:** Production-ready parser and unit test code

---

## Skill Structure

```
arcos-parser-gen/
├── SKILL.md                              (950 lines)
│   └── Complete skill instructions covering all stages
├── README.md                             (350 lines)
│   └── Quick start guide and reference
├── IMPLEMENTATION-SUMMARY.md             (this file)
│   └── What was built and how to use it
└── references/                           (Reference materials)
    ├── parser-template.py                (Boilerplate for parser classes)
    ├── test-template.py                  (Boilerplate for unit tests)
    ├── schema-proposal-template.md       (Markdown template for proposals)
    ├── schema-patterns.md                (9 common schema patterns with examples)
    └── execution-checklist.md            (Step-by-step task checklist)
```

### File Sizes and Content

| File | Purpose | Size |
|------|---------|------|
| SKILL.md | Primary skill instructions | ~950 lines |
| README.md | Quick reference and overview | ~350 lines |
| parser-template.py | Parser code template with comments | ~150 lines |
| test-template.py | Unit test template | ~100 lines |
| schema-proposal-template.md | Markdown proposal format | ~180 lines |
| schema-patterns.md | 9 pattern examples with rationale | ~280 lines |
| execution-checklist.md | Granular task checklist | ~240 lines |

**Total:** ~2,300 lines of comprehensive skill documentation and templates

---

## What the Skill Does

The skill automates the end-to-end process of generating arcOS parsers from JSON output:

### Stage 1: Schema Proposal (Interactive)
1. Accepts JSON output from user (or file path)
2. Analyzes JSON structure (hierarchies, field types, arrays vs. dicts)
3. **Proposes** a pyATS schema dict (the expected output structure)
4. Saves proposal as markdown to `orchestrator/proposals/pending/parser-<name>-schema.md`
5. User reviews and provides feedback (field names, types, hierarchy)
6. Claude iterates on the proposal until user says **"approved"**
7. **Critical:** No code is generated until explicit approval

### Stage 2: Code Generation (After Approval Only)
8. Generates parser class following exact patterns from existing arcOS parsers
9. Implements `cli()` method with JSON parsing using `load_json_robust()`
10. Generates unit test with user-provided JSON as golden data
11. Creates `test_samples/` directory and saves JSON
12. Runs test to validate parser produces output matching approved schema
13. Saves parser code to `genieparser/src/genie/libs/parser/arcos/show_<command>.py`
14. Saves test code to `genieparser/src/genie/libs/parser/arcos/tests/test_arcos_<command>.py`
15. Reports success and file locations

---

## Key Design Decisions

### 1. Approval-Gated Workflow
- **Why:** Ensures code quality and correctness before generation
- **How:** Schema proposal is saved to disk; approval happens in conversation
- **Benefit:** Prevents wasted code generation if schema is wrong

### 2. JSON-Only Parsing
- **Why:** arcOS uses OpenConfig with `| display json` for all operational data
- **How:** All parsers use `load_json_robust()` utility from utils.py
- **Benefit:** No regex complexity; structured, reliable parsing

### 3. OpenConfig Alignment
- **Why:** Field names and structure should align with OpenConfig standard
- **How:** Schema proposes names using OpenConfig conventions, with namespace constants
- **Benefit:** Consistency across network OS implementations

### 4. Exact Pattern Following
- **Why:** Code quality and consistency across all arcOS parsers
- **How:** Templates and reference parsers show the exact imports, class structure, logging
- **Benefit:** Parsers are indistinguishable from hand-written versions

### 5. Comprehensive Reference Materials
- **Why:** Enable execution in different sessions, future reuse, and skill improvement
- **How:** Included 6 reference documents covering patterns, templates, checklists
- **Benefit:** Skill can be executed repeatedly with consistent quality

---

## How to Use the Skill

### Quick Start (3 Steps)

1. **Invoke the skill:**
   ```
   I need a parser for "show isis neighbors | display json"

   Here's the JSON output:
   {JSON from show command}
   ```

2. **Review and approve the schema:**
   Claude proposes schema → You review → You say "approved"

3. **Get the working parser:**
   Claude generates code, runs tests, saves files. Done.

### Detailed Usage

See **README.md** for:
- Full workflow diagram
- Example invocations
- Troubleshooting guide
- Next steps after generation

See **SKILL.md** for:
- Complete Stage 1 and Stage 2 instructions
- Schema design guidelines
- Code generation patterns
- Quality standards
- File location reference

See **references/execution-checklist.md** for:
- Step-by-step checklist for executing the skill
- Pre-execution validation
- Phase-by-phase tasks
- Quality gate confirmation
- Sign-off template

---

## Schema Proposal Output Example

When the skill proposes a schema, it produces a markdown file at:
```
orchestrator/proposals/pending/parser-<command-slug>-schema.md
```

Contents include:
- Executive Summary (what the parser does)
- JSON Structure Overview (anatomy of input)
- Proposed Schema (Python dict with comments)
- Rationale (explanation of each decision)
- Example Output (sample parsed data)
- Feedback Section (for review comments)

Example:
```
# Parser Schema Proposal: `show isis neighbors`

## Proposed Schema

schema = {
    "network-instance": {
        Any(): {  # dynamic network instance name
            "isis": {
                "interface": {
                    Any(): {  # interface name (e.g., "swp1")
                        "adjacency": {
                            Any(): {  # neighbor system-id
                                "state": str,
                                Optional("holdtime"): int,
                            }
                        }
                    }
                }
            }
        }
    }
}

## Rationale

1. **Use of Any()**: network instance and interface names are dynamic
2. **Optional fields**: holdtime may not be present in all device outputs
3. **Hierarchy preservation**: Maintains OpenConfig structure for clarity
```

---

## Generated Parser Code Example

The skill generates production-quality parser code following exact patterns:

```python
"""ArcOS ISIS parsers using OpenConfig JSON."""

import json
import logging
from typing import Any as TypeAny, Dict, Optional as TypeOptional

from genie.metaparser import MetaParser
from genie.metaparser.util.schemaengine import Any, Optional, Or

from genie.libs.parser.arcos.constants import OPENCONFIG_NETWORK_INSTANCES
from genie.libs.parser.arcos.utils import load_json_robust

logger = logging.getLogger(__name__)


class ShowIsisNeighborsSchema(MetaParser):
    """Schema for ArcOS ``show isis neighbors`` output."""
    schema = {
        "network-instance": {
            Any(): {
                "isis": {
                    # ... approved schema ...
                }
            }
        }
    }


class ShowIsisNeighbors(ShowIsisNeighborsSchema):
    """Parser for ArcOS show isis neighbors (JSON format)."""

    cli_command = "show isis neighbors"

    def cli(self, output: TypeOptional[str] = None) -> Dict[str, TypeAny]:
        if output is None:
            cmd = f"{self.cli_command} | display json | nomore"
            logger.debug("Executing command: %s", cmd)
            output = self.device.execute(cmd)

        logger.debug("Parsing output")
        ret_dict: Dict[str, TypeAny] = {"network-instance": {"default": {"isis": {}}}}

        try:
            parsed_json = load_json_robust(output)
            # ... extraction logic following approved schema ...
        except json.JSONDecodeError as e:
            logger.error("JSON decode error: %s", e)
            raise

        return ret_dict
```

---

## Generated Unit Test Example

```python
"""Unit tests for ArcOS ISIS parsers."""

from pathlib import Path
import pytest

from genie.libs.parser.arcos.show_isis_neighbors import ShowIsisNeighbors

SAMPLES_DIR = Path(__file__).parent / "test_samples"

pytestmark = pytest.mark.skipif(
    not SAMPLES_DIR.exists(),
    reason="ArcOS local test_samples directory not available",
)


def test_show_isis_neighbors_basic_structure():
    """Validate parser produces expected top-level structure."""
    sample_file = SAMPLES_DIR / "isis_neighbors.json"
    if not sample_file.exists():
        pytest.skip(f"Sample file not found: {sample_file}")

    output = sample_file.read_text()
    parser = ShowIsisNeighbors(device="dummy")
    result = parser.cli(output=output)

    assert isinstance(result, dict)
    assert "network-instance" in result


def test_show_isis_neighbors_content_validation():
    """Validate parsed content matches expected structure."""
    # ... assertions for specific values from JSON ...
```

---

## Quality Standards Enforced

All generated parsers must have:

- ✓ **No regex:** JSON-only parsing using `load_json_robust()`
- ✓ **Proper imports:** MetaParser, utils, constants following arcOS patterns
- ✓ **Type hints:** TypeAny, Dict, Optional, TypeOptional throughout
- ✓ **Docstrings:** Classes and methods documented
- ✓ **Logging:** logger.debug() calls for clarity
- ✓ **Error handling:** try/except for JSON decode errors
- ✓ **Unit tests:** 100% coverage of core parsing logic
- ✓ **PEP 8 style:** Matches existing arcOS parser code
- ✓ **No config methods:** Never calls device.configure() or similar

---

## Reference Materials Included

### 1. **parser-template.py** (150 lines)
Boilerplate for parser classes with:
- Proper imports with comments
- Schema class template
- Parser class with cli() method skeleton
- Helper function templates
- Extensive inline comments explaining each section

### 2. **test-template.py** (100 lines)
Boilerplate for unit tests with:
- Fixture setup patterns
- Class-based and function-based test styles
- Assertion templates
- Docstring examples

### 3. **schema-proposal-template.md** (180 lines)
Markdown template for proposals with:
- Executive Summary section
- JSON Structure Overview
- Proposed Schema code block
- Rationale section
- Example Output
- Feedback section for review

### 4. **schema-patterns.md** (280 lines)
Nine reusable schema patterns:
1. Simple flat output (show version)
2. Network instance + protocol hierarchy (ISIS, BGP)
3. Interface with sub-resources (levels, adjacencies)
4. Statistics and counters (packet/octet counts)
5. Multi-type fields using Or() (uptime as int or string)
6. Sparse/optional arrays (NLPID)
7. ArcOS augments (namespace-prefixed fields)
8. Conditional feature blocks (BFD, SR)
9. Data + details structure (summary vs. detailed)

Each pattern includes:
- JSON structure example
- Recommended schema
- Key points and rationale
- Common field name conversions

### 5. **execution-checklist.md** (240 lines)
Granular task checklist organized by phase:
- Pre-execution validation
- Stage 1: Schema proposal (analysis → drafting → review → iteration)
- Stage 2: Code generation (pre-check → parser → test → validation)
- Common issues and remediation
- Quality gate confirmation
- Sign-off template

---

## Integration with arcOS Workspace

The skill integrates seamlessly with the arcOS pyATS workspace structure:

**Input sources:**
- User-provided JSON (from `show <command> | display json`)
- Existing parsers in `genieparser/src/genie/libs/parser/arcos/`
- Reference materials in `orchestrator/` and `.claude/`

**Output locations:**
- Proposals: `orchestrator/proposals/pending/parser-<name>-schema.md`
- Parser code: `genieparser/src/genie/libs/parser/arcos/show_<command>.py`
- Tests: `genieparser/src/genie/libs/parser/arcos/tests/test_arcos_<command>.py`
- Test samples: `genieparser/src/genie/libs/parser/arcos/tests/test_samples/<command>.json`

**Reads from (for patterns):**
- `orchestrator/patterns-extracted.md` (actual code patterns from existing parsers)
- `PLAN.md` (full orchestration context)
- `genieparser/src/genie/libs/parser/arcos/utils.py` (utilities)
- `genieparser/src/genie/libs/parser/arcos/constants.py` (constants)

---

## Workflow Guarantee

The skill guarantees:

1. **Schema is reviewed before code generation**
   - Proposal file is created and saved to disk
   - User feedback is incorporated
   - Code is only generated after explicit "approved"

2. **Code follows arcOS patterns exactly**
   - Same imports, class structure, logging as existing parsers
   - Generated code is indistinguishable from hand-written

3. **Tests validate parser correctness**
   - User-provided JSON is saved as golden data
   - Unit test runs against this golden data
   - Parser must pass tests before files are saved

4. **Output is production-ready**
   - All code meets quality standards
   - Tests provide coverage of key parsing logic
   - No placeholder or incomplete code

---

## Session Independence

The skill is designed to work across multiple sessions:

1. **Skill instructions are self-contained** (SKILL.md is the single source of truth)
2. **Reference materials provide context** (templates, patterns, checklists)
3. **Proposals are saved to disk** (audit trail of decisions)
4. **Code generation can be resumed** (if interrupted or restarted)

This means:
- A new Claude session can pick up where a previous one left off
- Proposals are available for review or modification
- No context is lost if a session times out
- Multiple users can collaborate using the same skill

---

## Next Steps for Users

1. **Read SKILL.md** — Complete instructions for all stages
2. **Read README.md** — Quick start guide
3. **Review references/** — Pattern examples and templates
4. **Start with a simple command** — e.g., `show version` to validate the workflow
5. **Iterate** — Use feedback to improve schemas before approving
6. **Generate** — Stage 2 generates code and tests
7. **Integrate** — Add generated parsers to feature tracking and API generation

---

## Skill Maturity

This skill is **complete and production-ready**:

- ✓ Comprehensive instructions covering all scenarios
- ✓ Multiple reference materials (templates, patterns, checklists)
- ✓ Quality gates enforced at every stage
- ✓ Works across sessions (proposals saved, context preserved)
- ✓ Reusable for any arcOS show command
- ✓ Generates code meeting upstream pyATS standards

---

## Skill Performance

Expected time per parser (after first use):

| Stage | Time | Notes |
|-------|------|-------|
| Schema Proposal | 5-10 min | Depends on JSON complexity and user feedback iterations |
| Schema Approval | User-dependent | Usually 1-3 iterations |
| Code Generation | 2-3 min | Automatic after approval |
| Test Validation | <1 min | Runs immediately after generation |
| **Total** | **7-14 min** | Varies based on schema complexity and feedback |

---

## Files Location Reference

**Skill directory:**
```
/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/.claude/skills/arcos-parser-gen/
```

**Start here:**
- Read: `SKILL.md` (full instructions)
- Read: `README.md` (quick start)

**Reference materials:**
- Patterns: `references/schema-patterns.md`
- Templates: `references/parser-template.py`, `references/test-template.py`
- Checklist: `references/execution-checklist.md`
- Proposals: `references/schema-proposal-template.md`

**Related workspace files:**
- Pattern extraction: `orchestrator/patterns-extracted.md`
- Full plan: `PLAN.md`
- Utilities: `genieparser/src/genie/libs/parser/arcos/utils.py`
- Constants: `genieparser/src/genie/libs/parser/arcos/constants.py`
- Example parsers: `genieparser/src/genie/libs/parser/arcos/show_*.py`

---

## Questions?

Refer to:
- **SKILL.md** for workflow and code generation details
- **README.md** for quick reference and examples
- **references/schema-patterns.md** for common schema examples
- **references/execution-checklist.md** for step-by-step task guidance

---

**Skill:** `arcos-parser-gen`
**Version:** 1.0
**Created:** March 3, 2026
**Status:** Complete and production-ready
**Purpose:** Reusable, approval-gated workflow for generating pyATS parsers for arcOS JSON output
