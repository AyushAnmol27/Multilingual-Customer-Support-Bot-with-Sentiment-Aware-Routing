"""
main.py
───────
ShopBot — E-Commerce Customer Support Telegram Bot
Entry point: initializes all services and starts polling.

Run:
    python main.py
"""

import asyncio
import os
import sys
from dotenv import load_dotenv
from loguru import logger

# ── Load environment variables before any other imports ──────────────────────
load_dotenv()

from telegram import BotCommand
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)

# ── Project imports ───────────────────────────────────────────────────────────
from utils.logger import setup_logger
from database import db_manager
from nlp.intent_detector import IntentDetector
from nlp.sentiment_analyzer import SentimentAnalyzer
from nlp.language_detector import LanguageDetector
from nlp.faq_engine import FAQEngine
from services.decision_engine import DecisionEngine
from services.escalation_service import EscalationService

from bot.handlers import command_handlers, callback_handler, error_handler
from bot.handlers.message_handler import handle_message, init_nlp


# ── Bot commands shown in Telegram menu ──────────────────────────────────────
BOT_COMMANDS = [
    BotCommand("start",    "🏠 Start / Reset conversation"),
    BotCommand("help",     "📖 Show all commands"),
    BotCommand("track",    "📦 Track your order"),
    BotCommand("cancel",   "❌ Cancel an order"),
    BotCommand("refund",   "💰 Request a refund"),
    BotCommand("return",   "🔄 Return a product"),
    BotCommand("escalate", "👤 Connect to human agent"),
    BotCommand("status",   "🎫 Check support ticket status"),
    BotCommand("language", "🌐 Change language"),
    BotCommand("feedback", "⭐ Rate your experience"),
    BotCommand("stats",    "📊 Bot statistics"),
]


# ── Startup banner ─────────────────────────────────────────────────────────────

def print_banner() -> None:
    banner = r"""
  ____  _                 ____        _
 / ___|| |__   ___  _ __ | __ )  ___ | |_
 \___ \| '_ \ / _ \| '_ \|  _ \ / _ \| __|
  ___) | | | | (_) | |_) | |_) | (_) | |_
 |____/|_| |_|\___/| .__/|____/ \___/ \__|
                   |_|
  E-Commerce Customer Support Bot  v1.0
    """
    print(banner)


# ── NLP pipeline factory ───────────────────────────────────────────────────────

def build_nlp_pipeline() -> tuple:
    """Instantiate and connect all NLP components."""
    logger.info("🔧 Building NLP pipeline...")

    intent_detector = IntentDetector()
    sentiment_analyzer = SentimentAnalyzer()
    language_detector = LanguageDetector()

    faq_engine = FAQEngine()
    faq_engine.build_index()   # Loads embeddings (may take ~10s first time)

    decision_engine = DecisionEngine(
        faq_engine=faq_engine,
        sentiment_analyzer=sentiment_analyzer,
    )
    escalation_svc = EscalationService()

    logger.info("✅ NLP pipeline ready")
    return (
        intent_detector,
        sentiment_analyzer,
        language_detector,
        faq_engine,
        decision_engine,
        escalation_svc,
    )


# ── Application builder ────────────────────────────────────────────────────────

def build_application(token: str) -> Application:
    """Build and configure the Telegram Application with all handlers."""
    app = Application.builder().token(token).build()

    # ── Command Handlers ──────────────────────────────────────────────────────
    app.add_handler(CommandHandler("start",    command_handlers.start_command))
    app.add_handler(CommandHandler("help",     command_handlers.help_command))
    app.add_handler(CommandHandler("track",    command_handlers.track_command))
    app.add_handler(CommandHandler("cancel",   command_handlers.cancel_command))
    app.add_handler(CommandHandler("refund",   command_handlers.refund_command))
    app.add_handler(CommandHandler("return",   command_handlers.return_command))
    app.add_handler(CommandHandler("escalate", command_handlers.escalate_command))
    app.add_handler(CommandHandler("status",   command_handlers.status_command))
    app.add_handler(CommandHandler("language", command_handlers.language_command))
    app.add_handler(CommandHandler("feedback", command_handlers.feedback_command))
    app.add_handler(CommandHandler("stats",    command_handlers.stats_command))

    # ── Callback Query Handler (InlineKeyboard buttons) ───────────────────────
    app.add_handler(CallbackQueryHandler(callback_handler.handle_callback))

    # ── Free-text Message Handler (NLP pipeline) ──────────────────────────────
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    # ── Global Error Handler ──────────────────────────────────────────────────
    app.add_error_handler(error_handler.error_handler)

    return app


# ── Post-init: set bot commands ────────────────────────────────────────────────

async def post_init(application: Application) -> None:
    """Called after the bot is fully initialized — set menu commands."""
    await application.bot.set_my_commands(BOT_COMMANDS)
    logger.info("✅ Bot commands registered in Telegram menu")


# ── Main ───────────────────────────────────────────────────────────────────────

def main() -> None:
    print_banner()

    # ── Logger ────────────────────────────────────────────────────────────────
    log_level = os.getenv("LOG_LEVEL", "INFO")
    setup_logger(log_level)

    # ── Bot token ─────────────────────────────────────────────────────────────
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token or token == "your_telegram_bot_token_here":
        logger.error(
            "❌ TELEGRAM_BOT_TOKEN not set!\n"
            "   1. Get a token from @BotFather on Telegram\n"
            "   2. Copy .env.example to .env\n"
            "   3. Set TELEGRAM_BOT_TOKEN=<your_token>\n"
            "   4. Run again."
        )
        sys.exit(1)

    # ── Database ──────────────────────────────────────────────────────────────
    logger.info("🗄️  Initializing database...")
    asyncio.run(db_manager.init_db())

    # ── NLP Pipeline ──────────────────────────────────────────────────────────
    nlp_components = build_nlp_pipeline()
    init_nlp(*nlp_components)

    # ── Build bot application ─────────────────────────────────────────────────
    logger.info("🤖 Building Telegram application...")
    app = build_application(token)
    app.post_init = post_init

    # ── Start polling ─────────────────────────────────────────────────────────
    logger.info("🚀 ShopBot is LIVE! Listening for messages...")
    logger.info("   Press Ctrl+C to stop.\n")

    app.run_polling(
        allowed_updates=["message", "callback_query"],
        drop_pending_updates=True,
    )


if __name__ == "__main__":
    main()
