"""
utils/logger.py
───────────────
Centralized logging configuration using Loguru.
Writes to both console and rotating log files.
"""

import sys
import os
from loguru import logger


def setup_logger(log_level: str = "INFO") -> None:
    """Configure Loguru for the entire application."""
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)

    # Remove default handler
    logger.remove()

    # ── Console handler (colored) ─────────────────────────────────────────────
    logger.add(
        sys.stdout,
        level=log_level,
        colorize=True,
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
            "<level>{message}</level>"
        ),
    )

    # ── Rotating file handler ─────────────────────────────────────────────────
    logger.add(
        os.path.join(log_dir, "shopbot.log"),
        level="DEBUG",
        rotation="10 MB",
        retention="7 days",
        compression="zip",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}",
        enqueue=True,   # Thread-safe async logging
    )

    # ── Error-only log ────────────────────────────────────────────────────────
    logger.add(
        os.path.join(log_dir, "errors.log"),
        level="ERROR",
        rotation="5 MB",
        retention="30 days",
        compression="zip",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} | {message}",
        backtrace=True,
        diagnose=True,
    )

    logger.info(f"✅ Logger initialized — level={log_level}")
