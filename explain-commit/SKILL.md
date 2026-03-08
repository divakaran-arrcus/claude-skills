---
name: explain-commit
description: Use when needing to understand, reverse-engineer, or explain a git commit — its purpose, the issue it fixes, runtime code flow, and potential impact. Trigger with /explain-commit <hash> [focus].
---

# Explain Commit

## Overview

Two-phase commit analysis: scout the commit to gauge complexity, then produce an adaptive-depth explanation with text-based flow narratives and supplementary Mermaid diagrams.

## Invocation

```
/explain-commit <commit-hash> [optional focus area]
```

- `commit-hash`: Full or short git hash
- `focus area`: Optional quoted string to narrow analysis (e.g., `"multicast flood handling"`)

## Phase 1: Scout

**Announce:** "Phase 1: Scouting commit `<hash>`..."

Gather facts before analyzing. Run these commands:

```bash
git log -1 --format="%H%n%an%n%s%n%b" <hash>
git diff-tree --stat -r <hash>
git show <hash>
```

**Extract:**
- Commit message and body
- Jira ticket ID if present (pattern: `ANPN-\d+` or similar)
- Files changed, insertions, deletions
- Modules/subsystems touched

**If a Jira ticket is referenced**, look it up using the Atlassian MCP tool (`getJiraIssue`) for additional context on the issue. Fall back to inference from the diff if Jira is unavailable.

**Classify complexity:**

| Complexity | Criteria | Analysis Depth |
|-----------|----------|---------------|
| Small | 1-3 files, <50 changed lines | Concise: summary, fix explanation, brief flow |
| Medium | 3-8 files, 50-200 lines | Moderate: full before/after flow, one diagram |
| Large | 8+ files or 200+ lines | Deep: component interactions, multiple diagrams, thorough risk analysis |

**If a focus area is provided**, narrow Phase 2 analysis to the relevant parts of the diff even if the commit is large.

## Phase 2: Analyze

**Announce:** "Phase 2: Deep analysis (complexity: <Small|Medium|Large>)..."

Read the relevant source files to understand context — not just the diff lines but the surrounding functions and callers/callees. Adapt depth based on Phase 1 classification.

### Output Template

Produce the following sections. Scale each section's depth to the commit's complexity.

```markdown
# Commit Analysis: <short description>

**Commit:** `<full-hash>`
**Author:** <name>
**Jira:** <ticket-id or "N/A">
**Scope:** <N files, +X/-Y lines>
**Complexity:** <Small|Medium|Large>

## Summary
1-2 sentence plain-English explanation of what this commit does and why.

## The Issue
What was broken or what requirement drove this change.
Include Jira context if available.
Describe the user-visible symptom or operational impact.

## The Fix
What the commit changes and WHY this approach was chosen.
Focus on the key insight — what was the root cause and how does the fix address it.

## Code Flow

### Before the Fix
Text-based narrative of the runtime execution path that led to the bug.
Walk through the call chain step by step:
1. Entry point: <function> is called when <trigger>
2. It calls <function> which does <X>
3. The problem occurs here: <explain>

### After the Fix
Same narrative style showing the corrected execution path:
1. Entry point: same trigger
2. Now <what changed> prevents <the problem>
3. Result: <correct behavior>

### Flow Diagrams
Mermaid diagrams supplementing the text above.
Use sequence diagrams for call chains between components.
Use flowcharts for decision/branching logic.
Choose whichever best fits the commit.

## Potential Side Effects & Risks
- What could go wrong or what assumptions does the fix make
- Edge cases to watch for

## Related Areas of Impact
- Other code paths or modules that share patterns with this fix
- Areas that might need similar treatment or should be audited
```

## Key Rules

1. **Text first, Mermaid second.** The text-based flow explanation is the primary content. Mermaid diagrams supplement but never replace the text narrative.
2. **Runtime flow, not file-by-file.** Explain how the code executes at runtime — follow the call chain, not the file list.
3. **Before AND after.** Always show both the buggy path and the fixed path so the reader understands the delta.
4. **Adaptive depth.** Small commits get concise treatment. Don't over-analyze a one-liner. Don't under-analyze a complex refactor.
5. **Read surrounding code.** Don't just read the diff — read the functions involved to understand the full context.
6. **Focus area filtering.** If the user specified a focus, concentrate on that aspect even in a large commit.

## Output

1. Display the full analysis in the conversation
2. **Always save** to `<cwd>/<short-hash>-analysis.md` (first 10 chars of hash). This is mandatory — do not skip the file save.

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| Listing changes file-by-file | Follow the runtime execution path instead |
| Mermaid without text explanation | Write the text narrative first, add diagrams after |
| Same depth for all commits | Scout first, adapt depth to complexity |
| Ignoring surrounding code | Read the full functions, not just changed lines |
| Missing the "before" flow | Always explain what happened before the fix |
| Skipping Jira lookup | Check for ticket IDs and look them up when available |
