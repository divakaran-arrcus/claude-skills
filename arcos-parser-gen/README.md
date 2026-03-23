# ArcOS Parser Generator Skill

A reusable Claude skill for generating pyATS Genie parsers for arcOS that parse OpenConfig JSON output.

## Quick Start

1. **Trigger the skill:** Ask Claude to generate a parser
   ```
   I need a parser for "show isis neighbors | display json"
   Here's the JSON output: [paste JSON]
   ```

2. **Review Stage 1:** Claude proposes a schema in `orchestrator/proposals/pending/`
   - Review the schema structure
   - Provide feedback on field names, types, hierarchy
   - Say "approved" when ready

3. **Code Generation (Stage 2):** After approval, Claude generates:
   - Parser class in `genieparser/src/genie/libs/parser/arcos/show_<command>.py`
   - Unit test in `genieparser/src/genie/libs/parser/arcos/tests/test_arcos_<command>.py`
   - Sample JSON data in `test_samples/`

## Files in This Skill

```
arcos-parser-gen/
├── SKILL.md                           ← Main skill instructions (READ THIS FIRST)
├── README.md                          ← This file
└── references/                        ← Reference materials
    ├── parser-template.py             ← Code template for parsers
    ├── test-template.py               ← Code template for tests
    ├── schema-proposal-template.md    ← Markdown template for proposals
    ├── schema-patterns.md             ← Common schema patterns
    └── execution-checklist.md         ← Step-by-step checklist
```

## When to Use This Skill

Use this skill when you need to:
- Generate a new pyATS parser for an arcOS show command
- Regenerate an existing parser with updated JSON output
- Create a parser for a previously unsupported arcOS command

**Do NOT use for:**
- Parsing raw CLI text (arcOS parsers are JSON-only)
- Commands that don't support `| display json`
- Configuration commands (only for `show` commands)

## Key Principles

- **JSON-only:** All arcOS parsers parse OpenConfig JSON, never regex
- **Schema-first:** Proposal and approval of the schema happens before any code
- **OpenConfig-aligned:** Field names follow OpenConfig conventions
- **Quality gates:** Human review at every stage

## Workflow

```
Input (JSON + command)
         ↓
    STAGE 1: Schema Proposal
    - Analyze JSON structure
    - Propose schema dict
    - Save to orchestrator/proposals/pending/
    - User reviews and approves
         ↓ (APPROVED)
    STAGE 2: Code Generation
    - Generate parser class
    - Generate unit test
    - Validate tests pass
    - Save to genieparser/
         ↓
    Output (working parser + test)
```

## Key Files to Reference

When executing this skill, you'll reference:

1. **Patterns document** (read first for patterns):
   `/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/orchestrator/patterns-extracted.md`

2. **Existing parsers** (use as templates):
   - `genieparser/src/genie/libs/parser/arcos/show_isis.py` — Complex ISIS parser
   - `genieparser/src/genie/libs/parser/arcos/show_version.py` — Simple flat parser
   - `genieparser/src/genie/libs/parser/arcos/show_interface.py` — Interface parser

3. **Utilities:**
   - `genieparser/src/genie/libs/parser/arcos/utils.py` — Use `load_json_robust()`
   - `genieparser/src/genie/libs/parser/arcos/constants.py` — OpenConfig namespace constants

4. **Tests** (use as examples):
   - `genieparser/src/genie/libs/parser/arcos/tests/test_arcos_show_version.py`
   - `genieparser/src/genie/libs/parser/arcos/tests/test_arcos_isis.py`

## Example Invocation

### Example 1: New Parser

**User:**
```
Generate a parser for "show bgp summary | display json"

Here's the JSON output:
{
  "data": {
    "openconfig-bgp:bgp": {
      "global": {
        "state": {
          "as": 65000,
          "router-id": "10.0.0.1"
        }
      }
    }
  }
}
```

**Claude (Stage 1):**
1. Analyzes the JSON
2. Creates proposal at `orchestrator/proposals/pending/parser-bgp-summary-schema.md`
3. Proposes schema:
   ```python
   schema = {
       "bgp": {
           "global": {
               "as": int,
               "router-id": str,
           }
       }
   }
   ```
4. Asks for review

**User:**
```
Looks good, approved!
```

**Claude (Stage 2):**
1. Generates parser class `show_bgp_summary.py`
2. Generates test `test_arcos_bgp_summary.py`
3. Saves JSON sample to `test_samples/bgp_summary.json`
4. Runs test (passes)
5. Reports success with file locations

### Example 2: Pre-Approved Schema

**User:**
```
Use this approved schema to generate a parser:

schema = {
    "protocol": {
        Any(): {
            "neighbors": {
                Any(): {
                    "state": str,
                    Optional("uptime"): int,
                }
            }
        }
    }
}

Command: "show ospf summary | display json"
JSON output: [paste]
```

**Claude:**
Skips Stage 1, goes straight to Stage 2 code generation.

## Schema Proposal Format

When Claude proposes a schema, it will be saved as a markdown file with:
- Executive Summary (what the parser does)
- JSON Structure Overview (anatomy of the input)
- Proposed Schema (Python dict with rationale)
- Example Output (what the parser produces)
- Feedback Section (for your comments)

Review the proposal and provide feedback on:
- Field names (match OpenConfig conventions?)
- Field types (correct?)
- Hierarchy (logical and navigable?)
- Optional vs. Required (correct?)

## Code Generation Quality

Generated parsers include:
- ✓ Proper imports (MetaParser, utils, constants)
- ✓ Type hints (TypeAny, Dict, Optional)
- ✓ Docstrings (classes and key methods)
- ✓ Logging (logger.debug calls)
- ✓ Error handling (try/except for JSON decode)
- ✓ JSON parsing using `load_json_robust()`
- ✓ Unit tests with golden data
- ✓ Test assertions for key fields

Generated code follows existing arcOS parser patterns exactly.

## Common Tasks

### Task 1: Generate a parser from device output
1. Run the show command on your arcOS device
2. Capture the JSON output (with `| display json`)
3. Provide the JSON and command name to Claude
4. Review the proposed schema
5. Approve to generate code

### Task 2: Regenerate a parser with updated JSON
1. Re-run the show command on a device (possibly newer version)
2. Provide the new JSON output
3. Claude proposes updated schema (if needed)
4. Review and approve
5. New parser code is generated

### Task 3: Use a schema from another OS
1. Provide reference parser from IOS-XR or IOS-XE
2. Provide arcOS JSON output for the same command
3. Claude adapts the schema to arcOS structure
4. Review and approve the adapted schema
5. Generate arcOS parser

## After Generation

Once a parser is generated:
1. It's ready to use in pyATS scripts
2. It can be used by the API generation skill (arcos-api-gen)
3. It can be referenced in test plans (arcos-testplan-gen)
4. Add it to the feature task tracker: `orchestrator/tasks/<feature>/feature-plan.yaml`

## Troubleshooting

**Problem:** "JSON doesn't parse"
- Verify the JSON is valid (use a JSON validator)
- Ensure you're pasting the complete output from the show command
- Try running the show command again on a device

**Problem:** "Schema looks wrong"
- You can iterate! Provide feedback on the proposed schema
- Claude will revise and re-propose
- Keep iterating until you're happy with it
- Don't approve until the schema is right

**Problem:** "Test fails after code generation"
- Claude will debug and fix the parser code
- Tests will run again
- No code is saved until all tests pass

**Problem:** "I want a different field name"
- During Stage 1 (schema proposal), you can request any field names
- Provide the feedback during review
- Claude updates the proposal
- Approve the revised schema
- Code generation will use your preferred names

## Next Steps

Read the main skill instructions:
```
/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/.claude/skills/arcos-parser-gen/SKILL.md
```

For reference materials, see:
```
/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/.claude/skills/arcos-parser-gen/references/
```

For the broader orchestration context, read:
```
/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/PLAN.md
```

---

**Version:** 1.0 (March 3, 2026)
**Part of:** ArcOS pyATS Orchestrator System
