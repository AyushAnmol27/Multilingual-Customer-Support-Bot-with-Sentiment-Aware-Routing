"""
bot/handlers/error_handler.py
──────────────────────────────
Global error handler for the Telegram bot.
Catches all unhandled exceptions and logs them gracefully.
"""

import traceback
from telegram import Update
from telegram.error import (
    TelegramError,
    Forbidden,
    NetworkError,
    TimedOut,
    BadRequest,
)
from telegram.ext import ContextTypes
from loguru import logger


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Global error handler registered with the Application.
    Logs errors and notifies the user if possible.
    """
    error = context.error

    # ── Classify error type ───────────────────────────────────────────────────

    if isinstance(error, Forbidden):
        # User blocked the bot — clean exit
        logger.warning(f"Bot was blocked by a user. Update: {update}")
        return

    if isinstance(error, TimedOut):
        logger.warning(f"Request timed out: {error}")
        return

    if isinstance(error, NetworkError):
        logger.error(f"Network error: {error}")
        return

    if isinstance(error, BadRequest):
        # Common: message not modified (same text edit), ignore
        if "Message is not modified" in str(error):
            return
        logger.error(f"Bad request: {error}")

    # ── Log full traceback for unknown errors ─────────────────────────────────
    tb_string = "".join(traceback.format_exception(type(error), error, error.__traceback__))
    logger.error(
        f"Unhandled exception while processing update:\n"
        f"Update: {update}\n"
        f"Error: {error}\n"
        f"Traceback:\n{tb_string}"
    )

    # ── Try to notify the user ────────────────────────────────────────────────
    if isinstance(update, Update) and update.effective_message:
        try:
            await update.effective_message.reply_text(
                "⚠️ *Oops, something went wrong on our end!*\n\n"
                "Our team has been notified. Please try again in a moment.\n\n"
                "For urgent issues: 📞 *1800-XXX-XXXX*\n"
                "Or type /start to restart the bot.",
                parse_mode="Markdown",
            )
        except TelegramError as notify_error:
            logger.error(f"Could not send error notification to user: {notify_error}")
