# ArcOS Parser Generator Skill — Complete File Index

**Skill Name:** `arcos-parser-gen`
**Created:** March 3, 2026
**Location:** `/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/.claude/skills/arcos-parser-gen/`
**Total Size:** ~73 KB across 8 files

---

## File Directory

### Core Skill Files

#### 1. **SKILL.md** (16 KB) — PRIMARY INSTRUCTIONS
The main skill file that Claude reads and follows. Contains:
- Key principles (JSON-only, approval-gated, OpenConfig-aligned)
- Complete workflow overview (Stage 1 and Stage 2)
- Schema proposal process with iteration
- Code generation patterns and templates
- Schema design guidelines
- Error handling
- Quality standards
- Reference to external files

**START HERE** if you need to understand the complete workflow.

#### 2. **README.md** (8.1 KB) — QUICK START GUIDE
Quick reference guide for users of the skill. Contains:
- Quick start (3 steps)
- When to use the skill
- Key principles summary
- Workflow diagram
- Key reference files
- Example invocations (3 scenarios)
- Common tasks
- After-generation next steps
- Troubleshooting

**Read this** for fast ramp-up and quick answers.

#### 3. **IMPLEMENTATION-SUMMARY.md** (17 KB) — WHAT WAS BUILT
Comprehensive overview of what was built and why. Contains:
- Skill structure and organization
- What the skill does (2-stage workflow)
- Key design decisions (5 major decisions explained)
- How to use the skill (quick and detailed)
- Schema proposal output example
- Generated parser code example
- Generated unit test example
- Quality standards enforced
- Reference materials description
- Workflow guarantees
- Session independence
- Skill maturity assessment
- File location reference

**Read this** to understand the skill design and what it delivers.

---

### Reference Materials (in `references/` subdirectory)

#### 4. **parser-template.py** (4.8 KB) — CODE TEMPLATE
Boilerplate Python code for parser classes. Contains:
- Complete import block with comments
- Helper function template (e.g., `extract_<feature>_data()`)
- Schema class definition
- Parser class implementation
- `cli()` method skeleton with JSON parsing
- Error handling structure
- Inline comments explaining each section

**Use this** as the starting point when generating parser code.

#### 5. **test-template.py** (3.5 KB) — TEST CODE TEMPLATE
Boilerplate Python code for unit tests. Contains:
- Imports and setup
- Test sample directory configuration
- pytest marks and skips
- Class-based test patterns (with fixtures)
- Function-based test patterns (standalone)
- Test case templates
- Assertion examples
- Docstring templates

**Use this** as the starting point when generating test code.

#### 6. **schema-proposal-template.md** (5.1 KB) — PROPOSAL MARKDOWN TEMPLATE
Markdown template for schema proposals. Contains:
- YAML frontmatter (proposal ID, date, status)
- Executive Summary section
- JSON Structure Overview with example JSON
- Proposed Schema section (Python code block)
- Rationale for Key Decisions (explanation section)
- Example Output (sample parsed data)
- Schema Validation checklist
- Feedback Section (for review comments)
- Approval section (with sign-off)
- Related Files section

**Use this** when creating schema proposals to save in `orchestrator/proposals/pending/`.

#### 7. **schema-patterns.md** (11 KB) — REUSABLE SCHEMA PATTERNS
Nine documented schema patterns with real examples. Contains:
1. Simple flat output (e.g., show version)
2. Network instance + protocol hierarchy (e.g., ISIS, BGP)
3. Interface with sub-resources (e.g., levels, adjacencies)
4. Statistics and counters (packet counts)
5. Multi-type fields using Or() (uptime as int or string)
6. Sparse/optional arrays (NLPID list)
7. ArcOS augments (namespace-prefixed fields)
8. Conditional feature blocks (BFD, SR)
9. Data + details structure (summary vs. detailed)

Each pattern includes:
- JSON structure example
- Recommended schema dict
- Key points and rationale
- Field name conversion guidelines

Bonus:
- Common field name conversions table
- How to read a complex OpenConfig JSON

**Read this** when designing schemas to understand common patterns and avoid reinventing.

#### 8. **execution-checklist.md** (7.6 KB) — TASK CHECKLIST
Granular step-by-step checklist for executing the skill. Contains:
- Pre-execution validation (input checks)
- Stage 1: Schema Proposal (analysis → draft → review → iterate)
- Stage 2: Code Generation (pre-check → parser → test → validate)
- Common issues and remediation
- Quality gate checklist
- Sign-off template

**Use this** to track progress when executing the skill and ensure nothing is missed.

---

## How to Use These Files

### For First-Time Users

1. **Read:** `README.md` (5 min) — Understand what the skill does
2. **Read:** `SKILL.md` sections 1-3 (15 min) — Learn the workflow
3. **Reference:** `schema-patterns.md` (as needed) — Find pattern examples

### For Executing the Skill

1. **Start:** Follow instructions in `SKILL.md`
2. **Reference:** Use templates:
   - `schema-proposal-template.md` when creating a proposal
   - `schema-patterns.md` when drafting a schema
   - `parser-template.py` when generating parser code
   - `test-template.py` when generating test code
3. **Track:** Use `execution-checklist.md` to stay on track

### For Troubleshooting

1. Check "Common Issues" in `execution-checklist.md`
2. Refer to "Error Handling" section in `SKILL.md`
3. Review relevant pattern in `schema-patterns.md`

### For Understanding the Skill Design

1. Read: `IMPLEMENTATION-SUMMARY.md` (full design document)
2. Understand: Key Design Decisions (5 major decisions explained)
3. Reference: Skill Structure section (file organization)

---

## File Dependencies and Load Order

```
SKILL.md (primary)
    ├── references/parser-template.py (for code generation)
    ├── references/test-template.py (for test generation)
    ├── references/schema-proposal-template.md (for proposals)
    ├── references/schema-patterns.md (for schema design)
    └── references/execution-checklist.md (for tracking)

README.md (secondary - quick start)

IMPLEMENTATION-SUMMARY.md (reference only - design doc)

INDEX.md (this file - navigation)
```

---

## Quick Reference: When to Read Which File

| Goal | Read This |
|------|-----------|
| Get started quickly | README.md |
| Execute the skill end-to-end | SKILL.md |
| Track tasks and stay on track | execution-checklist.md |
| Find schema examples | schema-patterns.md |
| Generate parser code | parser-template.py + SKILL.md |
| Generate unit tests | test-template.py + SKILL.md |
| Create a schema proposal | schema-proposal-template.md + SKILL.md |
| Understand the design | IMPLEMENTATION-SUMMARY.md |
| Understand file organization | INDEX.md (this file) |

---

## Content Summary by Topic

### Workflow & Process
- **SKILL.md** — Complete multi-stage workflow
- **README.md** — Quick start and overview
- **execution-checklist.md** — Task-by-task breakdown

### Code Patterns
- **parser-template.py** — Parser class template
- **test-template.py** — Unit test template
- **SKILL.md** sections on code generation — Implementation details

### Schema Design
- **schema-patterns.md** — 9 reusable patterns
- **schema-proposal-template.md** — Proposal format
- **SKILL.md** sections on schema design — Guidelines and principles

### Quality & Standards
- **SKILL.md** — Quality standards section
- **execution-checklist.md** — Quality gate checklist
- **IMPLEMENTATION-SUMMARY.md** — Quality standards enforced

---

## Total Content Stats

```
Total files: 8
Total size: ~73 KB

By category:
- Core instructions: SKILL.md (16 KB), README.md (8.1 KB)
- Implementation guide: IMPLEMENTATION-SUMMARY.md (17 KB)
- Templates: parser-template.py (4.8 KB), test-template.py (3.5 KB)
- Reference materials: schema-patterns.md (11 KB), schema-proposal-template.md (5.1 KB)
- Process guides: execution-checklist.md (7.6 KB)
- Index: INDEX.md (this file)

By purpose:
- Instructions: ~40 KB (SKILL.md, README.md, execution-checklist.md)
- Templates: ~13 KB (parser, test, proposal templates)
- Reference: ~28 KB (patterns, design doc, implementation guide)
```

---

## Key Concepts Explained in Each File

### Approval-Gated Workflow
- **Primary explanation:** SKILL.md "Core Principle: Approval-Gated Workflow"
- **Visual diagram:** README.md Workflow section
- **Task tracking:** execution-checklist.md Stage 1 & Stage 2
- **Design rationale:** IMPLEMENTATION-SUMMARY.md "Key Design Decisions"

### JSON-Only Parsing
- **Core principle:** SKILL.md "Key Principles" section
- **Implementation:** SKILL.md "JSON Parsing Pattern" section
- **Design rationale:** IMPLEMENTATION-SUMMARY.md "JSON-Only Parsing"

### Schema Design
- **Guidelines:** SKILL.md "Schema Design Guidelines"
- **Patterns:** schema-patterns.md (9 examples with rationale)
- **Proposal format:** schema-proposal-template.md
- **How to read JSON:** schema-patterns.md "How to Read Complex OpenConfig JSON"

### Code Generation
- **Full process:** SKILL.md "Stage 2: Code Generation"
- **Components:** SKILL.md "Key Components" subsection
- **Templates:** parser-template.py, test-template.py
- **Quality:** SKILL.md "Quality Standards" section

### Testing & Validation
- **Test patterns:** test-template.py
- **Validation process:** SKILL.md "Test Validation" section
- **Checklist:** execution-checklist.md "Test Execution Phase"

---

## Navigation Tips

**If you're new to Claude Code and skills:**
1. Start with `README.md`
2. Read `SKILL.md` completely
3. Review `execution-checklist.md`
4. Bookmark `schema-patterns.md` for reference

**If you're familiar with Claude Code but new to arcOS:**
1. Skim `README.md`
2. Review `IMPLEMENTATION-SUMMARY.md` for context
3. Read `SKILL.md` sections 1-3 (Principles, Workflow, Schema Proposal)
4. Reference templates and patterns as needed

**If you're returning to this skill after time away:**
1. Read `INDEX.md` (this file) for orientation
2. Jump to relevant sections in `SKILL.md` or `README.md`
3. Use `execution-checklist.md` to pick up where you left off

---

## Cross-References

Useful external files referenced by the skill:

**Workspace context:**
- `/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/PLAN.md` — Full orchestrator context
- `/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/orchestrator/patterns-extracted.md` — Actual code patterns from existing parsers

**Workspace structure:**
- `/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/genieparser/src/genie/libs/parser/arcos/` — Existing parsers (reference)
- `/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/genieparser/src/genie/libs/parser/arcos/utils.py` — Utilities (load_json_robust)
- `/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/genieparser/src/genie/libs/parser/arcos/constants.py` — Constants (namespaces)

**Proposals output:**
- `/sessions/jolly-upbeat-thompson/mnt/arcos_pyats_workspace/orchestrator/proposals/pending/` — Where schema proposals are saved

---

## Version & Status

**Skill:** `arcos-parser-gen`
**Version:** 1.0
**Status:** Complete and production-ready
**Date Created:** March 3, 2026
**Last Updated:** March 3, 2026

**Quality Indicators:**
- ✓ Comprehensive instructions (SKILL.md: 950+ lines)
- ✓ Multiple reference materials (6 support documents)
- ✓ Code templates (parser and test boilerplate)
- ✓ Schema patterns (9 documented patterns)
- ✓ Task checklist (step-by-step execution guide)
- ✓ Design documentation (implementation summary)
- ✓ Quick start guide (README for fast ramp-up)

---

**Next Step:** Start with `README.md` for a 5-minute overview, then read `SKILL.md` for the complete workflow.
