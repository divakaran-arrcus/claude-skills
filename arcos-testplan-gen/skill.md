---
name: arcos-testplan-gen
description: Generate structured markdown test plans for arcOS pyATS AEtest scripts. Use when you need to create a test plan for a new arcOS feature test or solution test, or when the user provides a rough test outline that needs to be formalized into the standard test plan format. One test plan produces exactly one test script.
---

# ArcOS Test Plan Generator Skill

**Version:** 1.0
**Date:** 2026-03-10

This skill generates structured markdown test plans that serve as the specification for pyATS AEtest test scripts. Each test plan maps 1:1 to a single test script. The skill follows the approval-gated workflow — plans are proposed, reviewed, and approved before being finalized.

## Key Principles

- **Approval-gated workflow** — Test plans must be proposed, reviewed, and approved before the script-gen skill uses them
- **1:1 mapping** — One test plan produces exactly one test script
- **All 9 dimensions** — Every test case specifies: ID, Title, Devices, Preconditions, Steps, Expected Results, Cleanup, APIs Used, and the Test Class it belongs to
- **State restoration** — Every test case that modifies device state MUST have cleanup that restores it
- **Pure API only** — Test plans only reference arcOS SDK APIs, never raw device.configure/execute/parse
- **Separated concerns** — Expected values live in their own section, not inline in test cases

## Scope Boundaries

### What This Skill DOES

- Generate structured markdown test plans from user descriptions or outlines
- Formalize rough test outlines into the standard format
- Validate that referenced APIs exist in the arcOS SDK
- Validate that cleanup restores state for every stateful test case
- Validate that every referenced device/constant is defined
- Propose test plans for features when user provides only a feature name and topology
- Save approved plans to `orchestrator/test_plans/<feature>/`

### What This Skill DOES NOT

- Generate test script code (use arcos-script-gen for that)
- Generate API functions (use arcos-api-gen for that)
- Generate parsers (use arcos-parser-gen for that)
- Execute tests on devices
- Create testbed YAML files

---

## Test Plan Types

### Feature Test Plan

Tests a single feature end-to-end on a specific topology.

**Examples:**
- `test_isis_sanity.md` — ISIS adjacency, routes, failover, route leaking on 6-node topology
- `test_bgp_sanity.md` — BGP neighbor formation, route exchange, policy application
- `test_bfd_sanity.md` — BFD session establishment, timers, failure detection

**Characteristics:**
- Single feature focus (may use supporting features like interface APIs)
- Topology-aware with expected state tables
- Test classes organized by complexity (basic → failover → advanced)
- CommonSetup configures the feature, CommonCleanup removes it

### Solution Test Plan

Tests a multi-feature solution end-to-end.

**Examples:**
- `test_mpls_l3vpn.md` — ISIS + BGP + MPLS + VRF working together
- `test_sr_te.md` — Segment Routing + Traffic Engineering + ISIS

**Characteristics:**
- Multiple features tested together
- More complex topology requirements
- Test classes organized by solution layers (underlay → overlay → services)
- CommonSetup configures all features, CommonCleanup removes all

---

## STAGE 1: PROPOSAL (Test Plan Review)

**Nothing is finalized until you approve.**

### Input Options

The skill accepts two types of input:

**Option A — User provides description/outline:**
The user describes what they want to test (feature, scenarios, topology). The skill generates the full test plan.

```
"Create a test plan for ISIS sanity testing on the 6-node topology.
Cover adjacency validation, route learning, ECMP, link failure, and route leaking."
```

**Option B — User provides a rough plan:**
The user provides a partial or rough test plan. The skill formalizes it into the standard format, filling in missing dimensions.

```
"Here's my rough test plan for BFD: [paste outline]"
```

### Step 1: Gather Requirements

Extract or ask for:

1. **Plan type** — Feature or solution
2. **Feature(s)** — Which arcOS features are being tested
3. **Testbed** — Which testbed YAML to reference
4. **Topology subset** — Relevant routers, links, areas/roles
5. **Test scenarios** — What to validate (adjacency, routes, failover, etc.)
6. **Available APIs** — Scan the SDK for available APIs for the feature(s)

### Step 2: Discover Available APIs

Before proposing test cases, scan the arcOS SDK to find available APIs:

```
genielibs/pkgs/sdk-pkg/src/genie/libs/sdk/apis/arcos/<feature>/
    configure.py → configure_*, unconfigure_* functions
    get.py       → get_*, is_* functions
    verify.py    → verify_* functions
```

Only reference APIs that actually exist. If a test case needs an API that doesn't exist, flag it as a prerequisite.

### Step 3: Generate Test Plan

Produce the full markdown test plan following the format in the TEMPLATE section below.

### Step 4: IMMEDIATELY Save Draft to Disk

**CRITICAL: Save the draft to disk BEFORE presenting it for review.** Test plans are large documents that can be lost if the conversation runs out of context. Always save first, review second.

Write the draft (with `Status: draft`) to:
```
orchestrator/test_plans/<feature>/test_<name>.md
```

Create the directory if it doesn't exist. This ensures the plan is never lost even if the session ends unexpectedly.

### Step 5: Present for Review

Show the complete plan to the user. Ask: "Does this test plan look correct? Should I make any changes?"

The user can review the saved file directly if the plan is too long for conversation.

### Step 6: Iterate

Revise based on feedback until the user explicitly approves. **Update the saved file after each revision.**

### Step 7: Mark as Approved

Update the `Status` field in the saved file from `draft` to `approved`.

---

## TEST PLAN TEMPLATE

Every test plan follows this exact structure:

```markdown
# Test Plan: <Title>

## Metadata

| Field | Value |
|-------|-------|
| **Plan ID** | TP-<feature>-<name> |
| **Type** | feature / solution |
| **Feature(s)** | ISIS, Interface, etc. |
| **Testbed** | testbed_6node.yaml |
| **Script Output** | test_<name>.py |
| **Author** | <name> |
| **Date** | YYYY-MM-DD |
| **Status** | draft / approved |

## Overview

Brief description of what this test plan validates and why. 2-3 sentences.

## Topology

Reference to testbed file plus a focused description of the relevant subset.

**Testbed:** `testbed_6node.yaml`

**Relevant Topology:**

- **L2 Backbone:** R1, R2 (L1-2 ABR), R4, R5 (L1-2 ABR)
- **L1 Area:** R2 (L1-2 ABR), R3, R5 (L1-2 ABR), R6
- **Key Links:**
  - R1↔R2: rtr1:swp1 ↔ rtr2:swp1
  - R1↔R4: rtr1:swp2 ↔ rtr4:swp2
  - R2↔R3: rtr2:swp2 ↔ rtr3:swp2
  - ...

**Link Diagram (optional):**
```
R1 ---swp1--- R2 ---swp2--- R3
|              |              |
swp2          swp5           swp1
|              |              |
R4 ---swp1--- R5 ---swp2--- R6
```

## Constants

Timer values and other constants referenced by name in test cases.

| Name | Value | Description |
|------|-------|-------------|
| CONVERGENCE_WAIT | 60 | Full protocol convergence (seconds) |
| SPF_WAIT | 10 | SPF computation (seconds) |
| ADJACENCY_UP_WAIT | 15 | Adjacency formation (seconds) |
| ADJACENCY_DOWN_WAIT | 40 | Dead timer + margin (seconds) |

## Expected Values

Separated from test logic. Each table is referenced by test cases.

### Expected Adjacencies

| Router | Level-1 | Level-2 |
|--------|---------|---------|
| rtr1   | —       | 2       |
| rtr2   | 2       | 2       |
| rtr3   | 2       | —       |
| rtr4   | —       | 2       |
| rtr5   | 2       | 2       |
| rtr6   | 2       | —       |

### Expected Routes

| Router | Expected Prefixes |
|--------|-------------------|
| rtr1   | 2.2.2.2/32, 4.4.4.4/32, 5.5.5.5/32 |
| rtr2   | 1.1.1.1/32, 4.4.4.4/32, 5.5.5.5/32, 3.3.3.3/32, 6.6.6.6/32 |
| ...    |                   |

### Expected LSPs

| Router | Level-1 LSPs | Level-2 LSPs |
|--------|-------------|-------------|
| rtr1   | —           | rtr1.00-00, rtr2.00-00, rtr4.00-00, rtr5.00-00 |
| ...    |             |             |

<!-- Add more expected value tables as needed for the specific feature -->

## CommonSetup

What the script's CommonSetup section does. Each item becomes an `@aetest.subsection`.

1. **connect_to_devices** — Connect to all routers in the testbed
2. **check_software_version** — Log ArcOS version on all devices using `get_software_version()`
3. **configure_network** — Configure interfaces and ISIS using `NetworkConfigurator`
4. **shutdown_designated_links** — Shut diagonal/partial links using `shut_interface()`, verify with `verify_interface_state_admin_down()`, wait CONVERGENCE_WAIT

## CommonCleanup

What the script's CommonCleanup section does. Each item becomes an `@aetest.subsection`.

1. **restore_shut_links** — Restore all shut links using `unshut_interface()`, verify with `verify_interface_state_up()`, wait ADJACENCY_UP_WAIT
2. **unconfigure_network** — Remove all configuration using `NetworkConfigurator` (optional, may be skipped)
3. **disconnect_devices** — Disconnect from all routers

## Test Class: <Class Name>

Description of what this test class covers.

### <Test ID>: <Test Title>

- **Test ID**: <unique identifier>
- **Title**: <descriptive title>
- **Devices**: <which routers are involved>
- **Preconditions**: <what state must exist before this test runs>
- **Steps**:
  1. <Step description with API call>
  2. <Step description with API call>
  3. <Wait CONSTANT_NAME for reason>
  4. <Verification step with API call>
- **Expected Results**: <what constitutes pass>
- **Cleanup**: <what must be undone to restore state, or "None (read-only test)">
- **APIs Used**: `api_function_1`, `api_function_2`, ...

<!-- Repeat for each test case in the class -->

## Test Class: <Next Class Name>

<!-- Repeat for each test class -->

## API Prerequisites

List any APIs that this test plan needs but that don't exist yet.

| API | Module | Status |
|-----|--------|--------|
| `verify_isis_adjacency_state` | isis/verify.py | EXISTS |
| `get_bfd_session` | bfd/get.py | NEEDED — create with arcos-api-gen |

## Helper Functions

Any script-level helper functions needed (not SDK APIs).

| Function | Purpose |
|----------|---------|
| `wait_with_log(seconds, reason)` | Sleep with logging |
| `get_route_next_hops(route_data)` | Extract next-hops from ISIS route parser structure |
| `compare_values(expected, actual, field, router)` | Compare and return (bool, detail_message) |
| `log_test_result(test_name, passed, details)` | Log pass/fail with clear formatting |
```

---

## VALIDATION RULES

Before presenting a test plan for approval, validate ALL of the following:

### Completeness Checks

```
 1. □ Every test case has all 9 fields filled (ID, Title, Devices, Preconditions,
      Steps, Expected Results, Cleanup, APIs Used, Test Class)
 2. □ Metadata section is complete (all fields filled)
 3. □ Topology section describes relevant routers, links, and roles
 4. □ Constants section defines all timer values referenced in test cases
 5. □ Expected Values section has tables for all state being validated
 6. □ CommonSetup lists all subsections with API calls
 7. □ CommonCleanup lists all subsections with API calls
 8. □ API Prerequisites table lists all APIs and their status
```

### Consistency Checks

```
 9. □ Every device referenced in test cases appears in the Topology section
10. □ Every constant referenced in Steps/Cleanup is defined in Constants
11. □ Every API in "APIs Used" exists in the SDK (or is listed as NEEDED in prerequisites)
12. □ Test IDs are unique across the entire plan
13. □ Expected Values tables cover all routers referenced in test cases
```

### State Restoration Checks

```
14. □ Every test case that calls configure_* has cleanup that calls unconfigure_*
15. □ Every test case that calls shut_interface has cleanup that calls unshut_interface
16. □ Every test case that modifies metrics has cleanup that restores original metric
17. □ Cleanup uses try/finally pattern (noted in steps) for critical restorations
18. □ Read-only test cases (only get_*/verify_*/is_*) have "None (read-only test)" for cleanup
19. □ At the end of each test class, device state matches the state at class entry
```

### Pure API Checks

```
20. □ No test step references device.configure() directly
21. □ No test step references device.execute() directly
22. □ No test step references device.parse() directly
23. □ All operations use SDK APIs from genie.libs.sdk.apis.arcos.*
```

---

## PATTERNS FROM GOLD STANDARD

These patterns are extracted from `test_isis_sanity.py` — the reference implementation.

### Test Class Structure Pattern

Each test class follows: `@aetest.setup → @aetest.test (multiple) → @aetest.cleanup`

```
TestBasicValidation
├── setup(): Get devices from parent.parameters
├── test_interfaces_validate_all_up(): Read-only, no cleanup needed
├── test_adjacency_ipv4_validate(): Read-only, no cleanup needed
├── test_routing_validate_routes(): Read-only, no cleanup needed
└── (no cleanup — all tests were read-only)

TestFailoverConvergence
├── setup(): Get devices from parent.parameters
├── test_ecmp_validate_dual_path(): Read-only check
├── test_metric_validate_path_change(): Changes metric → try/finally restores
├── test_link_failure_validate_reroute(): Shuts link → try/finally restores
└── (no class-level cleanup — each test restores via try/finally)
```

### In-Test Cleanup Pattern (try/finally)

For tests that modify state, cleanup happens inside the test via `try/finally`:

```python
@aetest.test
def test_metric_change(self):
    try:
        # Configure change
        configure_isis_interface_metric(r1, interface='swp2', metric=50, level='level_2')
        wait_with_log(SPF_WAIT, "SPF convergence")

        # Verify expected behavior
        route = get_isis_route(r1, '5.5.5.5/32')
        # ... assertions ...

    finally:
        # ALWAYS restore — even if test fails
        configure_isis_interface_metric(r1, interface='swp2', metric=10, level='level_2')
        wait_with_log(SPF_WAIT, "ECMP restoration")
```

**In the test plan, this is represented as:**
- **Steps**: Configure metric 50, wait SPF_WAIT, verify single path
- **Cleanup**: Restore metric to 10 on R1(swp2) and R4(swp2), wait SPF_WAIT (use try/finally)

### Multi-Device Iteration Pattern

Tests that validate state across all routers iterate over the devices dict:

```
For each device in devices:
    1. Call get API
    2. Compare against Expected Values table
    3. Accumulate pass/fail
Report overall result
```

### Dynamic Discovery Pattern

Some tests discover test data from the device rather than hardcoding:

```
1. Call get_all() API to discover what exists
2. Pick first/sample item as test target
3. Call get_specific(target) to verify detailed retrieval
```

### Convergence Wait Pattern

Always wait after state changes:
- After link shutdown → ADJACENCY_DOWN_WAIT
- After link restore → ADJACENCY_UP_WAIT
- After metric change → SPF_WAIT
- After full network configuration → CONVERGENCE_WAIT
- After route redistribution → CONVERGENCE_WAIT

### Test Naming Convention

Test methods follow: `test_<category>_<feature>_<action>_<detail>`

Examples from gold standard:
- `test_basic_interfaces_validate_all_up`
- `test_adjacency_ipv4_validate_all_neighbors`
- `test_routing_ipv4_validate_learned_routes`
- `test_failover_metric_validate_path_change`
- `test_failover_link_validate_reroute`
- `test_advanced_route_leak_l2_to_l1`
- `test_advanced_redistribution_static_to_isis`
- `test_advanced_config_removal_and_recovery`

### Test Class Naming Convention

Group by complexity/category:
- `TestBasicValidation` — Interfaces, adjacencies, routes, LSPs
- `TestFailoverConvergence` — ECMP, metrics, link failure
- `TestAdvancedFeatures` — Route leaking, redistribution, config recovery

### Helper Functions Pattern

Common helpers extracted from test_isis_sanity.py:

| Helper | Signature | Purpose |
|--------|-----------|---------|
| `wait_with_log` | `(seconds: int, reason: str)` | Sleep with logging message |
| `get_route_next_hops` | `(route_data: dict) -> list` | Extract NHs from parser structure |
| `log_test_result` | `(test_name: str, passed: bool, details: str)` | Log pass/fail banner |
| `compare_values` | `(expected, actual, field, router) -> (bool, str)` | Compare and format message |

---

## COMMON MISTAKES

### DO

- Always specify cleanup for stateful tests
- Always use try/finally for cleanup in stateful tests
- Always wait after state changes (use appropriate constant)
- Always validate both positive and negative cases (route present AND route not present)
- Always reference APIs by their full function name
- Always separate expected values from test logic
- Always define constants for timer values
- Always describe the topology subset relevant to the plan
- Always check API existence before referencing

### DON'T

- Don't leave cleanup blank for stateful tests
- Don't hardcode timer values in test steps — reference constants
- Don't reference device.configure/execute/parse — use SDK APIs only
- Don't assume test execution order within a class (each test should be independent where possible)
- Don't mix read-only and stateful tests in the same class without clear cleanup
- Don't forget to list API prerequisites that don't exist yet
- Don't duplicate expected values across test cases — reference the tables
- Don't create test plans that modify CommonSetup state without CommonCleanup restoring it

---

## REFERENCE TABLE: Existing Test Implementations

| Script | Type | Feature(s) | Topology | Test Classes | Best For |
|--------|------|-----------|----------|-------------|----------|
| **test_isis_sanity.py** | Feature | ISIS, Interface, StaticRouting | 6-node L1/L2 | 3 classes, 12+ tests | Gold standard: multi-device, failover, route leaking |

All scripts at: `arcos_pyats_examples/`

---

## EXAMPLE: Abbreviated ISIS Sanity Test Plan

This shows how `test_isis_sanity.py` would look as a test plan:

```markdown
# Test Plan: ISIS Sanity 6-Node

## Metadata

| Field | Value |
|-------|-------|
| **Plan ID** | TP-isis-sanity-6node |
| **Type** | feature |
| **Feature(s)** | ISIS, Interface, StaticRouting |
| **Testbed** | testbed_6node.yaml |
| **Script Output** | test_isis_sanity.py |
| **Author** | divakaran |
| **Date** | 2026-03-10 |
| **Status** | approved |

## Test Class: Basic Validation

### TC 100.0: Validate All Interfaces Up

- **Test ID**: TC 100.0
- **Title**: Validate All Interfaces Up
- **Devices**: All (rtr1-rtr6)
- **Preconditions**: CommonSetup complete, designated links shut
- **Steps**:
  1. For each device, call `get_interfaces(device)` to get all interfaces
  2. For each shut interface (in LINKS_TO_SHUT), call `get_interface_status(device, intf)` and verify returns "admin-down"
  3. For each non-shut swp/loopback interface, call `is_interface_up(device, intf)` and verify returns True
- **Expected Results**: All non-shut interfaces operationally up, all shut interfaces admin-down
- **Cleanup**: None (read-only test)
- **APIs Used**: `get_interfaces`, `get_interface_status`, `is_interface_up`

### TC 101.3: Metric Validate Path Change

- **Test ID**: TC 101.3
- **Title**: Increase metric on R1-R4 link to break ECMP
- **Devices**: R1 (rtr1), R4 (rtr4)
- **Preconditions**: ECMP path from R1 to R5 (2 next-hops via R2 and R4)
- **Steps**:
  1. Call `configure_isis_interface_metric(r1, interface='swp2', metric=50, level='level_2')`
  2. Call `configure_isis_interface_metric(r4, interface='swp2', metric=50, level='level_2')`
  3. Wait SPF_WAIT for convergence
  4. Call `get_isis_route(r1, '5.5.5.5/32')` and extract next-hops
  5. Verify exactly 1 next-hop via swp1 (R2 path)
- **Expected Results**: Single next-hop via swp1 after metric increase (ECMP broken)
- **Cleanup**: Restore metric to 10 on R1(swp2) and R4(swp2) via `configure_isis_interface_metric()`, wait SPF_WAIT (use try/finally)
- **APIs Used**: `configure_isis_interface_metric`, `get_isis_route`
```

---

## FINAL CHECKLIST

Before marking a test plan as approved:

1. Draft saved to disk IMMEDIATELY after generation (before review)
2. All 23 validation checks pass
3. Every test case has all 9 dimensions filled
4. Expected values separated into tables
5. Constants defined once, referenced by name
6. Cleanup restores state for every stateful test
7. All APIs exist or are listed as prerequisites
8. File saved to `orchestrator/test_plans/<feature>/test_<name>.md`
9. Status field updated from `draft` to `approved` after user approval

---

*Part of the ArcOS pyATS Orchestrator System*
