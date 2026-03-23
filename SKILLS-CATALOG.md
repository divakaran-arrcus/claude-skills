# ArcOS pyATS Skills Catalog

A complete guide to all arcOS pyATS automation skills — what exists, how to use them, and how to share them.

**Last updated:** March 6, 2026

---

## What Are Skills?

Skills are reusable Claude instruction sets that encode domain knowledge, coding patterns, and multi-step workflows for the arcOS pyATS project. Each skill lives in its own directory under `.claude/skills/` and contains a `SKILL.md` file with detailed instructions Claude follows when invoked.

### How Skills Work

1. **Claude reads the SKILL.md** at the start of a task
2. **Follows the encoded workflow** (e.g., propose → review → approve → generate)
3. **Uses reference materials** (templates, patterns, examples) bundled in the skill
4. **Enforces conventions** (Convention 1–4 for parsers, pure-API for scripts, etc.)

### How to Use a Skill

**In Claude Code / Cowork:** Simply describe your task and Claude will pick up the relevant skill from the `.claude/skills/` directory. You can also explicitly ask:

```
Use the arcos-parser-gen skill to generate a parser for "show bgp summary | display json"
```

**In a new session:** Claude reads CLAUDE.md which references the skills directory. The skill is automatically loaded when the task matches.

### How to Share Skills

Skills are plain files in the repo. To share:

1. **Git:** The skills live in `arcos_pyats/.claude/skills/`. Push/pull via git like any other code.
2. **Copy the directory:** Each skill is self-contained in its folder. Copy `arcos-parser-gen/` to another workspace.
3. **Export as .skill file:** In Cowork mode, you can zip a skill directory with a `.skill` extension for easy installation by others.

```bash
# Share via git (already in the repo)
cd arcos_pyats/.claude/skills/
git add arcos-parser-gen/
git commit -m "Add parser generation skill v1.4"

# Share as standalone archive
cd arcos_pyats/.claude/skills/
zip -r arcos-parser-gen.skill arcos-parser-gen/
# Recipients can unzip into their own .claude/skills/ directory
```

---

## Skill 1: arcos-parser-gen (EXISTS — v1.4)

**Status:** Built, tested, production-ready

**Location:** `arcos_pyats/.claude/skills/arcos-parser-gen/`

**Purpose:** Generate pyATS Genie parsers for arcOS `show` commands that output OpenConfig JSON. Enforces an approval-gated two-stage workflow (schema proposal → code generation).

### What It Does

- Analyzes JSON output from `show <command> | display json`
- Proposes a MetaParser schema (Stage 1) for human review
- After approval, generates parser class + unit test + golden data (Stage 2)
- Enforces all 4 parser conventions (hyphenated keys, flatten state/config, all Optional, strip prefixes)
- Includes post-generation verification checklist (5 checks)

### Files

```
arcos-parser-gen/
├── SKILL.md                        ← Main instructions (755 lines, v1.4)
├── README.md                       ← Quick start guide
├── IMPLEMENTATION-SUMMARY.md       ← Implementation details
├── INDEX.md                        ← Reference index
└── references/
    ├── parser-template.py          ← Code template
    ├── test-template.py            ← Test template
    ├── schema-proposal-template.md ← Proposal format
    ├── schema-patterns.md          ← Common patterns
    └── execution-checklist.md      ← Step-by-step checklist
```

### How to Invoke

```
# New parser from device output
"Generate a parser for 'show bgp neighbor | display json'. Here's the JSON: [paste]"

# Regenerate existing parser
"Regenerate the show_isis parser with this updated JSON output: [paste]"

# Pre-approved schema
"Use this schema to generate a parser for 'show bfd session': [paste schema]"
```

### Key Features

- Supports ALL arcOS features (ISIS, BGP, BFD, interfaces, routing policy, etc.)
- All 8 parser files (20+ parsers) Convention 1 compliant
- BGP-specific guidance included
- Namespace prefix stripping for all known features
- Automated convention compliance checking

---

## Skill 2: arcos-conf-gen (EXISTS — v1.2)

**Status:** Built, verified against all 5 existing conf objects (2 audit passes)

**Location:** `arcos_pyats/.claude/skills/arcos-conf-gen/`

**Purpose:** Generate Genie configuration objects (`Conf` classes) for arcOS features. These are Python classes that represent device configuration state and can generate CLI commands via `build_config()`.

### What It Does

- Parses a feature specification (attributes, hierarchy, CLI commands)
- Decides hierarchy depth: flat, 2-level, 3-level, or deep nesting
- Proposes class hierarchy with `managedattribute` declarations (Stage 1)
- After approval, generates conf object + `__init__.py` + unit test skeleton (Stage 2)
- Validates against a 14-point checklist (ABC inheritance, imports, signatures, etc.)
- Handles all patterns: simple values, booleans, quoted strings, lists, dicts, child delegation

### Files

```
arcos-conf-gen/
├── SKILL.md                              ← Main instructions (778 lines, v1.2)
├── README.md                             ← Quick start guide + version history
├── IMPLEMENTATION-SUMMARY.md             ← Design decisions & verification history
├── INDEX.md                              ← Reference index with section line numbers
└── references/
    ├── feature-spec-template.md          ← Input format with BFD example
    ├── flat-template.py                  ← Template: single-level conf object
    ├── hierarchical-template.py          ← Template: 2+ level with children
    ├── test-template.py                  ← Unit test skeleton
    ├── init-template.py                  ← Standard __init__.py
    └── patterns-reference.md             ← Quick reference card (patterns, types, checklist)
```

### How to Invoke

```
# From a feature specification
"Generate a conf object for BFD. Here's the feature spec: [paste]"

# From CLI documentation
"Create a conf object for VRRP based on the CLI docs in Command_Line_Interface/VRRP.adoc"

# Explicit invocation
"Use the arcos-conf-gen skill to create a configuration object for BGP"
```

### Key Features

- Approval-gated two-stage workflow (propose → approve → generate)
- Covers all hierarchy depths (flat through 5+ levels)
- Pattern-driven from 5 existing implementations
- Flat and hierarchical code templates included
- 14-point automated validation checklist

### Reference Implementations

| Feature | Depth | Lines | Best For |
|---------|-------|-------|----------|
| ISIS | 3-level | 1417 | Complex multi-level, gold standard |
| Interface | 2-level | 259 | Manual unconfig, subinterface IPs |
| RoutePolicy | Flat | 308 | Helper functions, dict config |
| SegmentRouting | Flat | 282 | Nested dict attributes |
| StaticRouting | 5-level | 287 | Deep cascading delegation |

---

## Skill 3: arcos-api-gen (EXISTS — v1.1)

**Status:** Built, pattern-driven from 6 existing implementations. v1.1 adds batch configure, 5 get patterns, auto `__init__.py`

**Location:** `arcos_pyats/.claude/skills/arcos-api-gen/`

**Purpose:** Generate Genie SDK API functions (configure, get, verify) for arcOS features. These are the Python functions that wrap parsers and provide the pure-API interface for test scripts.

### What It Does

- Parses a feature specification (name, complexity, operations list)
- Proposes function signatures with parameters and return types (Stage 1)
- After approval, generates configure.py, get.py, verify.py, __init__.py, and test skeleton (Stage 2)
- Validates against a 26-point checklist covering all 3 API types
- Handles all complexity tiers: simple (version), moderate (interface), complex (isis)

### Files

```
arcos-api-gen/
├── SKILL.md                              ← Main instructions (1061 lines, v1.0)
├── README.md                             ← Quick start guide
├── INDEX.md                              ← Reference index with section line numbers
└── references/
    ├── api-spec-template.md              ← Input format + BFD example
    ├── configure-template.py             ← Template: configure + unconfigure pairs
    ├── get-template.py                   ← Template: get functions with helpers
    ├── verify-template.py                ← Template: verify with Timeout polling
    ├── init-template.py                  ← Template: __init__.py with exports
    ├── test-template.py                  ← Unit test skeleton
    └── patterns-reference.md             ← Quick reference card (all patterns + checklist)
```

### How to Invoke

```
# From a feature specification
"Generate APIs for BFD. Here's the feature spec: [paste]"

# From CLI documentation
"Create APIs for VRRP based on the CLI docs in Command_Line_Interface/VRRP.adoc"

# Explicit invocation
"Use the arcos-api-gen skill to create APIs for BGP"
```

### Key Features

- Approval-gated two-stage workflow (propose → approve → generate)
- Three API file types in one skill (configure, get, verify)
- Pattern-driven from 6 existing implementations across 5 features
- 26-point automated validation checklist
- Complexity-aware templates (simple through complex)

### Reference Implementations

| Feature | configure.py | get.py | verify.py | Best For |
|---------|-------------|--------|-----------|----------|
| ISIS | 3929 lines, 74 funcs | 739 lines, 15 funcs | 263 lines, 5 funcs | Complex |
| Interface | 85 lines, 2 funcs | 114 lines, 6 funcs | 162 lines, 5 funcs | Moderate |
| StaticRouting | 120 lines, 2 funcs | — | — | Simple configure |
| RoutePolicy | — | 238 lines, 13 funcs | — | Get-heavy |
| Version | — | 71 lines, 2 funcs | 35 lines, 1 func | Simple get+verify |

---

## Skill 4: arcos-testplan-gen (EXISTS — v1.0)

**Status:** Built, production-ready

**Location:** `arcos_pyats/.claude/skills/arcos-testplan-gen/`

**Purpose:** Generate structured markdown test plans that serve as the specification for pyATS AEtest test scripts. Each test plan maps 1:1 to a single test script.

### What It Does

- Generates structured markdown test plans from user descriptions or rough outlines
- Enforces all 9 test case dimensions (ID, Title, Devices, Preconditions, Steps, Expected Results, Cleanup, APIs Used, Test Class)
- Validates state restoration (every stateful test has cleanup)
- Validates pure API compliance (no device.configure/execute/parse)
- Separates expected values into reusable tables
- Defines timer constants once, referenced by name
- Discovers available SDK APIs before proposing test cases
- Supports feature tests (single feature) and solution tests (multi-feature)

### Files

```
arcos-testplan-gen/
└── skill.md                              ← Main instructions (574 lines, v1.0)
```

### How to Invoke

```
# From a feature description
"Create a test plan for ISIS sanity testing on the 6-node topology.
Cover adjacency validation, route learning, ECMP, link failure, and route leaking."

# From a rough outline
"Here's my rough test plan for BFD: [paste outline]"

# Explicit invocation
"Use the arcos-testplan-gen skill to create a test plan for BGP"
```

### Key Features

- Approval-gated two-stage workflow (propose → approve → save)
- Two plan types: Feature (single feature) and Solution (multi-feature)
- 23 validation rules in 4 categories (Completeness, Consistency, State Restoration, Pure API)
- Patterns extracted from gold standard (test_isis_sanity.py)
- try/finally cleanup pattern for stateful tests
- Helper function specifications (wait_with_log, compare_values, etc.)
- API prerequisites tracking (EXISTS vs NEEDED)

### Reference Implementations

| Script | Type | Feature(s) | Topology | Test Classes | Best For |
|--------|------|-----------|----------|-------------|----------|
| test_isis_sanity.py | Feature | ISIS, Interface, StaticRouting | 6-node L1/L2 | 3 classes, 12+ tests | Gold standard |

---

## Skill 5: arcos-script-gen (EXISTS — v1.0)

**Status:** Built, production-ready

**Location:** `arcos_pyats/.claude/skills/arcos-script-gen/`

**Purpose:** Generate pyATS AEtest test scripts from approved test plans. Translates test plan dimensions into pure-API Python code with proper state restoration.

### What It Does

- Reads an approved test plan from `orchestrator/test_plans/<feature>/`
- Discovers available APIs by scanning the arcOS SDK
- Translates all 9 test case dimensions into AEtest code
- Generates complete Python scripts following gold standard patterns
- Enforces pure API compliance (zero device.configure/execute/parse)
- Generates try/finally cleanup for all stateful tests
- Generates helpers (wait_with_log, log_test_result, compare_values)
- Validates 28 checklist items before writing

### Files

```
arcos-script-gen/
└── skill.md                              ← Main instructions (v1.0)
```

### How to Invoke

```
# From an approved test plan
"Generate a test script from the approved plan at orchestrator/test_plans/isis/test_isis_sanity.md"

# Explicit invocation
"Use the arcos-script-gen skill to generate a script for the BFD sanity test plan"
```

### Key Features

- Approval-gated workflow (analyze → present plan → approve → generate)
- Plan-driven 1:1 mapping (one plan → one script)
- Complete translation rules (plan elements → Python code)
- Pattern library with 6 code patterns (read-only test, stateful test, multi-device iteration, etc.)
- 28-point validation checklist
- Pure API compliance enforcement

### Reference Implementations

| Script | Type | Feature(s) | Lines | Test Classes | Best For |
|--------|------|-----------|-------|-------------|----------|
| test_isis_sanity.py | Feature | ISIS, Interface, StaticRouting | 1471 | 3 classes, 12+ tests | Gold standard |

---

## Skill 6: arcos-json-collector (EXISTS — v2.0)

**Status:** Built, ready for use

**Location:** `arcos_pyats/.claude/skills/arcos-json-collector/`

**Purpose:** Single unified collection script driven by YAML command config files. Collects `| display json | nomore` outputs from ArcOS lab devices for parser development.

### What It Does

- Single script (`orchestrator/collect_outputs.py`) reads YAML command configs
- Connects to one or all ArcOS devices via pyATS testbed
- Executes commands with `| display json | nomore` suffix
- Validates JSON output, saves `.raw.txt` for invalid outputs
- Creates INDEX.md per feature/device with collection status
- Supports filtering by `--commands` (IDs) or `--feature` (name)
- Output layout: `cli_outputs/{feature}/{device_name}/`

### Files

```
arcos-json-collector/
└── SKILL.md                              ← Main instructions (v2.0)

orchestrator/
├── collect_outputs.py                    ← Single unified collection script
└── cli_commands/
    ├── rib_commands.yaml                 ← RIB: 8 commands (R1–R8)
    └── fib_commands.yaml                 ← FIB: 12 commands (F1–F12)
```

### How to Use

```bash
cd arcos_pyats_workspace

# Collect all RIB outputs from default device
python orchestrator/collect_outputs.py \
    --testbed arcos_pyats_examples/testbed.yaml \
    --config orchestrator/cli_commands/rib_commands.yaml

# Collect from a specific device
python orchestrator/collect_outputs.py \
    --testbed arcos_pyats_examples/testbed.yaml \
    --config orchestrator/cli_commands/fib_commands.yaml \
    --device rtr2

# Collect from all devices
python orchestrator/collect_outputs.py \
    --testbed arcos_pyats_examples/testbed.yaml \
    --config orchestrator/cli_commands/rib_commands.yaml \
    --all-devices

# Collect specific commands only
python orchestrator/collect_outputs.py \
    --testbed arcos_pyats_examples/testbed.yaml \
    --config orchestrator/cli_commands/rib_commands.yaml \
    --commands R1,R3

# Multiple config files + feature filter
python orchestrator/collect_outputs.py \
    --testbed arcos_pyats_examples/testbed.yaml \
    --config orchestrator/cli_commands/rib_commands.yaml \
             orchestrator/cli_commands/fib_commands.yaml \
    --feature rib
```

---

## Skill 7: arcos-feature-discovery (PLANNED)

**Status:** Not yet built

**Purpose:** Brainstorm feature requirements — identify what parsers, APIs, conf objects, and tests are needed for a new feature.

---

## Skill 8: arcos-status (PLANNED)

**Status:** Not yet built

**Purpose:** Report project progress and coverage across all features.

---

## Build Priority

| Priority | Skill | Rationale |
|---|---|---|
| DONE | arcos-parser-gen | Foundation — parsers come first |
| DONE | arcos-conf-gen | Config objects needed for pure-API test scripts |
| DONE | arcos-api-gen | APIs wrap parsers + conf objects |
| DONE | arcos-json-collector | Collects JSON samples from lab devices |
| DONE | arcos-testplan-gen | Plans guide script generation |
| DONE | arcos-script-gen | Test scripts consume APIs |
| 7+ | Others | Supporting utilities |

---

*Part of the ArcOS pyATS Orchestrator System*
