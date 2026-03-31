"""
bot/handlers/command_handlers.py
─────────────────────────────────
Handlers for all Telegram slash commands:
/start, /help, /track, /cancel, /refund,
/return, /escalate, /status, /language, /feedback
"""

from telegram import Update
from telegram.ext import ContextTypes
from telegram.constants import ChatAction
from loguru import logger

from database import db_manager
from services.escalation_service import EscalationService
from utils.keyboards import (
    main_menu_keyboard,
    faq_menu_keyboard,
    escalation_confirm_keyboard,
    language_keyboard,
    post_escalation_keyboard,
)
from utils.message_formatter import (
    format_welcome,
    format_help,
    format_order_prompt,
    format_stats,
)
from utils.rate_limiter import rate_limiter


escalation_svc = EscalationService()


# ── /start ────────────────────────────────────────────────────────────────────

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start — register user and show welcome message."""
    user = update.effective_user
    if not user:
        return

    await update.message.chat.send_action(ChatAction.TYPING)

    try:
        await db_manager.upsert_user(
            user_id=user.id,
            username=user.username or "",
            full_name=user.full_name or "User",
            language_code=user.language_code or "en",
        )

        # Create a fresh session
        session_id = await db_manager.create_session(user.id)
        context.user_data["session_id"] = session_id
        context.user_data["message_count"] = 0
        context.user_data["escalated"] = False
        context.user_data["last_order_id"] = None

        welcome_text = format_welcome(user.first_name or "there")
        await update.message.reply_text(
            welcome_text,
            parse_mode="Markdown",
            reply_markup=main_menu_keyboard(),
        )
        logger.info(f"👤 /start — user={user.id} ({user.username}), session={session_id}")

    except Exception as e:
        logger.error(f"/start error for user {user.id}: {e}")
        await update.message.reply_text(
            "👋 Welcome to ShopBot! How can I help you today?",
            reply_markup=main_menu_keyboard(),
        )


# ── /help ─────────────────────────────────────────────────────────────────────

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /help — show all commands and quick tips."""
    await update.message.chat.send_action(ChatAction.TYPING)
    await update.message.reply_text(
        format_help(),
        parse_mode="Markdown",
        reply_markup=main_menu_keyboard(),
    )


# ── /track ────────────────────────────────────────────────────────────────────

async def track_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /track — prompt for Order ID."""
    await update.message.chat.send_action(ChatAction.TYPING)

    # If Order ID provided as argument: /track ORD100001
    if context.args:
        order_id = context.args[0].upper()
        from data.order_data import get_order_status_message
        from utils.keyboards import order_action_keyboard
        msg = get_order_status_message(order_id)
        await update.message.reply_text(
            msg,
            parse_mode="Markdown",
            reply_markup=order_action_keyboard(order_id),
        )
    else:
        context.user_data["awaiting_order_id"] = "track"
        await update.message.reply_text(
            format_order_prompt(),
            parse_mode="Markdown",
        )


# ── /cancel ───────────────────────────────────────────────────────────────────

async def cancel_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /cancel — prompt for Order ID to cancel."""
    await update.message.chat.send_action(ChatAction.TYPING)
    context.user_data["awaiting_order_id"] = "cancel"
    await update.message.reply_text(
        "❌ *Cancel Order*\n\n"
        "Please enter your *Order ID* to proceed with cancellation.\n"
        "Example: `ORD100001`\n\n"
        "⚠️ Orders can only be cancelled *before dispatch*.",
        parse_mode="Markdown",
    )


# ── /refund ───────────────────────────────────────────────────────────────────

async def refund_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /refund — prompt for Order ID for refund."""
    await update.message.chat.send_action(ChatAction.TYPING)
    context.user_data["awaiting_order_id"] = "refund"
    await update.message.reply_text(
        "💰 *Refund Request*\n\n"
        "Please enter your *Order ID* to initiate a refund.\n"
        "Example: `ORD100001`\n\n"
        "💡 Refunds are processed in 5–7 business days after return pickup.",
        parse_mode="Markdown",
    )


# ── /return ───────────────────────────────────────────────────────────────────

async def return_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /return — prompt for Order ID to return item."""
    await update.message.chat.send_action(ChatAction.TYPING)
    context.user_data["awaiting_order_id"] = "return"
    await update.message.reply_text(
        "🔄 *Return a Product*\n\n"
        "Please enter your *Order ID* to initiate a return.\n"
        "Example: `ORD100001`\n\n"
        "📦 Free doorstep pickup within 2–3 days.\n"
        "🔒 10-day return window for most categories.",
        parse_mode="Markdown",
    )


# ── /escalate ────────────────────────────────────────────────────────────────

async def escalate_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /escalate — ask confirmation then create ticket."""
    await update.message.chat.send_action(ChatAction.TYPING)

    if context.user_data.get("escalated"):
        await update.message.reply_text(
            "✅ *You already have an open support ticket.*\n\n"
            "A human agent will contact you shortly.\n"
            "Type /status to check your ticket status.",
            parse_mode="Markdown",
            reply_markup=post_escalation_keyboard(),
        )
        return

    await update.message.reply_text(
        "👤 *Connect to Human Agent?*\n\n"
        "Do you want to transfer this conversation to a live support agent?\n\n"
        "⏱️ *Wait time*: 15–30 minutes\n"
        "🕒 *Available*: 9 AM – 9 PM (Mon–Sun)\n\n"
        "Our AI bot is available 24/7 for instant help!",
        parse_mode="Markdown",
        reply_markup=escalation_confirm_keyboard(),
    )


# ── /status ───────────────────────────────────────────────────────────────────

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /status — show open support tickets for user."""
    await update.message.chat.send_action(ChatAction.TYPING)
    user = update.effective_user

    try:
        tickets = await db_manager.get_open_tickets(limit=5)
        user_tickets = [t for t in tickets if t["user_id"] == user.id]

        if not user_tickets:
            await update.message.reply_text(
                "📋 *No Open Tickets*\n\n"
                "You don't have any open support tickets currently.\n\n"
                "Need help? Just send a message or use /escalate!",
                parse_mode="Markdown",
                reply_markup=main_menu_keyboard(),
            )
        else:
            lines = ["📋 *Your Open Support Tickets*\n"]
            for t in user_tickets:
                status_icon = {"open": "🔴", "in_progress": "🟡", "resolved": "🟢"}.get(
                    t["status"], "⚪"
                )
                lines.append(
                    f"{status_icon} *Ticket #{t['ticket_id']}*\n"
                    f"   Status: {t['status'].replace('_', ' ').title()}\n"
                    f"   Created: {t['created_at'][:10]}\n"
                    f"   Issue: _{t['issue_summary'][:80]}..._\n"
                )
            await update.message.reply_text(
                "\n".join(lines),
                parse_mode="Markdown",
                reply_markup=post_escalation_keyboard(),
            )

    except Exception as e:
        logger.error(f"/status error: {e}")
        await update.message.reply_text(
            "⚠️ Could not fetch ticket status. Please try again.",
            reply_markup=main_menu_keyboard(),
        )


# ── /language ────────────────────────────────────────────────────────────────

async def language_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /language — show language selection menu."""
    await update.message.reply_text(
        "🌐 *Select Your Preferred Language*\n\n"
        "Choose a language and I'll respond accordingly:",
        parse_mode="Markdown",
        reply_markup=language_keyboard(),
    )


# ── /feedback ─────────────────────────────────────────────────────────────────

async def feedback_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /feedback — invite user to rate their experience."""
    from utils.keyboards import rating_keyboard
    await update.message.reply_text(
        "⭐ *How was your experience today?*\n\n"
        "Please rate our support from 1 (poor) to 5 (excellent):\n",
        parse_mode="Markdown",
        reply_markup=rating_keyboard(0),
    )


# ── /stats (Admin only) ───────────────────────────────────────────────────────

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /stats — show bot statistics (admin only)."""
    await update.message.chat.send_action(ChatAction.TYPING)
    try:
        stats = await db_manager.get_stats()
        await update.message.reply_text(
            format_stats(stats),
            parse_mode="Markdown",
        )
    except Exception as e:
        logger.error(f"/stats error: {e}")
        await update.message.reply_text("⚠️ Could not fetch stats.")
