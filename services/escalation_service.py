"""
services/escalation_service.py
──────────────────────────────
Escalation service — creates tickets, notifies agents,
and returns standardized escalation messages.
Posts ticket alerts to a Telegram support group.
"""

import os
from loguru import logger
from database import db_manager

# Chat ID of your support group (set SUPPORT_GROUP_ID in .env)
SUPPORT_GROUP_ID = os.getenv("SUPPORT_GROUP_ID")



class EscalationService:
    """Manages support ticket creation and agent notification."""

    ESCALATION_MESSAGES = {
        "negative_sentiment": (
            "🚨 *Your Issue Has Been Escalated*\n\n"
            "I completely understand your frustration and I sincerely apologize! 🙏\n\n"
            "✅ *What happens next:*\n"
            "• A senior support agent will contact you within *30–60 minutes*\n"
            "• Your ticket has been marked *PRIORITY*\n"
            "• We will resolve this to your satisfaction\n\n"
            "🎫 *Ticket ID*: #{ticket_id}\n"
            "Please keep this ticket ID for reference.\n\n"
            "You can also reach us directly:\n"
            "📞 *1800-XXX-XXXX* (Toll Free)\n"
            "📧 *support@shopbot.com*"
        ),
        "payment_issue": (
            "💳 *Payment Issue — Escalated to Finance Team*\n\n"
            "Your payment issue has been escalated to our finance team.\n\n"
            "🎫 *Ticket ID*: #{ticket_id}\n\n"
            "✅ *Next Steps:*\n"
            "• Finance team will review within *4 business hours*\n"
            "• You'll receive an update via SMS and Telegram\n"
            "• If funds not reversed in 24 hours, auto-compensation will apply\n\n"
            "📞 For urgent help: *1800-XXX-XXXX*"
        ),
        "complaint": (
            "📋 *Official Complaint Registered*\n\n"
            "Your complaint has been formally registered with our Quality Assurance team.\n\n"
            "🎫 *Ticket ID*: #{ticket_id}\n"
            "📊 *Priority*: HIGH\n\n"
            "✅ *Commitment:*\n"
            "• Director-level review within *2 hours*\n"
            "• Full resolution within *24 hours*\n"
            "• Compensation if applicable\n\n"
            "We take all complaints very seriously. Thank you for your patience."
        ),
        "generic": (
            "👤 *Connected to Human Support*\n\n"
            "Your query has been assigned to a live agent.\n\n"
            "🎫 *Ticket ID*: #{ticket_id}\n\n"
            "⏱️ *Estimated wait time*: 15–30 minutes\n\n"
            "A support agent will message you here on Telegram shortly.\n"
            "Business hours: *9 AM – 9 PM* (Mon–Sun)\n\n"
            "Type /status anytime to check ticket status."
        ),
    }

    async def escalate(
        self,
        user_id: int,
        username: str,
        full_name: str,
        issue_text: str,
        intent: str,
        sentiment: str,
        reason: str,
        bot=None,               # Optional: pass telegram Bot instance for group alert
    ) -> tuple[int, str]:
        """
        Create a support ticket and return (ticket_id, escalation_message).
        Sends an alert to the support Telegram group if SUPPORT_GROUP_ID is set.
        """
        try:
            ticket_id = await db_manager.create_ticket(
                user_id=user_id,
                username=username,
                full_name=full_name,
                issue_summary=f"[{intent.upper()} | {sentiment.upper()}] {issue_text[:500]}",
                intent=intent,
                sentiment=sentiment,
            )

            logger.info(
                f"🎫 Ticket #{ticket_id} created — user={user_id}, intent={intent}, "
                f"sentiment={sentiment}, reason={reason}"
            )

            # Choose message template based on reason
            if "payment" in reason.lower() or intent == "payment_issue":
                template = self.ESCALATION_MESSAGES["payment_issue"]
            elif "complaint" in intent.lower() or "complaint" in reason.lower():
                template = self.ESCALATION_MESSAGES["complaint"]
            elif "negative" in reason.lower():
                template = self.ESCALATION_MESSAGES["negative_sentiment"]
            else:
                template = self.ESCALATION_MESSAGES["generic"]

            message = template.replace("{ticket_id}", str(ticket_id))

            # ── Notify support group ──────────────────────────────────────────
            if bot and SUPPORT_GROUP_ID:
                await self._notify_support_group(
                    bot=bot,
                    ticket_id=ticket_id,
                    user_id=user_id,
                    username=username,
                    full_name=full_name,
                    intent=intent,
                    sentiment=sentiment,
                    reason=reason,
                    issue_text=issue_text,
                )

            return ticket_id, message

        except Exception as e:
            logger.error(f"Escalation failed for user {user_id}: {e}")
            return 0, (
                "👤 *Your issue has been escalated to a human agent.*\n\n"
                "We apologize for the inconvenience. A representative will contact you shortly.\n"
                "📞 For urgent issues: *1800-XXX-XXXX*"
            )

    async def _notify_support_group(
        self,
        bot,
        ticket_id: int,
        user_id: int,
        username: str,
        full_name: str,
        intent: str,
        sentiment: str,
        reason: str,
        issue_text: str,
    ) -> None:
        """Send a structured ticket alert to the support group."""
        sentiment_icon = {"positive": "🟢", "neutral": "🟡", "negative": "🔴"}.get(sentiment, "⚪")
        username_display = f"@{username}" if username else "_(no username)_"

        support_msg = (
            f"🚨 *NEW SUPPORT TICKET #{ticket_id}*\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 *User*: {full_name} ({username_display})\n"
            f"🆔 *User ID*: `{user_id}`\n"
            f"🎯 *Intent*: `{intent}`\n"
            f"{sentiment_icon} *Sentiment*: `{sentiment}`\n"
            f"⚡ *Reason*: {reason}\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"💬 *Message*:\n_{issue_text[:300]}_"
        )

        try:
            await bot.send_message(
                chat_id=int(SUPPORT_GROUP_ID),
                text=support_msg,
                parse_mode="Markdown",
            )
            logger.info(f"📢 Support group notified for ticket #{ticket_id}")
        except Exception as e:
            logger.error(f"Failed to notify support group: {e}")

    def get_ticket_status_message(self, ticket: dict) -> str:
        """Format a support ticket for display."""
        status_icons = {
            "open": "🔴",
            "in_progress": "🟡",
            "resolved": "🟢",
        }
        icon = status_icons.get(ticket["status"], "⚪")
        return (
            f"{icon} *Ticket #{ticket['ticket_id']}*\n"
            f"📋 Status: *{ticket['status'].replace('_', ' ').title()}*\n"
            f"📅 Created: {ticket['created_at'][:10]}\n"
            f"💬 Issue: {ticket['issue_summary'][:100]}..."
        )
