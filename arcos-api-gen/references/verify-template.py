"""ArcOS {FeatureDisplay} verify APIs.

Verification helpers built on top of the ArcOS {FeatureDisplay} get APIs in
``genie.libs.sdk.apis.arcos.{feature}.get``.

These functions typically poll the device for a bounded amount of time
and return a boolean result.
"""

from __future__ import annotations

import logging
from typing import Optional

from genie.utils.timeout import Timeout

from genie.libs.sdk.apis.arcos.{feature}.get import (
    get_{feature}_{thing},
    is_{feature}_{thing}_present,
)

log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# State verification
# ---------------------------------------------------------------------------

def verify_{feature}_{thing}(
    device,
    expected_value: str,
    instance: str = "default",
    max_time: int = 60,
    check_interval: int = 10,
) -> bool:
    """Verify {feature} {description} reaches expected state.

    This uses :func:`get_{feature}_{thing}` to poll the device.

    Args:
        device: pyATS device object.
        expected_value: Expected state value (case-insensitive).
        instance: {Feature} instance name (default: "default").
        max_time: Maximum time to wait (seconds).
        check_interval: Poll interval (seconds).

    Returns:
        True if the {thing} reaches the expected state within the
        timeout, False otherwise.
    """

    timeout = Timeout(max_time, check_interval)
    expected_value = expected_value.upper()

    while timeout.iterate():
        try:
            value: Optional[str] = get_{feature}_{thing}(device, instance=instance)
        except Exception as exc:  # pragma: no cover - defensive
            log.error("get_{feature}_{thing} failed: %s", exc)
            value = None

        log.debug(
            "verify_{feature}_{thing}(): current=%s, expected=%s",
            value,
            expected_value,
        )

        if value is not None and str(value).upper() == expected_value:
            return True

        timeout.sleep()

    return False


# ---------------------------------------------------------------------------
# Presence verification
# ---------------------------------------------------------------------------

def verify_{feature}_{thing}_present(
    device,
    target: str,
    instance: str = "default",
    max_time: int = 60,
    check_interval: int = 10,
) -> bool:
    """Verify that {feature} {thing} is present.

    Args:
        device: pyATS device object.
        target: Target to wait for.
        instance: {Feature} instance name (default: "default").
        max_time: Maximum time to wait (seconds).
        check_interval: Poll interval (seconds).

    Returns:
        True if present within the timeout, False otherwise.
    """

    timeout = Timeout(max_time, check_interval)

    while timeout.iterate():
        try:
            present = is_{feature}_{thing}_present(
                device, target=target, instance=instance,
            )
        except Exception as exc:  # pragma: no cover - defensive
            log.error("is_{feature}_{thing}_present failed for %s: %s", target, exc)
            present = False

        log.debug("verify_{feature}_{thing}_present(%s): present=%s", target, present)

        if present:
            return True

        timeout.sleep()

    return False


def verify_{feature}_{thing}_not_present(
    device,
    target: str,
    instance: str = "default",
    max_time: int = 60,
    check_interval: int = 10,
) -> bool:
    """Verify that {feature} {thing} is NOT present.

    This is the logical negation of :func:`verify_{feature}_{thing}_present`.
    """

    timeout = Timeout(max_time, check_interval)

    while timeout.iterate():
        try:
            present = is_{feature}_{thing}_present(
                device, target=target, instance=instance,
            )
        except Exception as exc:  # pragma: no cover - defensive
            log.error("is_{feature}_{thing}_present failed for %s: %s", target, exc)
            present = True  # Assume present on error (safe for not_present check)

        log.debug("verify_{feature}_{thing}_not_present(%s): present=%s", target, present)

        if not present:
            return True

        timeout.sleep()

    return False
