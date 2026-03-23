# arcos-json-collector — Skill v2.0

**Purpose:** Collect `| display json | nomore` CLI outputs from ArcOS lab devices using a single unified script driven by YAML command config files.

**Trigger:** When a user needs to collect JSON CLI outputs from ArcOS lab devices for parser development.

---

## OVERVIEW

A single collection script (`orchestrator/collect_outputs.py`) reads commands from YAML config files and collects their JSON outputs from ArcOS devices. Each feature gets its own YAML config file in `orchestrator/cli_commands/`.

**Architecture:**
```
orchestrator/
├── collect_outputs.py              ← Single unified collection script
├── cli_commands/
│   ├── rib_commands.yaml           ← RIB command definitions
│   ├── fib_commands.yaml           ← FIB command definitions
│   └── {feature}_commands.yaml     ← Add new features here
└── cli_outputs/
    ├── rib/{device_name}/*.json    ← Collected outputs (by feature/device)
    └── fib/{device_name}/*.json
```

---

## YAML CONFIG FORMAT

Each feature has a YAML file in `orchestrator/cli_commands/`:

```yaml
# {feature}_commands.yaml
feature: rib                                    # Feature identifier
output_dir: orchestrator/cli_outputs/rib        # Base output directory

commands:
  - id: R1                                      # Short ID for filtering
    command: "show network-instance default rib IPV4 ipv4-entries"
    filename: rib_ipv4_entries                   # Output filename (without .json)
    description: "All IPv4 RIB entries"          # Human-readable description

  - id: R2
    command: "show network-instance default rib IPV4 ipv4-entries entry 10.20.0.0/24"
    filename: rib_ipv4_entry_single
    description: "Single IPv4 RIB entry (update prefix to match your device)"
```

### Required fields per command

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique short identifier (e.g., R1, F1, B1) |
| `command` | string | Full CLI command **without** `\| display json \| nomore` |
| `filename` | string | Output filename without `.json` extension |

### Optional fields

| Field | Type | Description |
|-------|------|-------------|
| `description` | string | What this output contains |

---

## SCRIPT USAGE

### Basic usage — collect one feature from default device

```bash
cd arcos_pyats_workspace
python orchestrator/collect_outputs.py \
    --testbed arcos_pyats_examples/testbed.yaml \
    --config orchestrator/cli_commands/rib_commands.yaml
```

### Specify device

```bash
python orchestrator/collect_outputs.py \
    --testbed arcos_pyats_examples/testbed.yaml \
    --config orchestrator/cli_commands/rib_commands.yaml \
    --device rtr2
```

### Collect from ALL devices in testbed

```bash
python orchestrator/collect_outputs.py \
    --testbed arcos_pyats_examples/testbed.yaml \
    --config orchestrator/cli_commands/rib_commands.yaml \
    --all-devices
```

### Multiple config files in one run

```bash
python orchestrator/collect_outputs.py \
    --testbed arcos_pyats_examples/testbed.yaml \
    --config orchestrator/cli_commands/rib_commands.yaml \
             orchestrator/cli_commands/fib_commands.yaml
```

### Filter by specific command IDs

```bash
python orchestrator/collect_outputs.py \
    --testbed arcos_pyats_examples/testbed.yaml \
    --config orchestrator/cli_commands/rib_commands.yaml \
    --commands R1,R3,R5
```

### Filter by feature (when using multiple configs)

```bash
python orchestrator/collect_outputs.py \
    --testbed arcos_pyats_examples/testbed.yaml \
    --config orchestrator/cli_commands/rib_commands.yaml \
             orchestrator/cli_commands/fib_commands.yaml \
    --feature rib
```

---

## CLI OPTIONS

| Option | Required | Default | Description |
|--------|----------|---------|-------------|
| `--testbed` | Yes | — | Path to pyATS testbed YAML |
| `--config` | Yes | — | One or more YAML command config files |
| `--device` | No | First device | Device name from testbed |
| `--all-devices` | No | False | Collect from every device in testbed |
| `--commands` | No | All | Comma-separated command IDs (e.g., R1,R3,F1) |
| `--feature` | No | All | Filter configs by feature name |
| `--output-base` | No | From YAML | Override base output directory |

Note: `--device` and `--all-devices` are mutually exclusive.

---

## OUTPUT LAYOUT

```
orchestrator/cli_outputs/{feature}/{device_name}/
├── INDEX.md                    ← Collection summary
├── {filename}.json             ← Valid JSON output
├── {filename}.raw.txt          ← Raw output (if JSON parsing failed)
└── {filename}.json             ← Empty marker (if command returned nothing)
```

Organized as **feature → device** so that:
- Single-device collections land in `cli_outputs/rib/rtr1/`
- Multi-device collections create `cli_outputs/rib/rtr1/`, `cli_outputs/rib/rtr2/`, etc.

---

## ADDING A NEW FEATURE

To collect outputs for a new feature (e.g., BGP):

1. Create `orchestrator/cli_commands/bgp_commands.yaml`
2. Define the feature name, output_dir, and command list
3. Run: `python orchestrator/collect_outputs.py --testbed testbed.yaml --config orchestrator/cli_commands/bgp_commands.yaml`

### Template

```yaml
feature: bgp
output_dir: orchestrator/cli_outputs/bgp

commands:
  - id: B1
    command: "show network-instance default protocol BGP default neighbor"
    filename: bgp_neighbors
    description: "All BGP neighbors"

  - id: B2
    command: "show network-instance default protocol BGP default neighbor 10.20.0.20"
    filename: bgp_neighbor_single
    description: "Single BGP neighbor"
```

---

## VALIDATION RULES

1. Script appends `| display json | nomore` to every command automatically
2. Every output is validated as parseable JSON (`json.loads`)
3. Empty outputs saved with `{"_empty": true, "_command": "..."}` marker
4. Invalid JSON saved as `.raw.txt` for debugging
5. INDEX.md generated per feature/device with OK/EMPTY/FAILED status
6. Script handles connection failures and timeouts gracefully
7. Exit code 1 if any commands failed

---

## RECOMMENDED WORKFLOW

1. **First pass — collect "all entries" commands** (R1, R3, R5, R7, F1, F3, etc.)
2. **Review output** to find real prefixes, labels, nexthop-ids on your device
3. **Update YAML** — change single-entry commands (R2, R4, etc.) with actual values
4. **Second pass — collect updated entries** using `--commands R2,R4,R6,R8`
5. **Feed samples into arcos-parser-gen** to propose parser schema

---

## EXISTING YAML CONFIGS

| Config File | Feature | Commands | IDs |
|-------------|---------|----------|-----|
| `cli_commands/rib_commands.yaml` | RIB | 8 | R1–R8 |
| `cli_commands/fib_commands.yaml` | FIB | 12 | F1–F12 |

---

*Part of the ArcOS pyATS Orchestrator System*
