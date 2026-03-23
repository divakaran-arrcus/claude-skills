# ===========================================================================
# __init__.py auto-generation template for arcos-api-gen skill
#
# ALGORITHM:
# 1. Scan each generated file (get.py, verify.py, configure.py) for public
#    function definitions: lines matching  def {name}(  where name does NOT
#    start with underscore.
# 2. Group collected names by source module.
# 3. Emit imports in order: get → verify → configure.
#    - Within get/verify: alphabetical sort.
#    - Within configure: keep configure_/unconfigure_ pairs adjacent,
#      grouped by sub-feature with section comments (from batch spec or
#      logical grouping).
# 4. Emit __all__ with the same grouping and section comments.
# 5. Validate: every name in __all__ appears in exactly one import.
# 6. Skip any section that has zero functions (e.g., no configure for
#    read-only features like RIB).
# ===========================================================================

# ---------------------------------------------------------------------------
# Example: Read-only feature (get + verify only, no configure)
# ---------------------------------------------------------------------------

from .get import (
    get_rib_entries,
    get_rib_entry,
    get_rib_entry_count,
    get_route_best_protocol,
    is_route_in_rib,
)
from .verify import (
    verify_route_in_rib,
    verify_route_not_in_rib,
    verify_route_protocol,
)

__all__ = [
    # Get APIs
    "get_rib_entries",
    "get_rib_entry",
    "get_rib_entry_count",
    "get_route_best_protocol",
    "is_route_in_rib",
    # Verify APIs
    "verify_route_in_rib",
    "verify_route_not_in_rib",
    "verify_route_protocol",
]


# ---------------------------------------------------------------------------
# Example: Moderate feature (get + verify + configure, grouped)
# ---------------------------------------------------------------------------
#
# from .get import (
#     get_bfd_sessions,
#     get_bfd_session,
#     get_bfd_session_count,
#     get_bfd_session_state,
#     is_bfd_session_present,
# )
# from .verify import (
#     verify_bfd_session_present,
#     verify_bfd_session_not_present,
#     verify_bfd_session_state,
# )
# from .configure import (
#     # Global
#     configure_bfd_desired_min_tx,
#     unconfigure_bfd_desired_min_tx,
#     configure_bfd_required_min_rx,
#     unconfigure_bfd_required_min_rx,
#     configure_bfd_detection_multiplier,
#     unconfigure_bfd_detection_multiplier,
#     # Interface
#     configure_bfd_interface_enabled,
#     unconfigure_bfd_interface_enabled,
# )
#
# __all__ = [
#     # Get APIs
#     "get_bfd_sessions",
#     "get_bfd_session",
#     "get_bfd_session_count",
#     "get_bfd_session_state",
#     "is_bfd_session_present",
#     # Verify APIs
#     "verify_bfd_session_present",
#     "verify_bfd_session_not_present",
#     "verify_bfd_session_state",
#     # Configure APIs - Global
#     "configure_bfd_desired_min_tx",
#     "unconfigure_bfd_desired_min_tx",
#     "configure_bfd_required_min_rx",
#     "unconfigure_bfd_required_min_rx",
#     "configure_bfd_detection_multiplier",
#     "unconfigure_bfd_detection_multiplier",
#     # Configure APIs - Interface
#     "configure_bfd_interface_enabled",
#     "unconfigure_bfd_interface_enabled",
# ]


# ---------------------------------------------------------------------------
# GENERATION RULES:
#
# 1. Import order: get → verify → configure
# 2. __all__ order: Get APIs → Verify APIs → Configure APIs
# 3. Section comments:  # Get APIs  /  # Verify APIs  /  # Configure APIs
# 4. Sub-section comments for configure with 6+ functions:
#    # Configure APIs - {SubFeature}
# 5. Never export _ prefixed helper functions
# 6. Keep configure_/unconfigure_ pairs on adjacent lines
# 7. Alphabetical within get and verify sections
# 8. Logical grouping (not alphabetical) within configure section
# 9. Skip empty sections entirely (no empty from .xxx import ())
# 10. Validate: len(__all__) == total public functions across all modules
# ---------------------------------------------------------------------------
