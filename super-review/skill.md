---
name: super-review
description: Deep technical review of any code, document, or engineering artifact. Reviews as a senior engineer, categorizes findings by severity, saves to markdown, and offers sequential fix mode with approval gates.
user_invocable: true
---

# Super Review

Deep technical review of any engineering artifact — code, documentation, guides, configs, or anything written by an engineer. Reviews as a senior domain expert, produces structured findings, and optionally fixes issues with approval.

## Invocation

The user MUST specify what to review. Examples:
- `/super-review src/auth/handler.go` — review a specific file
- `/super-review dc-fabric-design-guide.html` — review a document
- `/super-review src/api/` — review a directory
- With IDE selection: `/super-review` reviews the selected code

If the user does not specify a target, ask: "What should I review? Please provide a file path, directory, or select code in your editor."

## Arguments

The user may optionally provide:
- **Persona override**: e.g., `/super-review main.py as a security auditor` — changes the reviewer persona
- **Additional criteria**: e.g., `/super-review api.go focus on error handling and concurrency`
- **Round number**: e.g., `/super-review --round 2 file.html` — continues from a previous review

## Step 1: Setup

1. **Identify the target**: file(s), directory, or IDE selection
2. **Determine the domain**: infer from file type, content, and context (e.g., networking, web frontend, distributed systems, database, etc.)
3. **Set the reviewer persona**: Default is "senior engineer with 15+ years of experience in {domain}". Override if user specifies a persona.
4. **Set review criteria**: Use the appropriate defaults below. Ask the user: "Any additional review criteria beyond the defaults?" — if they provide criteria, add them. If they say nothing or decline, use defaults only. Do NOT block on this question — if the user already gave criteria in their invocation, use those.

### Default Criteria — Documents (HTML, Markdown, guides, READMEs, specs)
- **Technical accuracy** — wrong facts, incorrect behavior descriptions, bad math
- **Internal consistency** — do values, names, references match across sections?
- **Misleading or ambiguous wording** — could a reader misunderstand?
- **Missing critical context** — would an engineer make a mistake based on what's written?

### Default Criteria — Code (any programming language)
- **Correctness** — logic errors, off-by-one, wrong return values, race conditions
- **Internal consistency** — naming conventions, patterns used elsewhere in the codebase
- **Edge cases** — unhandled inputs, nil/null, empty collections, boundary conditions
- **Clarity** — could another engineer misread the intent?

### Default Criteria — Configuration (YAML, JSON, INI, network configs)
- **Correctness** — wrong values, typos, invalid references
- **Consistency** — do values match across related config files?
- **Security** — exposed secrets, overly permissive settings
- **Completeness** — missing required fields, undocumented assumptions

## Step 2: Review

### Splitting strategy

For files over 500 lines, split into logical chunks and dispatch parallel review agents. Each agent gets:
- The reviewer persona and criteria
- Its assigned chunk/section
- Key reference values to cross-check (extracted from a quick initial scan)

For files under 500 lines, or when reviewing diffs/selections, review in a single pass.

For directories, review each file as a separate agent.

**Important**: When dispatching parallel agents, give each agent explicit reference values to check against (IPs, variable names, constants, etc.) so they can catch cross-section inconsistencies.

### What each reviewer produces

Each reviewer (or single-pass review) MUST produce exactly this structure:

```
## What's Great
- Specific things done well (be genuine, not filler)

## What's Good (and can be improved)
- Things that work but have room for improvement
- Include specific suggestions

## What's Bad (and must be changed)
- Errors, dangers, or serious issues that need fixing

## Findings

### HIGH Priority
Issues that are wrong, dangerous, or would cause failures in production.
- H1: [location] description
- H2: [location] description

### MEDIUM Priority
Issues that are misleading, incomplete, or could cause confusion.
- M1: [location] description

### LOW Priority
Cosmetic issues, minor improvements, style suggestions.
- L1: [location] description
```

If a priority category has no findings, write "None found."

## Step 3: Present & Save

1. **Consolidate** findings from all reviewers into a single structured report
2. **Deduplicate** — if multiple reviewers flag the same issue, merge them
3. **Save to markdown** in the same directory as the reviewed file:
   - Filename: `REVIEW-{target-name}-R{round}.md` (e.g., `REVIEW-dc-fabric-design-guide-R1.md`)
   - If reviewing a directory, use the directory name
   - Include metadata at the top: date, reviewer persona, criteria, target file(s)
4. **Present the full report** to the user in conversation

### Report format saved to file

```markdown
# Super Review: {target}

- **Date**: {date}
- **Round**: {round number}
- **Reviewer**: {persona}
- **Criteria**: {list of criteria used}
- **Target**: {file path(s)}

## What's Great
{content}

## What's Good (and can be improved)
{content}

## What's Bad (and must be changed)
{content}

## Findings Summary

| Priority | Count |
|----------|-------|
| HIGH     | {n}   |
| MEDIUM   | {n}   |
| LOW      | {n}   |
| **Total** | {n}  |

### HIGH Priority
{findings}

### MEDIUM Priority
{findings}

### LOW Priority
{findings}
```

## Step 4: Approval Gate

After presenting findings, ask:

> **{N} issues found ({H} HIGH, {M} MEDIUM, {L} LOW). How would you like to proceed?**
> - "fix all" — fix everything (sequential mode)
> - "fix high" / "fix high and medium" — fix by priority
> - "show diffs for H1, M3" — preview proposed changes before applying
> - "I'll fix these myself" — end review, user handles fixes
> - Specific items: "fix H1, H3, M2" — fix only selected items
> - "skip" — end without fixing

**CRITICAL**: Do NOT fix anything until the user explicitly approves. The user may want to:
- See diffs first (show in `git diff` unified format)
- Fix issues themselves
- Skip certain findings
- Discuss a finding before deciding

## Step 5: Fix Mode (if approved)

### Sequential fixes ONLY (unless user explicitly requests parallel)

Fix issues one at a time in this order: HIGH first (H1, H2, ...), then MEDIUM, then LOW.

For each fix:
1. Read the relevant code/section
2. Make the minimal change needed — do NOT refactor, add features, or "improve" surrounding code
3. Move to the next fix

**If the user asks to see diffs before committing:**
- Show each proposed change in unified diff format (```diff blocks)
- Wait for approval before applying
- The user may modify, reject, or approve each diff

### After all approved fixes are applied:

> **All {N} approved fixes applied. Options:**
> - "next round" — run Round {N+1} review to verify fixes and catch remaining issues
> - "done" — end the review

## Step 6: Next Round (if requested)

1. Increment the round number
2. Run the same review process, but instruct reviewers to:
   - **Verify** that previous-round fixes were applied correctly
   - **Check for regressions** — did any fix introduce a NEW issue?
   - **Find remaining issues** that earlier rounds missed
3. Save as `REVIEW-{target}-R{round}.md`
4. Present findings and return to Step 4

## Rules

- **Never fix without approval** — this is the most important rule
- **Sequential fixes only** — unless the user explicitly says "use parallel"
- **Minimal changes** — fix only what's flagged, don't touch surrounding code
- **Be genuine in praise** — "What's Great" should highlight real strengths, not empty flattery
- **Be specific in findings** — include file:line, quote the problematic text, explain why it's wrong
- **Domain expertise** — frame findings in terms the domain expert would use (e.g., for networking: cite RFCs, protocol behaviors; for code: cite language specs, common patterns)
- **No false positives** — if you're not sure something is wrong, don't flag it. Uncertain findings erode trust.
- **Cumulative tracking** — each round's review file should note the cumulative stats (total found, total fixed across all rounds)
