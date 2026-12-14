"""Thin entry point for RETROLENS AR (keeps backward-compatible imports and CLI)."""

from retrolens import (
    EMAFilter,
    FILTERS,
    FilterEngine,
    PortalFilterApp,
    ShockwaveTransition,
    draw_clean_text,
    main,
    render_portal_visuals,
)

if __name__ == "__main__":
    main()