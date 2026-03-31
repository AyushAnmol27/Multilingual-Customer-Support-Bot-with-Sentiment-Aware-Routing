"""
utils/message_formatter.py
──────────────────────────
Utility functions for formatting bot messages and
building standardized response templates.
"""

from datetime import datetime


def format_welcome(full_name: str) -> str:
    """Welcome message for /start command."""
    hour = datetime.now().hour
    if hour < 12:
        greeting = "Good morning"
    elif hour < 17:
        greeting = "Good afternoon"
    else:
        greeting = "Good evening"

    return (
        f"👋 *{greeting}, {full_name}!*\n\n"
        "Welcome to *ShopBot* — your intelligent e-commerce assistant! 🛍️\n\n"
        "I'm powered by AI and can help you with:\n"
        "• 📦 Track & manage orders\n"
        "• 💰 Refunds & returns\n"
        "• 🚚 Delivery queries\n"
        "• 💳 Payment issues\n"
        "• ❓ Instant answers to FAQs\n"
        "• 👤 Human agent escalation\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "🌐 *Supported languages*: English 🇬🇧 | Hindi 🇮🇳 | Spanish 🇪🇸\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "How can I help you today? 👇"
    )


def format_help() -> str:
    """Help message showing all available commands."""
    return (
        "📖 *ShopBot — Command Reference*\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "*Commands:*\n"
        "• /start — Restart and show main menu\n"
        "• /track — Track an order (need Order ID)\n"
        "• /cancel — Cancel an order\n"
        "• /refund — Request a refund\n"
        "• /return — Return a product\n"
        "• /escalate — Talk to a human agent\n"
        "• /status — Check your ticket status\n"
        "• /language — Change language\n"
        "• /feedback — Rate your experience\n"
        "• /help — Show this help message\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "*Quick Tips:*\n"
        "• Share your *Order ID* (e.g., ORD100001) for instant tracking\n"
        "• Just type naturally — I understand everyday language!\n"
        "• Stuck? Type /escalate to reach a human agent 👤\n\n"
        "🕒 *AI Support*: 24/7\n"
        "🕒 *Human Agents*: 9 AM – 9 PM (Mon–Sun)"
    )


def format_typing_indicator() -> str:
    """Placeholder for 'typing' simulation."""
    return "⏳ _Processing your request..._"


def format_error(context: str = "") -> str:
    """Generic error message."""
    return (
        "⚠️ *Something went wrong!*\n\n"
        f"{context}\n\n" if context else ""
        "Please try again or type /help for assistance.\n"
        "You can also use /escalate to reach a human agent."
    )


def format_order_prompt() -> str:
    """Prompt user to enter their Order ID."""
    return (
        "📦 *Enter Your Order ID*\n\n"
        "Please type your *Order ID* to proceed.\n\n"
        "📌 *Order ID format*: `ORD100001`\n\n"
        "You can find it in:\n"
        "• Your order confirmation SMS/email\n"
        "• The app under *My Orders* section"
    )


def format_stats(stats: dict) -> str:
    """Format bot statistics for admin view."""
    return (
        "📊 *ShopBot Statistics*\n\n"
        f"👥 *Total Users*: {stats.get('total_users', 0):,}\n"
        f"💬 *Total Messages*: {stats.get('total_messages', 0):,}\n"
        f"🎫 *Open Tickets*: {stats.get('open_tickets', 0):,}\n"
        f"📋 *Total Tickets*: {stats.get('total_tickets', 0):,}\n"
        f"🔗 *Total Sessions*: {stats.get('total_sessions', 0):,}\n\n"
        f"_Last updated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}_"
    )


def format_language_changed(lang: str) -> str:
    """Confirmation that language was changed."""
    messages = {
        "en": "✅ Language changed to *English*! How can I help you?",
        "hi": "✅ भाषा *हिंदी* में बदल दी गई है! मैं आपकी कैसे मदद कर सकता हूँ?",
        "es": "✅ ¡Idioma cambiado a *Español*! ¿Cómo puedo ayudarte?",
    }
    return messages.get(lang, messages["en"])


def truncate(text: str, max_len: int = 200) -> str:
    """Truncate text to a maximum length."""
    return text[:max_len] + "..." if len(text) > max_len else text
