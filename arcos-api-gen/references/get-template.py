"""ArcOS {FeatureDisplay} get APIs.

High-level helpers built on top of the upstream ArcOS {FeatureDisplay} parser
``genie.libs.parser.arcos.show_{feature}.Show{Feature}``.

These functions wrap ``device.parse("show {feature} ...")`` and return
simplified dictionaries for common use cases.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
import logging
from genie.metaparser.util.exceptions import SchemaEmptyParserError
from unicon.core.errors import SubCommandFailure

log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Helpers (private — not exported in __init__.py)
# ---------------------------------------------------------------------------

def _safe_get_{feature}(
    data: Dict[str, Any], ni: str = "default", instance: str = "default"
) -> Dict[str, Any]:
    """Helper to navigate to {feature} instance data.

    Args:
        data: Full parsed output from device.parse().
        ni: Network instance name.
        instance: {Feature} instance name.

    Returns:
        Dict with {feature} instance data, or empty dict if not found.
    """

    ni_root = data.get("network-instance", {}).get(ni, {})
    feature_root = ni_root.get("{feature}", {})
    return feature_root.get(instance, {}) or {}


def _parse_{feature}(device, filter_param: Optional[str] = None) -> Dict[str, Any]:
    """Internal helper to run the ArcOS Show{Feature} parser via device.parse.

    Args:
        device: pyATS device object.
        filter_param: Optional filter parameter for the show command.

    Returns:
        Parsed dict, or empty dict on error.
    """

    try:
        if filter_param:
            parsed = device.parse(f"show {feature} {filter_param}")
        else:
            parsed = device.parse("show {feature}")
    except SchemaEmptyParserError:
        return {}
    except Exception as exc:  # pragma: no cover - defensive
        log.error("Failed to parse ArcOS show {feature}: %s", exc)
        return {}

    return parsed or {}


# ---------------------------------------------------------------------------
# Get APIs (public — exported in __init__.py)
# ---------------------------------------------------------------------------

def get_{feature}_{thing}(
    device,
    filter_param: Optional[str] = None,
    instance: str = "default",
) -> Dict[str, Any]:
    """Get {feature} {description} on ArcOS.

    Uses the upstream ArcOS {Feature} parser via
    ``device.parse("show {feature} ...")``.

    Args:
        device: pyATS device object.
        filter_param: Optional {description} filter.
        instance: {Feature} instance name (default: "default").

    Returns:
        Dict with {description of structure}.
        Returns empty dict if no data found or on error.
    """

    try:
        cmd = f"show network-instance * protocol {PROTO} {instance} {thing}"
        log.debug(f"get_{feature}_{thing}: executing command: {cmd}")
        parsed = device.parse(cmd)

        data = _safe_get_{feature}(parsed, ni="default", instance=instance)
        log.debug(f"get_{feature}_{thing}: found data")

    except SchemaEmptyParserError:
        log.debug("get_{feature}_{thing}: SchemaEmptyParserError - no data found")
        data = {}
    except SubCommandFailure as exc:
        log.debug(f"get_{feature}_{thing}: SubCommandFailure - {exc}")
        data = {}
    except Exception as exc:  # pragma: no cover - defensive
        log.warning(f"get_{feature}_{thing}: Unexpected exception - {exc}")
        import traceback
        log.warning(f"Traceback: {traceback.format_exc()}")
        data = {}

    # Apply filters if provided
    if filter_param and data:
        filtered = data.get(filter_param, {})
        return filtered if isinstance(filtered, dict) else {}

    return data


def get_{feature}_{scalar}(device, target: str, instance: str = "default") -> Optional[str]:
    """Get {description} for a specific {item}.

    Args:
        device: pyATS device object.
        target: Target {item} to look up.
        instance: {Feature} instance name (default: "default").

    Returns:
        Value string, or None if the {item} is not found.
    """

    data = get_{feature}_{thing}(device, instance=instance)
    item_data = data.get(target)
    if not item_data:
        return None
    return item_data.get("{field_name}")


def is_{feature}_{thing}_present(
    device, target: str, instance: str = "default"
) -> bool:
    """Check if {feature} {thing} is present.

    Args:
        device: pyATS device object.
        target: Target to check for.
        instance: {Feature} instance name (default: "default").

    Returns:
        True if present, False otherwise.
    """

    data = get_{feature}_{thing}(device, instance=instance)
    return target in data


# ---------------------------------------------------------------------------
# Pattern 4: Filtered Dict Get (returns one item from a collection)
# ---------------------------------------------------------------------------

def get_{feature}_{item}(
    device,
    target: str,
    instance: str = "default",
) -> Optional[Dict[str, Any]]:
    """Get a specific {item} from {feature}.

    Uses the upstream ArcOS {Feature} parser via
    ``device.parse("show {feature} ...")``.

    Args:
        device: pyATS device object.
        target: {Item} identifier to look up (e.g., "ethernet-1/1").
        instance: {Feature} instance name (default: "default").

    Returns:
        Dict with {item} info, or None if not found.
    """

    try:
        parsed = device.parse(
            f"show network-instance default protocol {PROTO} {instance} {thing}"
        )
    except SchemaEmptyParserError:
        log.debug("No {thing} data found for %s", target)
        return None
    except Exception as exc:  # pragma: no cover - defensive
        log.error("Failed to get {feature} {item} for %s: %s", target, exc)
        return None

    feature_data = _safe_get_{feature}(parsed, ni="default", instance=instance)
    items = feature_data.get("{collection_key}", {})
    return items.get(target)


# ---------------------------------------------------------------------------
# Pattern 5a: Count Get — simple flat collection
# ---------------------------------------------------------------------------

def get_{feature}_{thing}_count(
    device,
    instance: str = "default",
) -> int:
    """Get count of {thing} in {feature}.

    Args:
        device: pyATS device object.
        instance: {Feature} instance name (default: "default").

    Returns:
        int: Number of {thing}, or 0 if none found.
    """

    try:
        parsed = device.parse(
            f"show network-instance default protocol {PROTO} {instance} {thing}"
        )
    except SchemaEmptyParserError:
        log.debug("No {thing} found for count")
        return 0
    except Exception as exc:  # pragma: no cover - defensive
        log.error("Failed to get {feature} {thing} count: %s", exc)
        return 0

    feature_data = _safe_get_{feature}(parsed, ni="default", instance=instance)
    items = feature_data.get("{collection_key}", {})
    return len(items)


# ---------------------------------------------------------------------------
# Pattern 5b: Count Get — nested traversal
# ---------------------------------------------------------------------------

def get_{feature}_{thing}_count(
    device,
    instance: str = "default",
    filter_param: Optional[str] = None,
) -> int:
    """Get count of {thing} across nested levels in {feature}.

    Args:
        device: pyATS device object.
        instance: {Feature} instance name (default: "default").
        filter_param: Optional filter (e.g., interface name).

    Returns:
        int: Total count of {thing}, or 0 if none found.
    """

    data = get_{feature}_{parent}(device, instance=instance, filter_param=filter_param)
    containers = data.get("{top_key}", {})

    count = 0
    for container_data in containers.values():
        for level_data in container_data.get("{nested_key}", {}).values():
            items = level_data.get("{items_key}", {})
            count += len(items)

    return count
