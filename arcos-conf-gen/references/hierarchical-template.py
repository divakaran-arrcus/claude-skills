#!/usr/bin/env python3
"""
Native ArcOS {FeatureDisplay} configuration plugin for Genie.

Implements device-specific DeviceAttributes for ArcOS routers.
Handles {feature} configuration with {ChildName} hierarchy.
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

        # --- Device-Level Managed Attributes ---
        # {DEVICE_ATTRIBUTE_BLOCK}

        def build_config(self, apply=True, attributes=None, unconfig=False,
                         **kwargs):
            """Build {feature} configuration for ArcOS device."""
            assert not kwargs, f"Unexpected kwargs: {kwargs}"
            attributes = AttributesHelper(self, attributes)
            configurations = CliConfigBuilder(unconfig=unconfig)

            # Get network instance and protocol instance
            instance_name = getattr(
                self.device, 'custom', {}
            ).get('instance_name', 'default')
            pid = attributes.value('pid') or 'default'

            if unconfig:
                # Unconfiguration: remove entire protocol block
                configurations.append_line(
                    f'network-instance {instance_name} '
                    f'protocol {PROTO} {pid}'
                )
            else:
                with configurations.submode_context(
                    f'network-instance {instance_name}'
                ):
                    with configurations.submode_context(
                        f'protocol {PROTO} {pid}'
                    ):
                        # Device-level configuration
                        # {DEVICE_CONFIG_LINES}

                        # Delegate to child attributes
                        for sub, child_attributes in \
                                attributes.mapping_values(
                                    '{child}_attr', sort=True
                                ):
                            child_config = sub.build_config(
                                apply=False,
                                attributes=child_attributes,
                                unconfig=unconfig,
                            )
                            if child_config:
                                configurations.append_block(child_config)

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

        class {ChildName}Attributes(ABC):
            """Per-{child} {FeatureDisplay} attributes for ArcOS."""

            # --- Child Managed Attributes ---
            # {CHILD_ATTRIBUTE_BLOCK}
            #
            # Example:
            # metric = managedattribute(
            #     name='metric',
            #     default=None,
            #     type=(None, managedattribute.test_istype(int)),
            #     doc='Metric value for this {child}'
            # )

            def build_config(self, apply=False, attributes=None,
                             unconfig=False, **kwargs):
                """Build configuration for a specific {child}."""
                assert not kwargs, f"Unexpected kwargs: {kwargs}"
                attributes = AttributesHelper(self, attributes)
                configurations = CliConfigBuilder(unconfig=unconfig)

                # Get child identifier
                child_id = self.{CHILD_ID_ATTR}

                with configurations.submode_context(
                    f'{CONTEXT_CMD} {child_id}'
                ):
                    # Configuration lines (works for both config and unconfig
                    # because CliConfigBuilder handles 'no' prefix when
                    # unconfig=True)
                    # {CHILD_CONFIG_LINES}
                    #
                    # Example:
                    # metric = attributes.value('metric')
                    # if metric is not None:
                    #     configurations.append_line(f'metric {metric}')

                    # Delegate to sub-children if any
                    # for sub, sub_attrs in attributes.mapping_values(
                    #     'sub_child_attr', sort=True
                    # ):
                    #     configurations.append_block(
                    #         sub.build_config(
                    #             apply=False, attributes=sub_attrs,
                    #             unconfig=unconfig,
                    #         )
                    #     )
                    pass

                return CliConfig(
                    device=self.device,
                    unconfig=unconfig,
                    cli_config=configurations,
                )

            def build_unconfig(self, apply=False, attributes=None, **kwargs):
                """Build unconfiguration for this {child}."""
                return self.build_config(
                    apply=apply,
                    attributes=attributes,
                    unconfig=True,
                    **kwargs,
                )
