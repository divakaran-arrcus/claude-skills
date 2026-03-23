#!/usr/bin/env python3
"""
Native ArcOS {FeatureDisplay} configuration plugin for Genie.

Implements device-specific DeviceAttributes for ArcOS routers.
Handles {feature} configuration including: {brief list of what it configures}.
"""

from abc import ABC
import logging

from genie.decorator import managedattribute
from genie.conf.base.attributes import AttributesHelper
from genie.conf.base.cli import CliConfigBuilder
from genie.conf.base.config import CliConfig

logger = logging.getLogger(__name__)


class {FeatureName}(ABC):
    """ArcOS-specific {FeatureDisplay} implementation for Genie."""

    class DeviceAttributes(ABC):
        """Device-level {FeatureDisplay} attributes for ArcOS."""

        # --- Managed Attributes ---

        # {ATTRIBUTE_BLOCK}: Replace with actual managedattribute declarations
        # Example:
        # description = managedattribute(
        #     name='description',
        #     default=None,
        #     type=(None, managedattribute.test_istype(str)),
        #     doc='Feature description'
        # )

        def build_config(self, apply=True, attributes=None, unconfig=False,
                         **kwargs):
            """Build {feature} configuration for ArcOS device.

            Args:
                apply: If True, apply config to device. If False, return config.
                attributes: AttributesHelper object with configuration attributes.
                unconfig: If True, build unconfiguration commands.

            Returns:
                CliConfig object or None (if apply=True).
            """
            assert not kwargs, f"Unexpected kwargs: {kwargs}"
            attributes = AttributesHelper(self, attributes)
            configurations = CliConfigBuilder(unconfig=unconfig)

            # Get network instance name
            instance_name = getattr(
                self.device, 'custom', {}
            ).get('instance_name', 'default')

            if unconfig:
                # Unconfiguration: CliConfigBuilder prepends 'no' automatically
                # {UNCONFIG_LINES}
                pass
            else:
                # Normal configuration
                # {CONFIG_LINES}
                #
                # Example patterns:
                #
                # Simple value:
                #   value = attributes.value('attribute_name')
                #   if value is not None:
                #       configurations.append_line(f'command {value}')
                #
                # With network-instance context:
                #   with configurations.submode_context(
                #       f'network-instance {instance_name}'
                #   ):
                #       configurations.append_line(f'config-line {value}')
                pass

            if apply:
                if configurations:
                    self.device.configure(
                        str(configurations), fail_invalid=True
                    )
            else:
                return CliConfig(
                    device=self.device,
                    unconfig=unconfig,
                    cli_config=configurations,
                )

        def build_unconfig(self, apply=True, attributes=None, **kwargs):
            """Build unconfiguration for {FeatureDisplay}."""
            return self.build_config(
                apply=apply,
                attributes=attributes,
                unconfig=True,
                **kwargs,
            )
