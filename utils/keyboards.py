"""
utils/keyboards.py
──────────────────
Telegram InlineKeyboard and ReplyKeyboard builders.
Central place for all bot UI button definitions.
"""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup


# ── Main Menu ─────────────────────────────────────────────────────────────────

def main_menu_keyboard() -> InlineKeyboardMarkup:
    """Primary customer support menu."""
    buttons = [
        [
            InlineKeyboardButton("📦 Track Order", callback_data="menu_order_status"),
            InlineKeyboardButton("❌ Cancel Order", callback_data="menu_cancel_order"),
        ],
        [
            InlineKeyboardButton("💰 Refund", callback_data="menu_refund"),
            InlineKeyboardButton("🔄 Return Item", callback_data="menu_return"),
        ],
        [
            InlineKeyboardButton("🚚 Delivery Issue", callback_data="menu_delivery"),
            InlineKeyboardButton("💳 Payment Issue", callback_data="menu_payment"),
        ],
        [
            InlineKeyboardButton("❓ FAQ / Help", callback_data="menu_faq"),
            InlineKeyboardButton("👤 Talk to Agent", callback_data="menu_escalate"),
        ],
    ]
    return InlineKeyboardMarkup(buttons)


# ── FAQ Sub-menu ───────────────────────────────────────────────────────────────

def faq_menu_keyboard() -> InlineKeyboardMarkup:
    """FAQ category selection menu."""
    buttons = [
        [
            InlineKeyboardButton("📦 Orders & Delivery", callback_data="faq_order"),
            InlineKeyboardButton("💰 Payments & Refunds", callback_data="faq_payment"),
        ],
        [
            InlineKeyboardButton("🔄 Returns & Exchange", callback_data="faq_return"),
            InlineKeyboardButton("🚚 Shipping Policy", callback_data="faq_shipping"),
        ],
        [
            InlineKeyboardButton("🕒 Support Hours", callback_data="faq_hours"),
            InlineKeyboardButton("📞 Contact Us", callback_data="faq_contact"),
        ],
        [InlineKeyboardButton("⬅️ Back to Menu", callback_data="menu_home")],
    ]
    return InlineKeyboardMarkup(buttons)


# ── Order Action Buttons ───────────────────────────────────────────────────────

def order_action_keyboard(order_id: str) -> InlineKeyboardMarkup:
    """Action buttons shown after an order status lookup."""
    buttons = [
        [
            InlineKeyboardButton("🔄 Return Item", callback_data=f"action_return_{order_id}"),
            InlineKeyboardButton("❌ Cancel", callback_data=f"action_cancel_{order_id}"),
        ],
        [
            InlineKeyboardButton("💰 Request Refund", callback_data=f"action_refund_{order_id}"),
            InlineKeyboardButton("📞 Need Help", callback_data="menu_escalate"),
        ],
        [InlineKeyboardButton("⬅️ Main Menu", callback_data="menu_home")],
    ]
    return InlineKeyboardMarkup(buttons)


# ── Escalation confirmation ────────────────────────────────────────────────────

def escalation_confirm_keyboard() -> InlineKeyboardMarkup:
    """Confirm that user wants to talk to a human agent."""
    buttons = [
        [
            InlineKeyboardButton("✅ Yes, connect me", callback_data="confirm_escalate"),
            InlineKeyboardButton("❌ No, stay with bot", callback_data="menu_home"),
        ],
    ]
    return InlineKeyboardMarkup(buttons)


# ── Post-escalation ────────────────────────────────────────────────────────────

def post_escalation_keyboard() -> InlineKeyboardMarkup:
    """Options after escalation is complete."""
    buttons = [
        [
            InlineKeyboardButton("🔍 Check Ticket Status", callback_data="check_ticket"),
            InlineKeyboardButton("🏠 Main Menu", callback_data="menu_home"),
        ],
    ]
    return InlineKeyboardMarkup(buttons)


# ── Fallback buttons ───────────────────────────────────────────────────────────

def fallback_keyboard() -> InlineKeyboardMarkup:
    """Quick action buttons shown on fallback."""
    buttons = [
        [
            InlineKeyboardButton("📦 My Orders", callback_data="menu_order_status"),
            InlineKeyboardButton("💰 Refund", callback_data="menu_refund"),
        ],
        [
            InlineKeyboardButton("🔄 Return Item", callback_data="menu_return"),
            InlineKeyboardButton("👤 Human Agent", callback_data="menu_escalate"),
        ],
        [InlineKeyboardButton("📋 Show All Options", callback_data="menu_home")],
    ]
    return InlineKeyboardMarkup(buttons)


# ── Rating keyboard ────────────────────────────────────────────────────────────

def rating_keyboard(ticket_id: int) -> InlineKeyboardMarkup:
    """Post-resolution satisfaction rating."""
    buttons = [
        [
            InlineKeyboardButton("😠 1", callback_data=f"rate_{ticket_id}_1"),
            InlineKeyboardButton("😕 2", callback_data=f"rate_{ticket_id}_2"),
            InlineKeyboardButton("😐 3", callback_data=f"rate_{ticket_id}_3"),
            InlineKeyboardButton("🙂 4", callback_data=f"rate_{ticket_id}_4"),
            InlineKeyboardButton("😄 5", callback_data=f"rate_{ticket_id}_5"),
        ],
    ]
    return InlineKeyboardMarkup(buttons)


# ── Language selection ────────────────────────────────────────────────────────

def language_keyboard() -> InlineKeyboardMarkup:
    """Language selection menu."""
    buttons = [
        [
            InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"),
            InlineKeyboardButton("🇮🇳 हिंदी", callback_data="lang_hi"),
            InlineKeyboardButton("🇪🇸 Español", callback_data="lang_es"),
        ],
    ]
    return InlineKeyboardMarkup(buttons)
