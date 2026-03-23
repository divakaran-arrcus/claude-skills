# ArcOS Parser Generation Execution Checklist

Use this checklist when executing the arcos-parser-gen skill. Copy it into your session and work through each stage.

**Version:** 2.0 — 2026-03-09. Updated with RIB lessons learned (Convention 1 fix, cli_command safety, Or(str,int), registration steps).

## Pre-Execution: Input Validation

- [ ] JSON input is well-formed (valid JSON, not empty)
- [ ] JSON contains the complete show command output
- [ ] User has confirmed the source device and arcOS version
- [ ] Command name is clear and documented (e.g., "show isis neighbors")
- [ ] Determine hierarchy type: protocol-based (ISIS, BGP) or non-protocol (RIB, FIB)

## Stage 1: Schema Proposal

### Analysis Phase

- [ ] Load and parse the provided JSON
- [ ] Identify the top-level "data" namespace
- [ ] Map all OpenConfig namespace prefixes (e.g., "openconfig-interfaces:interfaces", "arcos-openconfig-isis-augments")
- [ ] Identify the main data containers (lists vs. dicts)
- [ ] List all field names and their types (str, int, bool, list, dict)
- [ ] Note which fields are always present vs. sometimes present (for Optional)
- [ ] Identify dynamic keys that use Any() (interface names, system IDs, etc.)

### Schema Drafting Phase

- [ ] KEEP hyphens in ALL field names from JSON (Convention 1 — `hold-time` stays `hold-time`)
- [ ] Mark ALL fields as Optional() (no exceptions — this is mandatory)
- [ ] Identify and remove ALL `state`/`config` wrappers (flatten inner fields up)
- [ ] Identify ALL namespace-prefixed keys and strip the prefix (both `arcos-*:` and `openconfig-*:`)
- [ ] Identify ALL namespace-prefixed values and document the value cleaning rules
- [ ] Identify fields that could be str OR int on live devices → use `Or(str, int)` (e.g., next-hop, pathid, nhid)
- [ ] Choose correct hierarchy: protocol-based (`_get_protocol_data`) or non-protocol (direct NI navigation)
- [ ] Draft the complete schema dict in Python syntax
- [ ] VALIDATE: Hyphens KEPT in field names, zero `state`/`config` keys, zero non-Optional fields, Or() where needed

### Proposal Creation Phase

- [ ] Create file at `orchestrator/proposals/pending/parser-<command-slug>-schema.md`
- [ ] Fill in all template sections:
  - [ ] Executive Summary
  - [ ] JSON Structure Overview (with example from the actual JSON)
  - [ ] Proposed Schema (formatted as Python code block)
  - [ ] Rationale for Key Decisions (explain each decision)
  - [ ] Example Output (show what the parser will produce)
  - [ ] Schema Validation checklist
- [ ] Include a link to or reference the JSON sample file
- [ ] Save the proposal to disk

### Review & Iteration Phase

- [ ] Present the proposal to the user
- [ ] Ask: "Please review the schema. Any changes to field names, types, or structure?"
- [ ] Wait for user feedback
- [ ] For each piece of feedback:
  - [ ] Update the proposal file
  - [ ] Re-present the updated proposal
  - [ ] Confirm "Does this look right?"
- [ ] Repeat until user says "approved"

**CRITICAL:** Do not proceed to Stage 2 until the user explicitly says "approved" or confirms the schema is ready.

---

## Stage 2: Code Generation (ONLY after approval)

### Pre-Generation Checklist

- [ ] Schema is approved and locked in `orchestrator/proposals/pending/`
- [ ] JSON sample is available and accessible
- [ ] Reference parsers are accessible for pattern copying
- [ ] Target directories exist:
  - [ ] `genieparser/src/genie/libs/parser/arcos/`
  - [ ] `genieparser/src/genie/libs/parser/arcos/tests/`
  - [ ] `genieparser/src/genie/libs/parser/arcos/tests/test_samples/`

### Parser Code Generation Phase

- [ ] Copy imports from reference parser (utils, constants, MetaParser, **Or**)
- [ ] Define helper functions if needed (e.g., `_get_protocol_data` or direct NI navigation)
- [ ] Create <CommandName>Schema class:
  - [ ] Inherit from MetaParser
  - [ ] Copy approved schema dict from proposal
  - [ ] Add docstring describing the parser
  - [ ] Verify all fields have `Optional()`, hyphens kept, `Or(str, int)` where needed
- [ ] Create <CommandName> parser class:
  - [ ] Inherit from <CommandName>Schema
  - [ ] Set cli_command — **CRITICAL: every {variable} MUST match a cli() parameter name**
  - [ ] For multi-variant commands: enumerate ALL variants explicitly (no computed variables)
  - [ ] Implement cli() method with signature matching cli_command variables
  - [ ] If output is None, construct command and call device.execute()
  - [ ] Call load_json_robust() to parse JSON
  - [ ] Navigate OpenConfig JSON structure to extract data
  - [ ] Keep hyphens in output keys (Convention 1): `result["hold-time"] = ...`
  - [ ] Strip namespace prefixes from both keys AND values using `_strip_ns()`
  - [ ] Populate ret_dict following the approved schema
  - [ ] Add error handling (try/except for JSON decode errors)
  - [ ] Add logging (logger.debug calls)
  - [ ] Include docstrings with examples
- [ ] **cli_command safety check**: grep for `{` in cli_command, verify each variable name exists as a `cli()` parameter
- [ ] Review generated code for style and correctness
- [ ] Save to `genieparser/src/genie/libs/parser/arcos/show_<command>.py`

### Test Code Generation Phase

- [ ] Save the JSON sample to `genieparser/src/genie/libs/parser/arcos/tests/test_samples/<command>.json`
- [ ] Create test file `test_arcos_<command>.py`:
  - [ ] Import Show<CommandName> and test utilities
  - [ ] Create pytestmark to skip if test_samples doesn't exist
  - [ ] Add test_show_<command>_basic_structure() test
  - [ ] Add test_show_<command>_content_validation() test
  - [ ] Add assertions for key fields parsed correctly
  - [ ] Add assertions for expected data types
- [ ] Review test code for completeness
- [ ] Save to `genieparser/src/genie/libs/parser/arcos/tests/test_arcos_<command>.py`

### Test Execution Phase

- [ ] Run pytest on the generated test
  - [ ] Command: `pytest genieparser/src/genie/libs/parser/arcos/tests/test_arcos_<command>.py -v`
- [ ] Verify all tests pass
- [ ] If tests fail:
  - [ ] Review the failure message
  - [ ] Debug the parser code
  - [ ] Fix the issue
  - [ ] Re-run tests
  - [ ] Repeat until all pass
- [ ] Verify test coverage includes:
  - [ ] Top-level structure assertions
  - [ ] Data type assertions for key fields
  - [ ] Optional field handling

### Finalization Phase

- [ ] Code review checklist:
  - [ ] No regex anywhere (JSON only)
  - [ ] No device.configure() calls
  - [ ] Proper logging with logger.debug()
  - [ ] Docstrings on classes and key methods
  - [ ] Type hints (TypeAny, Dict, Optional, TypeOptional)
  - [ ] Error handling for JSON decode errors
  - [ ] Follow PEP 8 style (as seen in reference parsers)
  - [ ] Imports are in correct order
- [ ] Convention compliance checklist (MANDATORY):
  - [ ] ALL schema fields are Optional() (zero required fields)
  - [ ] ALL field names KEEP hyphens from JSON (Convention 1 — zero underscores in structural keys)
  - [ ] No `state` or `config` keys in output schema (flattened)
  - [ ] All namespace prefixes stripped from output keys
  - [ ] All namespace prefixes stripped from output values
  - [ ] `Or(str, int)` used for ambiguous-type fields (next-hop, pathid, nhid, etc.)
  - [ ] Every `{variable}` in cli_command matches a `cli()` parameter name
  - [ ] Compare schema with existing parsers (show_isis.py, show_rib.py) for consistency
- [ ] Registration checklist:
  - [ ] Parser class imported in `__init__.py`
  - [ ] `__init__.py` has `from genie import abstract; abstract.declare_token(os='arcos')`
  - [ ] `make json` run to regenerate `parsers.json` (needs sdk_generator symlink)
- [ ] File location checklist:
  - [ ] Parser saved to correct directory
  - [ ] Test saved to correct directory
  - [ ] JSON sample saved to test_samples/
  - [ ] All three files exist and are readable

### Reporting Phase

- [ ] Report success to user with:
  - [ ] Parser file location (absolute path)
  - [ ] Test file location (absolute path)
  - [ ] Test result (all passed)
  - [ ] Command to run the parser
  - [ ] Command to run the tests
- [ ] Suggest next steps:
  - [ ] Parser is ready for use in API generation
  - [ ] Can be referenced in test plans
  - [ ] Should be added to feature task tracker

---

## Common Issues and Remediation

### Issue: JSON doesn't parse

**Solution:**
1. Check if JSON is well-formed (use a JSON validator)
2. Check if there's trailing output after the JSON (use load_json_robust handles this)
3. Ask user to re-run the show command on a device

### Issue: Schema doesn't match JSON structure

**Solution:**
1. Re-analyze the JSON structure
2. Create a revised schema proposal
3. Ask user for re-approval
4. Do not generate code until schema is fixed

### Issue: Parser test fails

**Solution:**
1. Print the actual output from the parser
2. Compare with the approved schema
3. Debug the JSON extraction logic
4. Fix the cli() method
5. Re-run tests until passing

### Issue: Field type mismatch

**Solution:**
1. Check the actual type in the JSON (e.g., is it a string or int?)
2. **IMPORTANT:** JSON samples may show strings, but live devices return integers for the same field
3. Use `Or(str, int)` for fields like `next-hop`, `pathid`, `nhid` that could be either type
4. Update the schema and re-run tests

### Issue: TypeError — unexpected keyword argument in cli()

**Root Cause:** A `{variable}` in `cli_command` doesn't match any `cli()` parameter name. Genie's metaclass framework passes all `cli_command` variables as kwargs to `cli()`.

**Solution:**
1. Check every `{variable}` in cli_command — each MUST be a parameter in `cli()`
2. For computed values (like AF token), enumerate all command variants instead:
   ```python
   # WRONG: cli_command = "show rib {af_token} {af_entries_key}"
   # RIGHT: enumerate all variants
   cli_command = [
       "show network-instance {network_instance} rib IPV4 ipv4-entries",
       "show network-instance {network_instance} rib IPV6 ipv6-entries",
   ]
   ```
3. Use internal logic in `cli()` to compute the actual command

### Issue: Parser not found by `device.parse()`

**Root Cause:** Parser not registered in `__init__.py` or `parsers.json` not regenerated.

**Solution:**
1. Add `from .show_<feature> import Show<Class>` to `__init__.py`
2. Ensure `__init__.py` has `from genie import abstract; abstract.declare_token(os='arcos')`
3. Run `make json` to regenerate `parsers.json`
4. If `make json` fails with FileNotFoundError, create `sdk_generator` symlink:
   ```bash
   ln -s <actual_sdk_generator_path> genieparser/src/genie/libs/parser/arcos/tests/sdk_generator
   ```

### Issue: Non-protocol hierarchy parser fails with empty data

**Root Cause:** Using `_get_protocol_data()` for a feature that isn't under `protocols → protocol` (e.g., RIB, FIB).

**Solution:**
1. RIB, FIB, and similar features have their own containers directly under network-instance
2. Navigate directly: `network-instance[] → arcos-rib:rib[]` (no protocol wrapper)
3. Use the non-protocol navigation pattern from parser-template.py Option B

---

## Quality Gate: Before Marking Complete

Do NOT mark the skill execution complete until:

- [ ] Schema proposal has been reviewed and approved by user
- [ ] All generated code has been reviewed for correctness
- [ ] All unit tests pass
- [ ] No errors in parser execution
- [ ] Files are saved to correct locations
- [ ] User acknowledges completion

---

## Sign-off

**Parser Name:** show_<command>
**Command:** show <COMMAND> | display json
**Schema Approved:** [YES/NO] Date: YYYY-MM-DD
**Code Generated:** [YES/NO] Date: YYYY-MM-DD
**Tests Passing:** [YES/NO] Date: YYYY-MM-DD
**Ready for Use:** [YES/NO] Date: YYYY-MM-DD

---

*Use this checklist to ensure consistency and completeness in all parser generation tasks.*
