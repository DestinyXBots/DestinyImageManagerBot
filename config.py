"""
Configuration module for Destiny Image Manager Bot.

This module handles loading and validating environment variables required
for the bot to function, such as API credentials, tokens, and domain settings.

Created by: @DestinyXBots
Telegram: https://t.me/DestinyXBots
"""

import sys
import logging
from os import getenv
from dotenv import load_dotenv

# Configure logger for this module
logger = logging.getLogger(__name__)
load_dotenv()


class Config:
    """Application configuration loaded from environment variables."""

    API_ID: int = int(getenv("API_ID", "0"))
    API_HASH: str | None = getenv("API_HASH")
    BOT_TOKEN: str | None = getenv("BOT_TOKEN")
    DOMAIN: str = getenv("DOMAIN", "graph.org")
    
    # Optional: Multiple API keys for image uploads (https://api.imgbb.com/)
    # Supports both single key and comma-separated multiple keys
    IMGBB_API_KEYS: list[str] = []
    
    @classmethod
    def _load_api_keys(cls):
        """Load ImgBB API keys from environment (supports single or multiple keys)."""
        # Try IMGBB_API_KEYS first (comma-separated)
        multi_keys = getenv("IMGBB_API_KEYS")
        if multi_keys:
            cls.IMGBB_API_KEYS = [k.strip() for k in multi_keys.split(",") if k.strip()]
            return
        
        # Fall back to single IMGBB_API_KEY (backward compatibility)
        single_key = getenv("IMGBB_API_KEY")
        if single_key:
            cls.IMGBB_API_KEYS = [single_key.strip()]

    @classmethod
    def validate(cls):
        """Validate required configuration and exit if invalid."""
        # Load API keys first
        cls._load_api_keys()
        
        missing = []

        if cls.API_ID == 0:
            missing.append("API_ID")

        if not cls.API_HASH:
            missing.append("API_HASH")

        if not cls.BOT_TOKEN:
            missing.append("BOT_TOKEN")

        if missing:
            logger.critical("Missing required configuration: %s", ", ".join(missing))
            sys.exit(1)

        if not cls.IMGBB_API_KEYS:
            logger.warning(
                "No IMGBB_API_KEY(S) found. Falling back to envs.sh for file uploads."
            )
        else:
            logger.info("Loaded %d ImgBB API key(s) for rotation.", len(cls.IMGBB_API_KEYS))
