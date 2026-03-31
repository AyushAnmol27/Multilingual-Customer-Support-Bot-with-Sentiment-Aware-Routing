"""
bot/handlers/message_handler.py
────────────────────────────────
Handles all free-text user messages (non-command).
Core NLP pipeline: detect language → intent → sentiment → route → respond.
"""

import asyncio
from telegram import Update
from telegram.ext import ContextTypes
from telegram.constants import ChatAction
from loguru import logger

from nlp.intent_detector import IntentDetector
from nlp.sentiment_analyzer import SentimentAnalyzer
from nlp.language_detector import LanguageDetector
from nlp.faq_engine import FAQEngine
from services.decision_engine import DecisionEngine
from services.escalation_service import EscalationService
from database import db_manager
from utils.keyboards import (
    main_menu_keyboard,
    fallback_keyboard,
    order_action_keyboard,
    post_escalation_keyboard,
)
from utils.rate_limiter import rate_limiter


# ── Shared NLP instances (injected at startup) ────────────────────────────────
_intent_detector: IntentDetector = None
_sentiment_analyzer: SentimentAnalyzer = None
_language_detector: LanguageDetector = None
_faq_engine: FAQEngine = None
_decision_engine: DecisionEngine = None
_escalation_svc: EscalationService = None


def init_nlp(
    intent_detector: IntentDetector,
    sentiment_analyzer: SentimentAnalyzer,
    language_detector: LanguageDetector,
    faq_engine: FAQEngine,
    decision_engine: DecisionEngine,
    escalation_svc: EscalationService,
) -> None:
    """Inject shared NLP singletons. Called once from main.py at startup."""
    global _intent_detector, _sentiment_analyzer, _language_detector
    global _faq_engine, _decision_engine, _escalation_svc
    _intent_detector = intent_detector
    _sentiment_analyzer = sentiment_analyzer
    _language_detector = language_detector
    _faq_engine = faq_engine
    _decision_engine = decision_engine
    _escalation_svc = escalation_svc
    logger.info("✅ NLP pipeline injected into message handler")


# ── Core message handler ──────────────────────────────────────────────────────

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Main entry point for all non-command text messages.
    Pipeline: rate-check → upsert user → NLP → route → respond → log
    """
    user = update.effective_user
    message = update.message

    if not user or not message or not message.text:
        return

    text = message.text.strip()
    user_id = user.id

    # ── Rate limiting ─────────────────────────────────────────────────────────
    if not rate_limiter.is_allowed(user_id):
        await message.reply_text(rate_limiter.get_rate_limit_message(), parse_mode="Markdown")
        return

    # ── Upsert user ───────────────────────────────────────────────────────────
    try:
        await db_manager.upsert_user(
            user_id=user_id,
            username=user.username or "",
            full_name=user.full_name or "User",
            language_code=user.language_code or "en",
        )
    except Exception as e:
        logger.warning(f"upsert_user failed for {user_id}: {e}")

    # ── Show typing indicator ─────────────────────────────────────────────────
    await message.chat.send_action(ChatAction.TYPING)

    # ── Check if bot is awaiting specific input (e.g. Order ID) ──────────────
    awaiting = context.user_data.get("awaiting_order_id")
    if awaiting:
        await _handle_awaited_input(update, context, text, awaiting, user)
        return

    # ── Ensure session exists ─────────────────────────────────────────────────
    if "session_id" not in context.user_data:
        context.user_data["session_id"] = await db_manager.create_session(user_id)

    session_id = context.user_data["session_id"]

    # ── Log incoming message ──────────────────────────────────────────────────
    await db_manager.log_message(user_id=user_id, role="user", message=text, session_id=session_id)

    # ── NLP Pipeline ──────────────────────────────────────────────────────────
    try:
        # 1. Language detection
        lang_result = _language_detector.detect(text)
        logger.debug(f"Lang: {lang_result.code} ({lang_result.confidence})")

        # 2. Intent detection
        intent_result = _intent_detector.detect(text)
        logger.info(
            f"User {user_id} | Intent: {intent_result.intent} ({intent_result.confidence:.2f}) | "
            f"Text: '{text[:60]}'"
        )

        # 3. Sentiment analysis
        sentiment_result = _sentiment_analyzer.analyze(text)
        logger.debug(f"Sentiment: {sentiment_result.label} ({sentiment_result.score:.2f})")

        # 4. Extract any Order ID from text
        order_id = _intent_detector.extract_order_id(text)
        if order_id:
            context.user_data["last_order_id"] = order_id
        else:
            order_id = context.user_data.get("last_order_id")

        # 5. Decision engine
        decision = _decision_engine.process(
            text=text,
            intent_result=intent_result,
            sentiment_result=sentiment_result,
            order_id=order_id,
        )

        # ── Update session ────────────────────────────────────────────────────
        await db_manager.update_session(
            session_id=session_id,
            intent=intent_result.intent,
            sentiment=sentiment_result.label,
        )

        # ── Compose response ──────────────────────────────────────────────────
        response = decision.response
        keyboard = _choose_keyboard(decision, order_id)

        # Brief simulated thinking delay for longer NLP responses
        await asyncio.sleep(0.4)

        await message.reply_text(
            response,
            parse_mode="Markdown",
            reply_markup=keyboard,
        )

        # ── Handle escalation ─────────────────────────────────────────────────
        if decision.should_escalate and not context.user_data.get("escalated"):
            await asyncio.sleep(0.8)
            ticket_id, escalation_msg = await _escalation_svc.escalate(
                user_id=user_id,
                username=user.username or "",
                full_name=user.full_name or "User",
                issue_text=text,
                intent=decision.intent,
                sentiment=decision.sentiment,
                reason=decision.escalate_reason or "user request",
                bot=context.bot,
            )
            context.user_data["escalated"] = True
            context.user_data["ticket_id"] = ticket_id

            await message.reply_text(
                escalation_msg,
                parse_mode="Markdown",
                reply_markup=post_escalation_keyboard(),
            )

        # ── Log bot response ──────────────────────────────────────────────────
        await db_manager.log_message(
            user_id=user_id,
            role="bot",
            message=response[:500],
            intent=intent_result.intent,
            sentiment=sentiment_result.label,
            confidence=intent_result.confidence,
            session_id=session_id,
        )

    except Exception as e:
        logger.exception(f"Pipeline error for user {user_id}: {e}")
        await message.reply_text(
            "⚠️ *Something went wrong!*\n\nPlease try again or use /help.",
            parse_mode="Markdown",
            reply_markup=main_menu_keyboard(),
        )


# ── Awaited input handler ─────────────────────────────────────────────────────

async def _handle_awaited_input(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    text: str,
    awaiting: str,
    user,
) -> None:
    """Handle input the bot was explicitly waiting for (e.g. Order ID after /track)."""
    from data.order_data import get_order_status_message
    from services.decision_engine import DecisionEngine as DE

    # Extract Order ID from text
    order_id = _intent_detector.extract_order_id(text)

    # If raw text looks like an Order ID
    if not order_id and text.upper().startswith("ORD"):
        order_id = text.upper().strip()

    if not order_id:
        await update.message.reply_text(
            "❗ I couldn't find a valid Order ID in your message.\n\n"
            "Please enter it in the format: `ORD100001`",
            parse_mode="Markdown",
        )
        return

    # Clear the awaiting flag
    context.user_data.pop("awaiting_order_id", None)
    context.user_data["last_order_id"] = order_id

    await update.message.chat.send_action(ChatAction.TYPING)
    await asyncio.sleep(0.5)

    if awaiting == "track":
        msg = get_order_status_message(order_id)
        await update.message.reply_text(
            msg, parse_mode="Markdown", reply_markup=order_action_keyboard(order_id)
        )
    elif awaiting == "cancel":
        from services.decision_engine import DecisionEngine
        msg = (
            f"❌ *Cancellation Request — {order_id}*\n\n"
            "Your cancellation request has been received.\n\n"
            "Our team will process this within *30 minutes* and notify you via SMS.\n"
            "💰 Refund (if applicable) will be credited in 5–7 business days."
        )
        await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=main_menu_keyboard())
    elif awaiting == "refund":
        msg = (
            f"💰 *Refund Request — {order_id}*\n\n"
            "Your refund request has been logged.\n\n"
            "📋 *Timeline*: 5–7 business days after pickup\n"
            "📧 You'll receive an email confirmation shortly."
        )
        await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=main_menu_keyboard())
    elif awaiting == "return":
        msg = (
            f"🔄 *Return Request — {order_id}*\n\n"
            "Your return request has been initiated!\n\n"
            "📅 *Pickup*: Scheduled within 2–3 business days (FREE)\n"
            "💰 *Refund*: After pickup, 5–7 business days\n\n"
            "Keep all original packaging and accessories ready."
        )
        await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=main_menu_keyboard())

    # Log order query
    try:
        await db_manager.log_order_query(user.id, order_id, awaiting)
    except Exception as e:
        logger.warning(f"log_order_query failed: {e}")


# ── Keyboard chooser ──────────────────────────────────────────────────────────

def _choose_keyboard(decision, order_id):
    """Choose the appropriate keyboard based on decision outcome."""
    from services.decision_engine import DecisionResult

    if decision.intent == "fallback":
        return fallback_keyboard()
    elif decision.intent == "order_status" and order_id:
        return order_action_keyboard(order_id)
    elif decision.should_escalate:
        return post_escalation_keyboard()
    else:
        return main_menu_keyboard()
