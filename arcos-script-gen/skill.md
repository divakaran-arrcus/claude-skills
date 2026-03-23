---
name: arcos-script-gen
description: Generate pyATS AEtest test scripts from approved test plans. Use when you have an approved test plan in orchestrator/test_plans/ and need to generate the corresponding Python test script. The skill translates test plan dimensions into pure-API AEtest code with proper state restoration, try/finally cleanup, and convergence waits.
---

# ArcOS Script Generator Skill

**Version:** 1.0
**Date:** 2026-03-10

This skill generates pyATS AEtest test scripts from approved test plans. Each test plan maps 1:1 to a single test script. The skill translates the 9 test case dimensions from the plan into pure-API Python code following the patterns established in the gold standard (`test_isis_sanity.py`).

## Key Principles

- **Plan-driven** — Every script is generated from an approved test plan (never from scratch)
- **Pure API only** — Zero `device.configure()`, `device.execute()`, or `device.parse()` calls
- **State restoration** — Every stateful test uses try/finally for cleanup
- **Pattern-driven** — All code follows patterns from `test_isis_sanity.py`
- **Approval-gated** — Generated script is presented for review before writing to disk

## Scope Boundaries

### What This Skill DOES

- Read an approved test plan from `orchestrator/test_plans/<feature>/`
- Discover available APIs by scanning the arcOS SDK
- Generate a complete AEtest Python script from the test plan
- Translate all 9 test case dimensions into code
- Generate helper functions specified in the plan
- Generate constants and expected value data structures
- Validate pure API compliance (zero device.* calls)
- Present generated script for review before writing
- Write approved script to `arcos_pyats_examples/`

### What This Skill DOES NOT

- Create test plans (use arcos-testplan-gen for that)
- Generate API functions (use arcos-api-gen for that)
- Generate parsers (use arcos-parser-gen for that)
- Execute the script on devices
- Create testbed YAML files
- Create job files (user creates these manually)

---

## PREREQUISITES

Before generating a script, verify:

1. **Approved test plan exists** — Check `orchestrator/test_plans/<feature>/test_<name>.md` and confirm status is "approved"
2. **Referenced APIs exist** — Scan the SDK to verify all APIs in the plan's "APIs Used" fields exist
3. **Missing APIs flagged** — If the plan lists APIs as "NEEDED" in API Prerequisites, warn the user and stop

---

## STAGE 1: ANALYSIS (Pre-Generation)

### Step 1: Read the Test Plan

Parse the approved test plan and extract:

1. **Metadata** — Plan ID, type, features, testbed, script output filename
2. **Topology** — Routers, links, roles
3. **Constants** — Timer values with names and descriptions
4. **Expected Values** — All expected value tables
5. **CommonSetup** — Subsection list with API calls
6. **CommonCleanup** — Subsection list with API calls
7. **Test Classes** — Each class with its test cases (all 9 dimensions)
8. **Helper Functions** — Signatures and purposes
9. **API Prerequisites** — Which APIs exist vs need creation

### Step 2: Discover Available APIs

Scan the arcOS SDK directory for each feature referenced in the plan:

```
genielibs/pkgs/sdk-pkg/src/genie/libs/sdk/apis/arcos/<feature>/
    configure.py → extract configure_*, unconfigure_* function names
    get.py       → extract get_*, is_* function names
    verify.py    → extract verify_* function names
```

Build a mapping: `{api_name: (module_path, feature)}` for import generation.

### Step 3: Validate Completeness

Check ALL of the following before generating:

```
□ All APIs in "APIs Used" exist in the SDK (or are listed as NEEDED)
□ All devices referenced in test cases appear in the topology
□ All constants referenced in steps are defined
□ All expected value tables referenced in test cases exist
□ Test plan status is "approved"
```

If any check fails, report the issues and stop.

### Step 4: Present Generation Plan

Show the user a summary:

```markdown
## Script Generation Plan

**Source plan:** orchestrator/test_plans/<feature>/test_<name>.md
**Output script:** arcos_pyats_examples/test_<name>.py

### Imports Needed
- arcos_pyats.logging: setup_logging, logger, log_banner, get_device_cli_logfile
- arcos_pyats.config.network: NetworkConfigurator (if used)
- arcos_pyats.parallel: parallel_api (if used)
- genie.libs.sdk.apis.arcos.<feature>.configure: <list>
- genie.libs.sdk.apis.arcos.<feature>.get: <list>
- genie.libs.sdk.apis.arcos.<feature>.verify: <list>

### Structure
- CommonSetup: {N} subsections
- {N} test classes with {M} total test cases
- CommonCleanup: {N} subsections
- {N} helper functions
- {N} constants
- {N} expected value dicts

### Missing APIs (if any)
- <api_name> — NEEDED, not yet in SDK

Proceed with generation?
```

Wait for user approval before generating.

---

## STAGE 2: GENERATION (After Approval)

### Script File Structure

Every generated script follows this exact structure:

```python
#!/usr/bin/env python3
"""<Title from test plan>.

<Overview from test plan>

Topology: <topology description>
<topology details>

Usage:
    python <script_name>.py --testbed <testbed_file>
"""

# === IMPORTS ===

# === CONSTANTS AND EXPECTED VALUES ===

# === HELPER FUNCTIONS ===

# === COMMON SETUP ===

# === TEST CLASS 1: <Class Name> ===

# === TEST CLASS 2: <Class Name> ===
# ... repeat for each test class

# === COMMON CLEANUP ===

# === MAIN ENTRY POINT ===
```

---

## PATTERN LIBRARY

### Module Docstring Pattern

```python
#!/usr/bin/env python3
"""<Plan Title> for ArcOS <Topology Description>.

<Overview from test plan — 2-3 sentences.>

Topology: <topology description>
- <area/role descriptions>

Usage:
    python <script_name>.py --testbed <testbed_file>.yaml
"""
```

### Import Section Pattern

```python
import argparse
import time
from typing import Any, Tuple

from pyats import aetest
from pyats.topology import loader

from arcos_pyats.logging import (
    setup_logging,
    logger,
    log_banner,
    get_device_cli_logfile,
)
```

**Conditional imports (include only if used in the plan):**

```python
# Include if plan uses NetworkConfigurator
from arcos_pyats.config.network import NetworkConfigurator

# Include if plan uses parallel_api
from arcos_pyats.parallel import parallel_api
```

**API imports — group by feature, then by type:**

```python
# ArcOS <Feature> APIs
from genie.libs.sdk.apis.arcos.<feature>.configure import (
    configure_<feature>_<thing>,
    unconfigure_<feature>_<thing>,
)
from genie.libs.sdk.apis.arcos.<feature>.get import (
    get_<feature>_<thing>,
    is_<feature>_<thing>_present,
)
from genie.libs.sdk.apis.arcos.<feature>.verify import (
    verify_<feature>_<thing>,
)
```

**Import rules:**
- Group by feature (ISIS, Interface, StaticRouting, etc.)
- Within each feature group, order: configure → get → verify
- Add comment header per feature group: `# ArcOS <Feature> APIs`
- Only import functions actually used in the script
- Import `get_software_version` from version APIs if plan includes version check

### Constants Section Pattern

```python
# ============================================================================
# CONSTANTS AND EXPECTED VALUES
# ============================================================================

# <Description of what this represents>
<CONSTANT_NAME> = [
    # <comment explaining structure>
    ("router_name", "interface_name"),  # <description>
    ...
]

# Expected <thing> per router
EXPECTED_<THING> = {
    "rtr1": <value>,
    "rtr2": <value>,
    ...
}

# Convergence timers (seconds)
<TIMER_NAME> = <value>  # <description from plan>
```

**Translation rules from test plan to code:**
- Each Expected Values table becomes a Python dict constant
- Constants table → Python variables with comments
- Dict keys are router names (strings matching testbed device names)
- Values match the table structure (lists, dicts, ints, etc.)

### Helper Functions Pattern

```python
# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def wait_with_log(seconds: int, reason: str):
    """Wait with logging."""
    logger.info(f"Waiting {seconds}s for {reason}...")
    time.sleep(seconds)


def log_test_result(test_name: str, passed: bool, details: str = ""):
    """Log test result with clear pass/fail marking."""
    status = "PASS" if passed else "FAIL"
    logger.info(f"\n{'='*80}")
    logger.info(f"{status}: {test_name}")
    if details:
        logger.info(f"Details: {details}")
    logger.info(f"{'='*80}\n")


def compare_values(expected: Any, actual: Any, field_name: str, router: str = "") -> Tuple[bool, str]:
    """Compare expected vs actual values and return result with detailed message."""
    router_str = f" on {router}" if router else ""
    if expected == actual:
        return True, f"{field_name}{router_str}: Expected={expected}, Actual={actual}"
    else:
        return False, f"{field_name}{router_str}: Expected={expected}, Actual={actual} MISMATCH"
```

**Rules:**
- `wait_with_log` is ALWAYS included (every script needs convergence waits)
- `log_test_result` is ALWAYS included
- `compare_values` is included if any test does value comparison
- Additional helpers from the plan's Helper Functions section are added here
- Type hints on all helper functions
- Google-style docstrings

### CommonSetup Pattern

```python
# ============================================================================
# COMMON SETUP
# ============================================================================

class CommonSetup(aetest.CommonSetup):
    """<Description from plan's CommonSetup section>."""

    @aetest.subsection
    def connect_to_devices(self, testbed):
        """Connect to all routers in the testbed."""
        log_banner("COMMON SETUP: Connecting to all routers")

        devices = {}
        for device_name in testbed.devices:
            dev = testbed.devices[device_name]
            try:
                logger.info(f"Connecting to {device_name}...")
                cli_logfile = get_device_cli_logfile(device_name)
                dev.connect(log_stdout=False, logfile=cli_logfile)
                logger.info(f"Connected to {device_name} (log: {cli_logfile})")
                devices[device_name] = dev
            except Exception as exc:
                logger.error(f"Failed to connect to {device_name}: {exc}")
                self.failed(f"Connection failed for {device_name}: {exc}")

        logger.info(f"Successfully connected to {len(devices)} routers")
        self.parent.parameters["devices"] = devices
        self.parent.parameters["testbed"] = testbed
```

**Subsection rules:**
- `connect_to_devices` is ALWAYS first — stores devices in `self.parent.parameters["devices"]`
- `check_software_version` is included if plan specifies it — uses `parallel_api` and `get_software_version`
- Feature configuration subsection uses `NetworkConfigurator` if plan specifies it
- Link shutdown subsection iterates over `LINKS_TO_SHUT` constant if plan specifies it
- Each subsection maps 1:1 to a plan CommonSetup item
- Always store shared data via `self.parent.parameters[key] = value`

### Test Class Pattern

```python
# ============================================================================
# TEST CLASS N: <CLASS NAME>
# ============================================================================

class <TestClassName>(aetest.Testcase):
    """<Description from plan's Test Class section>."""

    @aetest.setup
    def setup(self):
        """Setup test class."""
        self.devices = self.parent.parameters.get("devices", {})
        if not self.devices:
            self.skipped("No devices available")
```

**Test class rules:**
- Class name from the plan's Test Class heading (PascalCase)
- Docstring from the plan's class description
- `@aetest.setup` always gets devices from `self.parent.parameters`
- `@aetest.test` methods map 1:1 to test cases in the plan
- No `@aetest.cleanup` at class level — individual tests handle cleanup via try/finally

### Read-Only Test Pattern

For test cases with Cleanup = "None (read-only test)":

```python
    @aetest.test
    def <test_method_name>(self):
        """<Test ID>: <Test Title>."""
        log_banner("<Test ID>: <Short description>")

        all_passed = True

        for device_name, device in self.devices.items():
            logger.info(f"\nChecking <thing> on {device_name}")

            try:
                # Step 1: <description from plan>
                <api_call>

                # Step 2: <description from plan>
                <verification>

                # Compare with expected
                expected = EXPECTED_<THING>.get(device_name, <default>)
                passed, msg = compare_values(expected, actual, "<field>", device_name)
                logger.info(f"  {msg}")
                if not passed:
                    all_passed = False

            except Exception as exc:
                logger.error(f"Failed to check <thing> on {device_name}: {exc}")
                all_passed = False

        log_test_result("<Test ID>: <Title>", all_passed)
        if not all_passed:
            self.failed("<thing> validation failed")
```

**Read-only test rules:**
- No try/finally (no state to restore)
- Iterates over all devices if plan says "Devices: All"
- Uses `all_passed` accumulator pattern
- Compares against EXPECTED_* constants
- Calls `log_test_result` with the test ID
- Calls `self.failed()` if `all_passed` is False

### Single-Device Test Pattern

For tests targeting specific devices:

```python
    @aetest.test
    def <test_method_name>(self):
        """<Test ID>: <Test Title>."""
        log_banner("<Test ID>: <Short description>")

        <device_var> = self.devices.get("<device_name>")
        if not <device_var>:
            self.skipped("<Device> not available")

        try:
            # Step 1: <description>
            <api_call>

            # Step 2: <description>
            <verification>

            log_test_result("<Test ID>: <Title>", all_passed)
            if not all_passed:
                self.failed("<description>")

        except Exception as exc:
            logger.error(f"Failed: {exc}")
            self.failed(f"<Test> exception: {exc}")
```

### Stateful Test Pattern (try/finally)

For test cases with Cleanup steps:

```python
    @aetest.test
    def <test_method_name>(self):
        """<Test ID>: <Test Title>."""
        log_banner("<Test ID>: <Short description>")

        <device_var> = self.devices.get("<device_name>")
        if not <device_var>:
            self.skipped("<Device> not available")

        try:
            # Step 1: Configure change
            logger.info("Step 1: <description>")
            <configure_api_call>

            # Step 2: Wait for convergence
            wait_with_log(<TIMER_CONSTANT>, "<reason>")

            # Step 3: Verify expected behavior
            logger.info("Step 3: <description>")
            <get_or_verify_api_call>

            all_passed = True
            # ... verification logic ...

            log_test_result("<Test ID>: <Title>", all_passed)
            if not all_passed:
                self.failed("<description>")

        finally:
            # ALWAYS restore state — even if test fails
            logger.info("Cleanup: <description>")

            # Restore each change independently (each in its own try/except)
            try:
                <unconfigure_api_call>
                logger.info("  Restored <thing>")
            except Exception as exc:
                logger.error(f"  Failed to restore <thing>: {exc}")

            # Restore next change
            try:
                <unconfigure_api_call_2>
                logger.info("  Restored <thing_2>")
            except Exception as exc:
                logger.error(f"  Failed to restore <thing_2>: {exc}")

            # Wait for convergence after restoration
            wait_with_log(<TIMER_CONSTANT>, "<reason>")
```

**Stateful test rules:**
- ALWAYS use try/finally — the `finally` block runs even if test fails or raises
- Each cleanup action in its own try/except (one failure shouldn't prevent others)
- Cleanup restores state to pre-test condition
- Wait for convergence after restoration
- Cleanup description comes from the plan's Cleanup field
- Log success/failure of each restoration step

### CommonCleanup Pattern

```python
# ============================================================================
# COMMON CLEANUP
# ============================================================================

class CommonCleanup(aetest.CommonCleanup):
    """<Description>."""

    @aetest.subsection
    def restore_shut_links(self, devices):
        """Bring back up all shut links using interface APIs."""
        log_banner("COMMON CLEANUP: Restoring shut links")

        restored = 0
        for router, interface in LINKS_TO_SHUT:
            if router not in devices:
                continue

            device = devices[router]
            try:
                logger.info(f"Restoring {router}:{interface}")
                unshut_interface(device, interface)

                if verify_interface_state_up(device, interface, max_time=30, check_interval=5):
                    restored += 1
                    logger.info(f"   Verified {router}:{interface} up")
                else:
                    logger.warning(f"   Could not verify {router}:{interface} up")
            except Exception as exc:
                logger.warning(f"Failed to restore {router}:{interface}: {exc}")

        logger.info(f"Restored {restored} interfaces")

        if restored > 0:
            wait_with_log(ADJACENCY_UP_WAIT, "full topology restoration")

    @aetest.subsection
    def disconnect_devices(self, devices):
        """Disconnect from all routers."""
        log_banner("COMMON CLEANUP: Disconnecting")

        for device_name, device in devices.items():
            try:
                if device.is_connected():
                    logger.info(f"Disconnecting from {device_name}")
                    device.disconnect()
            except Exception as exc:
                logger.warning(f"Error disconnecting from {device_name}: {exc}")

        logger.info("All devices disconnected")
```

**CommonCleanup rules:**
- Subsections map 1:1 to plan's CommonCleanup items
- `restore_shut_links` is included if CommonSetup shut links
- `disconnect_devices` is ALWAYS last
- Never fail in cleanup — use logger.warning instead of self.failed
- Unconfiguration subsection is optional (some plans skip it)

### Main Entry Point Pattern

```python
# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    setup_logging()

    parser = argparse.ArgumentParser(
        description="<Plan Title>"
    )
    parser.add_argument(
        "--testbed",
        dest="testbed",
        default="<testbed_file>.yaml",
        help="Path to testbed YAML file (default: <testbed_file>.yaml)",
    )

    args, unknown = parser.parse_known_args()

    logger.info("=" * 80)
    logger.info("<PLAN TITLE UPPERCASE>")
    logger.info("=" * 80)
    logger.info(f"Testbed: {args.testbed}")
    logger.info("=" * 80)

    testbed_obj = loader.load(args.testbed)

    aetest.main(testbed=testbed_obj)
```

**Rules:**
- Default testbed from the plan's Metadata
- Description from the plan's title
- Always use `parse_known_args()` (allows pyATS to pass extra args)

---

## TRANSLATION RULES

### Plan → Code Translation Table

| Plan Element | Python Code |
|-------------|-------------|
| Metadata → Script Output | Output filename |
| Topology → Routers | Device variable names in tests |
| Constants table | Module-level variables |
| Expected Values tables | Module-level dict constants |
| CommonSetup items | `@aetest.subsection` methods |
| CommonCleanup items | `@aetest.subsection` methods |
| Test Class heading | `class <Name>(aetest.Testcase)` |
| Test case → Test ID | Docstring prefix |
| Test case → Title | Docstring + log_banner |
| Test case → Devices | `self.devices.get("<name>")` or iteration |
| Test case → Preconditions | `self.skipped()` guards or assertions |
| Test case → Steps | Sequential code in test method |
| Test case → Expected Results | Assertions / `all_passed` checks |
| Test case → Cleanup | `finally:` block content |
| Test case → APIs Used | Import statements at top of file |
| Test case → Test Class | Which `aetest.Testcase` class contains the method |
| Helper Functions table | Module-level functions |
| API Prerequisites → EXISTS | Normal import |
| API Prerequisites → NEEDED | Comment `# TODO: API not yet available` |

### Step Description → Code Translation

| Plan Step Pattern | Generated Code |
|------------------|----------------|
| "Call `configure_X(device, param)`" | `configure_X(device, param)` |
| "Wait TIMER_NAME for reason" | `wait_with_log(TIMER_NAME, "reason")` |
| "Verify X using `verify_Y()`" | `if verify_Y(device, ...): ... else: all_passed = False` |
| "For each device, call `get_X()`" | `for device_name, device in self.devices.items(): ... get_X(device)` |
| "Compare against Expected Values table" | `expected = EXPECTED_X.get(device_name, ...)` |

### Cleanup → Finally Block Translation

| Plan Cleanup Pattern | Generated Code |
|---------------------|----------------|
| "Restore metric to 10 on R1(swp2)" | `configure_isis_interface_metric(r1, interface='swp2', metric=10, level='level_2')` |
| "Unshut R1(swp1), verify up" | `unshut_interface(r1, "swp1"); verify_interface_state_up(r1, "swp1", ...)` |
| "Wait SPF_WAIT" | `wait_with_log(SPF_WAIT, "<reason>")` |
| "None (read-only test)" | No try/finally block |
| "(use try/finally)" in cleanup | Wrap entire test body in try/finally |

---

## VALIDATION CHECKLIST

Before presenting the generated script for review:

### Pure API Compliance

```
 1. Zero occurrences of device.configure(
 2. Zero occurrences of device.execute(
 3. Zero occurrences of device.parse(
 4. All operations use SDK APIs from genie.libs.sdk.apis.arcos.*
```

### Structure Compliance

```
 5. Module docstring present with usage line
 6. All imports at top of file (no inline imports)
 7. Constants section before helper functions
 8. Helper functions before CommonSetup
 9. Test classes in order from plan
10. CommonCleanup after all test classes
11. Main entry point at bottom
12. Section separator comments (========) between major sections
```

### Test Case Compliance

```
13. Every test case from plan has a corresponding @aetest.test method
14. Every test method docstring starts with the Test ID
15. Every test method calls log_banner with Test ID
16. Every test method calls log_test_result
17. Every stateful test uses try/finally
18. Every cleanup in finally has individual try/except per action
19. Every convergence wait uses wait_with_log with a named constant
20. Every read-only test has no try/finally
```

### Data Compliance

```
21. All EXPECTED_* dicts match the plan's Expected Values tables exactly
22. All timer constants match the plan's Constants table
23. All device names match testbed device names
24. All API function names match actual SDK function names
```

### Code Quality

```
25. No syntax errors (validate with python3 -c "compile(...)")
26. No unused imports
27. Consistent logging style (logger.info, logger.error, logger.warning)
28. Type hints on helper functions
```

---

## COMMON MISTAKES

### DO

- Always include `wait_with_log` and `log_test_result` helpers
- Always use `self.parent.parameters["devices"]` to share devices
- Always use try/finally for stateful tests
- Always wrap each cleanup action in its own try/except
- Always use named constants for timer values
- Always import all APIs at the top of the file
- Always include the main entry point with argparse
- Always use `log_banner` at the start of each test method
- Always call `self.failed()` on test failure (not assert)
- Always use `self.skipped()` when required devices are missing

### DON'T

- Don't use `device.configure()` — use configure APIs
- Don't use `device.execute()` — use get/verify APIs
- Don't use `device.parse()` — use get APIs that wrap parsers
- Don't use `assert` statements — use `self.failed()` or `all_passed` pattern
- Don't hardcode timer values — reference named constants
- Don't use inline imports — put all imports at top
- Don't forget the section separator comments
- Don't generate tests not in the plan — strict 1:1 mapping
- Don't skip cleanup in finally blocks — always attempt restoration
- Don't fail in CommonCleanup — use logger.warning instead

---

## REFERENCE TABLE: Existing Test Scripts

| Script | Type | Feature(s) | Lines | Test Classes | Pattern Notes |
|--------|------|-----------|-------|-------------|---------------|
| **test_isis_sanity.py** | Feature | ISIS, Interface, StaticRouting | 1471 | 3 classes, 12+ tests | Gold standard: try/finally cleanup, parallel_api, NetworkConfigurator |

All scripts at: `arcos_pyats_examples/`

---

## EXAMPLE: Plan-to-Script Mapping

Given this test plan excerpt:

```markdown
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
- **Cleanup**: Restore metric to 10 on R1(swp2) and R4(swp2), wait SPF_WAIT (use try/finally)
- **APIs Used**: `configure_isis_interface_metric`, `get_isis_route`
```

Generates this code:

```python
    @aetest.test
    def test_failover_metric_validate_path_change(self):
        """TC 101.3: Increase metric on R1-R4 link to break ECMP."""
        log_banner("TC 101.3: Failover - Metric Validate Path Change")

        r1 = self.devices.get("rtr1")
        r4 = self.devices.get("rtr4")
        if not r1 or not r4:
            self.skipped("R1 or R4 not available")

        try:
            # Step 1: Set metric 50 on R1(swp2)
            logger.info("Setting metric 50 on R1-R4 link")
            configure_isis_interface_metric(
                r1, interface='swp2', metric=50, level='level_2'
            )

            # Step 2: Set metric 50 on R4(swp2)
            configure_isis_interface_metric(
                r4, interface='swp2', metric=50, level='level_2'
            )

            # Step 3: Wait for SPF convergence
            wait_with_log(SPF_WAIT, "SPF convergence")

            # Step 4: Verify single path via R2
            logger.info("Verifying single path to R5 via R2")
            route = get_isis_route(r1, '5.5.5.5/32')

            if not route:
                logger.error("Route to 5.5.5.5/32 not found after metric change")
                self.failed("Route disappeared after metric change")

            next_hops = get_route_next_hops(route)
            nh_count = len(next_hops)

            # Step 5: Verify exactly 1 next-hop via swp1
            all_passed = True
            if nh_count != 1:
                logger.error(f"Expected 1 next-hop after metric change, found {nh_count}")
                all_passed = False

            single_nh = next_hops[0] if next_hops else {}
            nh_intf = single_nh.get("outgoing_interface", "")
            if "swp1" not in nh_intf:
                logger.error(f"Expected next-hop via swp1, got {nh_intf}")
                all_passed = False
            else:
                logger.info(f"Single path via {nh_intf} (R2)")

            log_test_result("TC 101.3: Metric Manipulation", all_passed)
            if not all_passed:
                self.failed("Metric manipulation validation failed")

        finally:
            # ALWAYS restore metric — even if test fails
            logger.info("Restoring metric to 10")

            try:
                configure_isis_interface_metric(
                    r1, interface='swp2', metric=10, level='level_2'
                )
                logger.info("  R1 metric restored")
            except Exception as exc:
                logger.error(f"  Failed to restore R1 metric: {exc}")

            try:
                configure_isis_interface_metric(
                    r4, interface='swp2', metric=10, level='level_2'
                )
                logger.info("  R4 metric restored")
            except Exception as exc:
                logger.error(f"  Failed to restore R4 metric: {exc}")

            wait_with_log(SPF_WAIT, "ECMP restoration")
```

---

## FINAL CHECKLIST

Before writing the generated script to disk:

1. All 28 validation checks pass
2. Script is a complete, runnable Python file
3. Pure API compliance verified (zero device.* calls)
4. Every test case from the plan has a method in the script
5. Every stateful test uses try/finally cleanup
6. All timer constants defined and used (no hardcoded values)
7. All expected values match the plan's tables
8. Syntax check passes: `python3 -c "compile(open(f).read(), f, 'exec')"`
9. File written to `arcos_pyats_examples/<script_output from plan>`

---

*Part of the ArcOS pyATS Orchestrator System*
