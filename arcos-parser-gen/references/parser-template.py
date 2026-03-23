"""ArcOS <FEATURE> parsers using OpenConfig JSON output.

Parsers for Arrcus ArcOS <FEATURE> commands using OpenConfig-based JSON format.

CONVENTIONS (mandatory for all arcOS parsers):
1. ALL fields in schema must be Optional()
2. Field names KEEP hyphens from JSON (Convention 1) — do NOT convert to underscores
3. Flatten state/config wrappers (don't include in output hierarchy)
4. Strip ALL namespace prefixes from keys AND values
5. Use Or(str, int) for fields that can be either type on live devices
6. Every {variable} in cli_command MUST match a cli() parameter name
"""

import logging
from typing import Any as TypeAny, Dict, List, Optional as TypeOptional

from genie.metaparser import MetaParser
from genie.metaparser.util.schemaengine import Any, Optional, Or
from genie.metaparser.util.exceptions import SchemaEmptyParserError

# Import constants and utilities specific to arcOS
from genie.libs.parser.arcos.constants import (
    ARCOS_ISIS_AUGMENTS,  # if needed
    OPENCONFIG_NETWORK_INSTANCES,  # if needed
    DEFAULT_INSTANCE,
    # ARCOS_RIB,  # for RIB parsers
)
from genie.libs.parser.arcos.utils import load_json_robust, validate_input

logger = logging.getLogger(__name__)


# ============================================================================
# KNOWN PREFIXES TO STRIP (from both keys and values)
# ============================================================================

# Value prefixes (type namespaces on JSON values)
_PREFIX_OC_TYPES = "openconfig-types:"
_PREFIX_OC_POLICY = "openconfig-policy-types:"
# Add more as needed for the feature


def _strip_ns(value: str) -> str:
    """Strip known OpenConfig namespace prefixes from a string value."""
    if not isinstance(value, str):
        return value
    for prefix in (_PREFIX_OC_TYPES, _PREFIX_OC_POLICY):
        if value.startswith(prefix):
            return value[len(prefix):]
    return value


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

# === Option A: Protocol hierarchy (ISIS, BGP, etc.) ===
def _get_protocol_data(json_output: Dict, protocol_key: str = "isis") -> list:
    """Navigate to protocol data across all network instances.

    Returns a list of (ni_name, protocol_instance_name, protocol_data) tuples.
    Use for features under: network-instance → protocols → protocol → <feature>
    """
    result = []
    data = json_output.get("data", {})
    ni_container = data.get(OPENCONFIG_NETWORK_INSTANCES, {})

    for ni in ni_container.get("network-instance", []):
        ni_name = ni.get("name")
        if not ni_name:
            continue
        for protocol in ni.get("protocols", {}).get("protocol", []):
            proto_name = protocol.get("name", DEFAULT_INSTANCE)
            if protocol_key in protocol:
                result.append((ni_name, proto_name, protocol[protocol_key]))

    return result


# === Option B: Non-protocol hierarchy (RIB, FIB, etc.) ===
# Use when feature has its own container directly under network-instance.
# Example: network-instance → arcos-rib:rib[]
#
# def _get_rib_data(json_output, network_instance, af):
#     """Navigate to RIB array for a given NI and AF."""
#     data = json_output.get("data", {})
#     ni_container = data.get(OPENCONFIG_NETWORK_INSTANCES, {})
#     for ni in ni_container.get("network-instance", []):
#         if ni.get("name") != network_instance:
#             continue
#         for rib in ni.get(ARCOS_RIB, []):
#             if af_match in rib.get("address-family", ""):
#                 return [rib]
#     return []


# === Auto-detection helper (see Lesson 3 in SKILL.md) ===
# Use when pyats parse may not pass all expected kwargs.
#
# def _detect_af_from_json(json_output, network_instance):
#     """Auto-detect address-family from JSON response."""
#     ...


# ============================================================================
# SCHEMA DEFINITIONS
# ============================================================================

class Show<CommandName>Schema(MetaParser):
    """Schema for ArcOS ``show <command>`` output.

    CONVENTIONS APPLIED:
    - All fields are Optional()
    - Field names KEEP hyphens (Convention 1)
    - state/config wrappers are flattened
    - Namespace prefixes stripped from keys and values
    - Or(str, int) for ambiguous-type fields
    """

    schema = {
        # === Protocol hierarchy example ===
        "network-instance": {
            Any(): {                              # network instance name
                "<protocol>": {
                    Any(): {                      # protocol instance name
                        Optional("<container>"): {   # flattened — no "state" wrapper
                            Optional("field-one"): str,      # KEEPS hyphen
                            Optional("field-two"): int,      # KEEPS hyphen
                            Optional("augmented-field"): str, # prefix stripped, keeps hyphen
                        }
                    }
                }
            }
        }

        # === Non-protocol hierarchy example (RIB/FIB) ===
        # "network-instance": {
        #     Any(): {
        #         Optional("address-family"): str,
        #         Optional("entries"): {
        #             Any(): {  # prefix key
        #                 Optional("prefix"): str,
        #                 Optional("next-hops"): {
        #                     Any(): {
        #                         Optional("next-hop"): Or(str, int),  # IP or NH-ID!
        #                         Optional("pathid"): Or(str, int),
        #                         Optional("nhid"): Or(str, int),
        #                     }
        #                 },
        #             }
        #         },
        #     }
        # }
    }


# ============================================================================
# PARSER IMPLEMENTATION
# ============================================================================

class Show<CommandName>(Show<CommandName>Schema):
    """Parser for ArcOS ``show <command>`` (JSON format).

    Command pattern::

        show <command> | display json
    """

    # === Single command (simple case) ===
    cli_command = "show <command>"

    # === Multi-command variants (when command has AF/type variations) ===
    # CRITICAL: Every {variable} MUST be a cli() parameter!
    # cli_command = [
    #     "show network-instance {network_instance} rib IPV4 ipv4-entries",
    #     "show network-instance {network_instance} rib IPV4 ipv4-entries entry {prefix}",
    #     "show network-instance {network_instance} rib IPV6 ipv6-entries",
    #     "show network-instance {network_instance} rib IPV6 ipv6-entries entry {prefix}",
    # ]

    def cli(self, output: TypeOptional[str] = None) -> Dict[str, TypeAny]:
        """Parse ArcOS show <command> JSON output.

        Args:
            output: Optional pre-captured JSON output. If None, device.execute()
                   will be called to run the show command.

        Returns:
            Dictionary matching the schema.
        """
        if output is None:
            cmd = f"{self.cli_command} | display json | nomore"
            logger.debug("Executing command: %s", cmd)
            output = self.device.execute(cmd)

        logger.debug("Parsing ArcOS <command> JSON output")

        parsed_json = load_json_robust(output)

        # === Protocol hierarchy navigation ===
        protocol_entries = _get_protocol_data(parsed_json, protocol_key="<protocol>")

        result: Dict[str, TypeAny] = {"network-instance": {}}

        for ni_name, proto_name, proto_data in protocol_entries:
            ni_dict = result["network-instance"].setdefault(ni_name, {})
            proto_dict = ni_dict.setdefault("<protocol>", {}).setdefault(proto_name, {})

            # FLATTEN: Access state wrapper but don't include it in output
            container = proto_data.get("<container>", {})
            state = container.get("state", {})

            # Build the flattened output — keys KEEP hyphens
            container_dict = {}

            for json_key in ("field-one", "field-two"):
                if json_key in state:
                    val = state[json_key]
                    val = _strip_ns(val) if isinstance(val, str) else val
                    container_dict[json_key] = val  # key KEEPS hyphen

            if container_dict:
                proto_dict["<container>"] = container_dict

        if not result.get("network-instance"):
            raise SchemaEmptyParserError("No data found")

        return result
