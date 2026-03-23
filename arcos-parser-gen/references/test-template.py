"""Unit tests for ArcOS <FEATURE> parsers.

Tests validate that parsers correctly parse OpenConfig JSON output.
"""

from pathlib import Path

import pytest

from genie.libs.parser.arcos.show_<command> import Show<CommandName>

# Use the local ArcOS test_samples directory within this repo
SAMPLES_DIR = Path(__file__).parent / "test_samples"

pytestmark = pytest.mark.skipif(
    not SAMPLES_DIR.exists(),
    reason="ArcOS local test_samples directory not available",
)


class TestShow<CommandName>:
    """Test suite for Show<CommandName> parser."""

    @pytest.fixture
    def parser(self):
        """Create a parser instance for testing."""
        return Show<CommandName>(device="dummy")

    def test_show_<command>_basic_structure(self, parser):
        """Validate that parser produces expected top-level structure."""
        sample_file = SAMPLES_DIR / "<command>.json"
        if not sample_file.exists():
            pytest.skip(f"Sample file not found: {sample_file}")

        output = sample_file.read_text()
        result = parser.cli(output=output)

        # Verify output is a dict
        assert isinstance(result, dict)

        # Verify top-level key exists
        assert "<top_level_key>" in result

    def test_show_<command>_content_validation(self, parser):
        """Validate that parsed content matches expected structure and values."""
        sample_file = SAMPLES_DIR / "<command>.json"
        if not sample_file.exists():
            pytest.skip(f"Sample file not found: {sample_file}")

        output = sample_file.read_text()
        result = parser.cli(output=output)

        # Example: Verify specific values from the JSON
        assert isinstance(result["<top_level_key>"], dict)

        # Example: Verify a specific entry
        # if any entries exist:
        # entry = next(iter(result["<top_level_key>"].values()), {})
        # assert "field1" in entry
        # assert isinstance(entry["field1"], str)

    def test_show_<command>_optional_fields(self, parser):
        """Validate that optional fields are handled correctly."""
        sample_file = SAMPLES_DIR / "<command>.json"
        if not sample_file.exists():
            pytest.skip(f"Sample file not found: {sample_file}")

        output = sample_file.read_text()
        result = parser.cli(output=output)

        # Verify optional fields are present if in JSON, absent if not
        # Example:
        # entry = next(iter(result["<top_level_key>"].values()), {})
        # if "<field2>" is expected to be in the JSON:
        #     assert "<field2>" in entry


# ============================================================================
# Standalone test functions (alternative style)
# ============================================================================

def test_show_<command>_sample():
    """Validate parsing of ArcOS show <command> using local sample JSON.

    This is a simple, standalone test function that doesn't use fixtures.
    """
    sample_file = SAMPLES_DIR / "<command>.json"
    if not sample_file.exists():
        pytest.skip(f"Sample file not found: {sample_file}")

    output = sample_file.read_text()

    parser = Show<CommandName>(device="dummy")
    result = parser.cli(output=output)

    # Top-level validation
    assert isinstance(result, dict)
    assert "<top_level_key>" in result

    # Content validation
    # Example: assert result["<top_level_key>"]["<expected_key>"]["field1"] == "expected_value"

    # Type validation
    # Example: assert isinstance(result["<top_level_key>"], dict)
