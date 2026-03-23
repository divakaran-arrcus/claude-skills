"""Common configure functions for {FeatureDisplay} on ArcOS

This module provides high-level helper APIs to configure and unconfigure
{feature_display} on ArcOS devices using pyATS/Genie and Unicon.

APIs:
- configure_{feature}_{thing}()
- unconfigure_{feature}_{thing}()
"""

# Python
import logging

# Unicon
from unicon.core.errors import SubCommandFailure

log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Helpers (private — not exported in __init__.py)
# ---------------------------------------------------------------------------

def _build_{feature}_context(network_instance='default', protocol_instance='default'):
    """Helper to build {feature} configuration context path.

    Args:
        network_instance (str, optional): Network instance name. Defaults to 'default'.
        protocol_instance (str, optional): Protocol instance name. Defaults to 'default'.

    Returns:
        str: Configuration context path

    Example:
        >>> _build_{feature}_context('default', '{feature}1')
        'network-instance default protocol {PROTO} {feature}1'
    """
    return f'network-instance {network_instance} protocol {PROTO} {protocol_instance}'


# ---------------------------------------------------------------------------
# Configure APIs
# ---------------------------------------------------------------------------

def configure_{feature}_{thing}(device, param1, param2=None,
                                network_instance='default',
                                protocol_instance='default'):
    """Configure {feature} {description}.

    Args:
        device (obj): Device object
        param1 (str): {description}
        param2 (str, optional): {description}. Defaults to None.
        network_instance (str, optional): Network instance name. Defaults to 'default'.
        protocol_instance (str, optional): Protocol instance name. Defaults to 'default'.

    Returns:
        None

    Raises:
        SubCommandFailure: Failed to configure {feature} {thing}

    Example:
        >>> configure_{feature}_{thing}(device, 'value1')
    """

    log.info(
        f"Configuring {feature} {thing} {param1} on {device.name} "
        f"(network-instance: {network_instance})"
    )

    context = _build_{feature}_context(network_instance, protocol_instance)
    config = [
        context,
        f'{cli_command} {param1}',
        '!'
    ]

    try:
        device.configure(config)
    except SubCommandFailure as e:
        raise SubCommandFailure(
            f"Could not configure {feature} {thing} {param1} on {device.name}. "
            f"Error:\n{e}"
        )


def unconfigure_{feature}_{thing}(device, network_instance='default',
                                  protocol_instance='default'):
    """Remove {feature} {description}.

    Args:
        device (obj): Device object
        network_instance (str, optional): Network instance name. Defaults to 'default'.
        protocol_instance (str, optional): Protocol instance name. Defaults to 'default'.

    Returns:
        None

    Raises:
        SubCommandFailure: Failed to remove {feature} {thing}

    Example:
        >>> unconfigure_{feature}_{thing}(device)
    """

    log.info(
        f"Removing {feature} {thing} from {device.name} "
        f"(network-instance: {network_instance})"
    )

    context = _build_{feature}_context(network_instance, protocol_instance)
    config = [
        context,
        f'no {cli_command}',
        '!'
    ]

    try:
        device.configure(config)
    except SubCommandFailure as e:
        raise SubCommandFailure(
            f"Could not remove {feature} {thing} from {device.name}. "
            f"Error:\n{e}"
        )
