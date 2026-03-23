"""Unit tests for {FeatureName} ArcOS configuration object."""

from unittest import TestCase
from unittest.mock import Mock

# Import will work once the conf object is registered:
# from genie.libs.conf.{feature} import {FeatureName}


class Test{FeatureName}(TestCase):
    """Unit tests for {FeatureName} configuration object."""

    def setUp(self):
        """Set up test fixtures."""
        self.device = Mock()
        self.device.name = 'test-device'
        self.device.custom = {'instance_name': 'default'}

    def test_{feature}_basic_config(self):
        """Test basic {feature} configuration generates expected CLI."""
        # TODO: Create {feature} object and set attributes
        # Example:
        #   obj = {FeatureName}()
        #   obj.device_attr[self.device].attribute_name = 'value'
        #
        # TODO: Build configuration
        #   config = obj.build_config(
        #       devices=[self.device], apply=False
        #   )
        #
        # TODO: Assert expected CLI lines
        #   config_str = str(config[self.device.name])
        #   self.assertIn('expected-command value', config_str)
        pass

    def test_{feature}_unconfig(self):
        """Test {feature} unconfiguration generates expected CLI."""
        # TODO: Create {feature} object and set attributes
        # TODO: Build unconfiguration
        #   unconfig = obj.build_unconfig(
        #       devices=[self.device], apply=False
        #   )
        #
        # TODO: Assert expected unconfiguration lines
        #   unconfig_str = str(unconfig[self.device.name])
        #   self.assertIn('no expected-command', unconfig_str)
        pass

    def test_{feature}_empty_config(self):
        """Test {feature} with no attributes generates empty config."""
        # TODO: Create {feature} object with NO attributes set
        # TODO: Verify config is empty or minimal
        pass

    # Add feature-specific tests below:
    #
    # def test_{feature}_multiple_children(self):
    #     """Test {feature} with multiple child instances."""
    #     pass
    #
    # def test_{feature}_specific_attribute(self):
    #     """Test specific attribute handling."""
    #     pass
