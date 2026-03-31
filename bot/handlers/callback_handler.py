"""
bot/handlers/callback_handler.py
──────────────────────────────────
Handles all InlineKeyboard button callbacks (callback_query).
Routes user button presses to the correct service/response.
"""

import asyncio
from telegram import Update
from telegram.ext import ContextTypes
from telegram.constants import ChatAction
from loguru import logger

from data.order_data import get_order_status_message
from database import db_manager
from services.escalation_service import EscalationService
from utils.keyboards import (
    main_menu_keyboard,
    faq_menu_keyboard,
    order_action_keyboard,
    post_escalation_keyboard,
    language_keyboard,
    rating_keyboard,
)
from utils.message_formatter import format_language_changed


escalation_svc = EscalationService()


# ── FAQ content map ────────────────────────────────────────────────────────────

FAQ_CONTENT = {
    "faq_order": (
        "📦 *Orders & Delivery FAQ*\n\n"
        "❓ *How to track my order?*\n"
        "Enter your Order ID (e.g., ORD100001) in the chat!\n\n"
        "❓ *When will my order arrive?*\n"
        "• Standard: 5–7 days\n"
        "• Express: 1–2 days\n"
        "• Same-day: before 9 PM\n\n"
        "❓ *Can I change delivery address?*\n"
        "Yes, before dispatch only. Go to My Orders → Edit Address."
    ),
    "faq_payment": (
        "💳 *Payments & Refunds FAQ*\n\n"
        "❓ *What payment methods do you accept?*\n"
        "UPI, Credit/Debit Card, Net Banking, Wallets, COD, EMI, BNPL\n\n"
        "❓ *When will I get my refund?*\n"
        "• UPI/Wallet: 1–2 days\n"
        "• Card: 3–5 days\n"
        "• Net Banking: 3–5 days\n"
        "• COD → Bank: 5–7 days\n\n"
        "❓ *Money deducted but order not placed?*\n"
        "Usually auto-reversed in 24 hours. Contact us if not."
    ),
    "faq_return": (
        "🔄 *Returns & Exchange FAQ*\n\n"
        "❓ *What is the return window?*\n"
        "• Electronics: 7 days\n"
        "• Clothing: 10 days\n"
        "• Grocery: 24 hours\n"
        "• Digital: Non-returnable\n\n"
        "❓ *How to return an item?*\n"
        "My Orders → Select Order → Return Item → Schedule Pickup (FREE)\n\n"
        "❓ *Can I exchange instead of return?*\n"
        "Yes! Select 'Exchange' during the return process."
    ),
    "faq_shipping": (
        "🚚 *Shipping Policy FAQ*\n\n"
        "❓ *Is delivery free?*\n"
        "✅ Free delivery on orders above ₹499\n"
        "💰 ₹49 for orders below ₹499\n"
        "⚡ Express: ₹99 extra\n"
        "🏙️ Same-day: ₹149 (select cities)\n\n"
        "❓ *Do you ship internationally?*\n"
        "Currently we only deliver within India.\n\n"
        "❓ *What if my package is lost?*\n"
        "We'll file an investigation and refund/reship within 7 days."
    ),
    "faq_hours": (
        "🕒 *Support Hours*\n\n"
        "🤖 *AI Bot (ShopBot)*: 24/7 — Always available!\n\n"
        "👤 *Human Agents*:\n"
        "• Mon–Sun: 9 AM – 9 PM IST\n"
        "• Response time: < 30 minutes\n\n"
        "📞 *Helpline*: 1800-XXX-XXXX (Toll Free)\n"
        "📧 *Email*: support@shopbot.com\n"
        "🌐 *Chat*: Right here on Telegram!"
    ),
    "faq_contact": (
        "📞 *Contact Us*\n\n"
        "💬 *Telegram Bot*: You're here! (24/7)\n"
        "📞 *Toll-Free*: 1800-XXX-XXXX\n"
        "📧 *Email*: support@shopbot.com\n"
        "🌐 *Website*: www.shopbot.com/help\n"
        "📱 *App*: Help section in My Account\n\n"
        "🕒 *Agent Hours*: 9 AM – 9 PM (Mon–Sun)\n\n"
        "For urgent issues, type /escalate to get immediate help!"
    ),
}


# ── Main callback dispatcher ───────────────────────────────────────────────────

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Route all InlineKeyboard callback queries."""
    query = update.callback_query
    if not query:
        return

    await query.answer()   # Acknowledge to Telegram instantly

    data = query.data
    user = update.effective_user

    logger.debug(f"Callback: {data} from user {user.id}")

    try:
        # ── Menu navigation ───────────────────────────────────────────────────
        if data == "menu_home":
            await query.edit_message_text(
                "🏠 *Main Menu* — How can I help you?",
                parse_mode="Markdown",
                reply_markup=main_menu_keyboard(),
            )

        elif data == "menu_order_status":
            context.user_data["awaiting_order_id"] = "track"
            await query.edit_message_text(
                "📦 *Track Your Order*\n\n"
                "Please enter your *Order ID*:\n"
                "Example: `ORD100001`\n\n"
                "Try these demo IDs:\n"
                "• `ORD100001` — Delivered\n"
                "• `ORD100002` — Out for Delivery\n"
                "• `ORD100003` — Shipped\n"
                "• `ORD100004` — Processing",
                parse_mode="Markdown",
            )

        elif data == "menu_cancel_order":
            context.user_data["awaiting_order_id"] = "cancel"
            await query.edit_message_text(
                "❌ *Cancel Order*\n\n"
                "Please enter your *Order ID* to cancel:\n"
                "Example: `ORD100001`\n\n"
                "⚠️ Orders can only be cancelled *before dispatch*.",
                parse_mode="Markdown",
            )

        elif data == "menu_refund":
            context.user_data["awaiting_order_id"] = "refund"
            await query.edit_message_text(
                "💰 *Refund Request*\n\n"
                "Please enter your *Order ID* to request a refund:\n"
                "Example: `ORD100001`",
                parse_mode="Markdown",
            )

        elif data == "menu_return":
            context.user_data["awaiting_order_id"] = "return"
            await query.edit_message_text(
                "🔄 *Return a Product*\n\n"
                "Please enter your *Order ID* to initiate a return:\n"
                "Example: `ORD100001`\n\n"
                "📦 Free doorstep pickup within 2–3 days.",
                parse_mode="Markdown",
            )

        elif data == "menu_delivery":
            await query.edit_message_text(
                "🚚 *Delivery Issue*\n\n"
                "Please describe your delivery issue and include your *Order ID*.\n\n"
                "Common issues I can resolve:\n"
                "• Package not delivered\n"
                "• Wrong address delivery\n"
                "• Delivery agent not reachable\n"
                "• Item marked delivered but not received",
                parse_mode="Markdown",
                reply_markup=main_menu_keyboard(),
            )

        elif data == "menu_payment":
            await query.edit_message_text(
                "💳 *Payment Issue*\n\n"
                "Please describe your payment problem.\n\n"
                "Common issues:\n"
                "• Money deducted, order not placed\n"
                "• Double charged\n"
                "• Refund not received\n"
                "• Payment failure\n\n"
                "Share your *Transaction ID / UTR* for faster resolution.",
                parse_mode="Markdown",
                reply_markup=main_menu_keyboard(),
            )

        elif data == "menu_faq":
            await query.edit_message_text(
                "❓ *FAQ — Select a Category*",
                parse_mode="Markdown",
                reply_markup=faq_menu_keyboard(),
            )

        elif data == "menu_escalate":
            if context.user_data.get("escalated"):
                await query.edit_message_text(
                    "✅ *You already have an open ticket.*\n\n"
                    "An agent will contact you shortly. Use /status to check.",
                    parse_mode="Markdown",
                    reply_markup=post_escalation_keyboard(),
                )
            else:
                await query.edit_message_text(
                    "👤 *Connect to Human Agent?*\n\n"
                    "A live agent will message you here on Telegram.\n"
                    "⏱️ Wait time: 15–30 minutes\n"
                    "🕒 Available: 9 AM – 9 PM\n\n"
                    "Want to proceed?",
                    parse_mode="Markdown",
                    reply_markup=_escalation_confirm_kb(),
                )

        # ── FAQ content ───────────────────────────────────────────────────────
        elif data in FAQ_CONTENT:
            await query.edit_message_text(
                FAQ_CONTENT[data],
                parse_mode="Markdown",
                reply_markup=faq_menu_keyboard(),
            )

        # ── Escalation confirm / cancel ───────────────────────────────────────
        elif data == "confirm_escalate":
            await _do_escalate(query, context, user)

        # ── Order actions (action_return_ORD100001) ────────────────────────────
        elif data.startswith("action_"):
            await _handle_order_action(query, context, data, user)

        # ── Ticket status check ────────────────────────────────────────────────
        elif data == "check_ticket":
            ticket_id = context.user_data.get("ticket_id", 0)
            if ticket_id:
                await query.edit_message_text(
                    f"🎫 *Ticket #{ticket_id}*\n\n"
                    "🔴 *Status*: Open — Pending Agent Assignment\n"
                    "📅 An agent will contact you within 30–60 minutes.\n\n"
                    "📞 Urgent? Call: *1800-XXX-XXXX*",
                    parse_mode="Markdown",
                    reply_markup=post_escalation_keyboard(),
                )
            else:
                await query.edit_message_text(
                    "No active ticket found. Use /escalate to create one.",
                    reply_markup=main_menu_keyboard(),
                )

        # ── Language selection ────────────────────────────────────────────────
        elif data.startswith("lang_"):
            lang = data.split("_")[1]
            context.user_data["language"] = lang
            await query.edit_message_text(
                format_language_changed(lang),
                parse_mode="Markdown",
                reply_markup=main_menu_keyboard(),
            )

        # ── Satisfaction rating ───────────────────────────────────────────────
        elif data.startswith("rate_"):
            parts = data.split("_")
            rating = parts[-1]
            stars = "⭐" * int(rating)
            msg = (
                f"Thank you for rating us {stars}!\n\n"
                "Your feedback helps us improve our service. 🙏\n\n"
                "Is there anything else I can help you with?"
            )
            await query.edit_message_text(msg, reply_markup=main_menu_keyboard())

        else:
            logger.warning(f"Unknown callback: {data}")
            await query.edit_message_text(
                "❓ Unknown action. Please use the menu below.",
                reply_markup=main_menu_keyboard(),
            )

    except Exception as e:
        logger.error(f"Callback handler error ({data}): {e}")
        try:
            await query.edit_message_text(
                "⚠️ Something went wrong. Please try again.",
                reply_markup=main_menu_keyboard(),
            )
        except Exception:
            pass


# ── Escalation helper ─────────────────────────────────────────────────────────

async def _do_escalate(query, context, user) -> None:
    """Create escalation ticket and notify user."""
    await query.edit_message_text("⏳ _Connecting you to a human agent..._", parse_mode="Markdown")
    await asyncio.sleep(1)

    ticket_id, msg = await escalation_svc.escalate(
        user_id=user.id,
        username=user.username or "",
        full_name=user.full_name or "User",
        issue_text="User requested human agent via menu",
        intent="user_request",
        sentiment="neutral",
        reason="User pressed 'Talk to Agent' button",
        bot=context.bot,
    )
    context.user_data["escalated"] = True
    context.user_data["ticket_id"] = ticket_id

    await query.edit_message_text(
        msg,
        parse_mode="Markdown",
        reply_markup=post_escalation_keyboard(),
    )


# ── Order action handler ──────────────────────────────────────────────────────

async def _handle_order_action(query, context, data: str, user) -> None:
    """Handle action buttons on an order card (return/cancel/refund)."""
    # data format: action_<type>_<order_id>
    parts = data.split("_", 2)
    if len(parts) < 3:
        return

    action_type = parts[1]      # return / cancel / refund
    order_id = parts[2]

    context.user_data["last_order_id"] = order_id

    action_responses = {
        "return": (
            f"🔄 *Return Initiated — {order_id}*\n\n"
            "Your return request has been submitted!\n\n"
            "📅 *Pickup*: Within 2–3 business days (FREE)\n"
            "💰 *Refund*: 5–7 days after pickup\n\n"
            "Keep items in original packaging. We'll send a pickup confirmation SMS."
        ),
        "cancel": (
            f"❌ *Cancellation Request — {order_id}*\n\n"
            "Your cancellation request has been submitted!\n\n"
            "Our team will process this within *30 minutes*.\n"
            "💰 Refund (if applicable) credited in 5–7 business days."
        ),
        "refund": (
            f"💰 *Refund Request — {order_id}*\n\n"
            "Your refund request has been logged!\n\n"
            "📋 Our team will review within 24 hours.\n"
            "💳 Refund credited in 3–7 business days."
        ),
    }

    msg = action_responses.get(action_type, f"Action '{action_type}' processed for {order_id}.")
    await query.edit_message_text(
        msg,
        parse_mode="Markdown",
        reply_markup=main_menu_keyboard(),
    )


# ── Helper ────────────────────────────────────────────────────────────────────

def _escalation_confirm_kb():
    from utils.keyboards import escalation_confirm_keyboard
    return escalation_confirm_keyboard()
