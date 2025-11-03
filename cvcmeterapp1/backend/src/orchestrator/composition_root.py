"""
Composition Root - Application Bootstrap

Initializes the entire application:
1. Load configuration
2. Setup logging
3. Create all adapters
4. Initialize both hexagons
5. Wire dependencies

This is the single entry point for application setup.

Usage:
    from orchestrator.composition_root import bootstrap_app

    app = await bootstrap_app()
    # Use app...
"""

import logging

from infrastructure.config.settings import get_settings
from infrastructure.logging.setup import setup_logging

logger = logging.getLogger(__name__)


async def bootstrap_app():
    """
    Bootstrap the entire application.

    Returns:
        Dictionary with initialized components
    """
    logger.info("=" * 70)
    logger.info("Bootstrapping application")
    logger.info("=" * 70)

    # Load configuration
    settings = get_settings()
    logger.info(f"Configuration loaded: {settings}")

    # Setup logging
    setup_logging(log_level=settings.log_level)
    logger.info(f"Logging configured at level {settings.log_level}")

    # TODO: Initialize adapters
    # TODO: Initialize hexagon_readings
    # TODO: Initialize hexagon_metering (when ready)

    logger.info("Application bootstrap complete")

    return {
        "settings": settings,
    }
