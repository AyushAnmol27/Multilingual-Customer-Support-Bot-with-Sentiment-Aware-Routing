"""
services/decision_engine.py
────────────────────────────
Core decision engine — routes intents to the correct handler,
decides when to escalate, and composes final bot responses.
"""

from dataclasses import dataclass
from typing import Optional
from loguru import logger

from nlp.intent_detector import IntentResult
from nlp.sentiment_analyzer import SentimentResult, SentimentAnalyzer
from nlp.faq_engine import FAQEngine
from data.order_data import get_order_status_message


@dataclass
class DecisionResult:
    response: str
    should_escalate: bool
    escalate_reason: Optional[str]
    intent: str
    sentiment: str
    order_id: Optional[str] = None


class DecisionEngine:
    """Routes user queries to appropriate handlers and composes responses."""

    # Confidence threshold below which we escalate
    LOW_CONFIDENCE_THRESHOLD = 0.12

    def __init__(self, faq_engine: FAQEngine, sentiment_analyzer: SentimentAnalyzer) -> None:
        self.faq = faq_engine
        self.sentiment_analyzer = sentiment_analyzer

    def process(
        self,
        text: str,
        intent_result: IntentResult,
        sentiment_result: SentimentResult,
        order_id: Optional[str] = None,
    ) -> DecisionResult:
        """
        Main routing logic.
        Returns a DecisionResult with the response and escalation decision.
        """
        intent = intent_result.intent
        confidence = intent_result.confidence
        should_escalate = False
        escalate_reason = None

        # ── 1. Check for escalation conditions ───────────────────────────────
        if self.sentiment_analyzer.is_escalation_sentiment(sentiment_result):
            should_escalate = True
            escalate_reason = f"Negative sentiment ({sentiment_result.intensity})"

        if confidence < self.LOW_CONFIDENCE_THRESHOLD and intent == "fallback":
            should_escalate = True
            escalate_reason = "Low-confidence fallback after multiple retries"

        # ── 2. Route by intent ────────────────────────────────────────────────
        if intent == "greeting":
            response = self._greeting_response()

        elif intent == "order_status":
            response, order_id = self._handle_order_status(text, order_id)

        elif intent == "cancel_order":
            response = self._handle_cancel(order_id)

        elif intent == "refund_request":
            response = self._handle_refund(order_id)

        elif intent == "return_request":
            response = self._handle_return(order_id)

        elif intent == "payment_issue":
            response = self._handle_payment()
            should_escalate = True   # Payment issues always need human review
            escalate_reason = escalate_reason or "Payment issue requires human review"

        elif intent == "delivery_issue":
            response = self._handle_delivery(order_id)

        elif intent == "complaint":
            response = self._handle_complaint()
            should_escalate = True
            escalate_reason = escalate_reason or "User complaint detected"

        elif intent == "faq":
            response = self._handle_faq(text)

        elif intent == "fallback":
            response = self._fallback_response()

        else:
            # Try FAQ as a catch-all
            response = self._handle_faq(text)
            if not response:
                response = self._fallback_response()

        # ── 3. Prepend sentiment acknowledgement if escalating ─────────────────
        if should_escalate and sentiment_result.label == "negative":
            ack = (
                "😔 *I sincerely apologize for the trouble you're experiencing.*\n\n"
            )
            response = ack + response

        return DecisionResult(
            response=response,
            should_escalate=should_escalate,
            escalate_reason=escalate_reason,
            intent=intent,
            sentiment=sentiment_result.label,
            order_id=order_id,
        )

    # ── Intent handlers ───────────────────────────────────────────────────────

    def _greeting_response(self) -> str:
        return (
            "👋 *Welcome to ShopBot — Your 24/7 Support Assistant!*\n\n"
            "I can help you with:\n"
            "📦 Order tracking & status\n"
            "❌ Cancel / modify orders\n"
            "💰 Refunds & returns\n"
            "🚚 Delivery issues\n"
            "💳 Payment problems\n"
            "❓ General questions\n\n"
            "Just tell me what you need, or tap a button below! 👇"
        )

    def _handle_order_status(self, text: str, order_id: Optional[str]) -> tuple[str, Optional[str]]:
        from nlp.intent_detector import IntentDetector
        detector = IntentDetector()

        if not order_id:
            order_id = detector.extract_order_id(text)

        if order_id:
            return get_order_status_message(order_id), order_id

        return (
            "📦 *Order Status*\n\n"
            "Please share your *Order ID* (e.g., *ORD100001*) and I'll fetch the latest status!\n\n"
            "You can find your Order ID in:\n"
            "• Your order confirmation SMS/email\n"
            "• The app under *My Orders*"
        ), None

    def _handle_cancel(self, order_id: Optional[str]) -> str:
        if order_id:
            return (
                f"❌ *Cancel Order — {order_id}*\n\n"
                "I'm checking if your order can still be cancelled...\n\n"
                "If the order hasn't been dispatched yet:\n"
                "✅ Cancellation will be processed immediately\n"
                "💰 Refund: 5–7 business days\n\n"
                "If already shipped → I'll initiate a *return + refund* instead.\n\n"
                "_A human agent will confirm the action within 30 minutes._"
            )
        return (
            "❌ *Order Cancellation*\n\n"
            "Please share your *Order ID* to proceed with cancellation.\n\n"
            "Remember: Orders can only be cancelled *before dispatch*.\n"
            "After dispatch, you'll need to request a *return* instead."
        )

    def _handle_refund(self, order_id: Optional[str]) -> str:
        if order_id:
            return (
                f"💰 *Refund Request — {order_id}*\n\n"
                "I've logged your refund request! Here's what to expect:\n\n"
                "📋 *Next Steps*:\n"
                "1. Our team will review your order within 24 hours\n"
                "2. If eligible, refund initiated within 48 hours\n"
                "3. Amount credited in 3–7 business days\n\n"
                "💳 *Refund Timeline*:\n"
                "• UPI/Wallet: 1–2 days\n"
                "• Card: 3–5 days\n"
                "• Net Banking: 3–5 days\n"
                "• COD → Bank: 5–7 days"
            )
        return (
            "💰 *Refund Request*\n\n"
            "To process your refund, I need your *Order ID*.\n\n"
            "Refunds are processed within *5–7 business days* after the return is received.\n\n"
            "Need help returning? Just ask for a *return request*! 📦"
        )

    def _handle_return(self, order_id: Optional[str]) -> str:
        if order_id:
            return (
                f"🔄 *Return Request — {order_id}*\n\n"
                "I've initiated your return request! Here's the plan:\n\n"
                "📅 *Pickup*: Scheduled within 2–3 business days (FREE doorstep pickup)\n"
                "💰 *Refund*: 5–7 days after item is picked up\n\n"
                "📌 *What to do*:\n"
                "1. Keep the item in its original packaging\n"
                "2. Include all accessories and tags\n"
                "3. Our agent will hand you a pickup receipt\n\n"
                "You'll receive an SMS/email with pickup details shortly."
            )
        return (
            "🔄 *Return a Product*\n\n"
            "I'll gladly help you return an item! Please share your *Order ID*.\n\n"
            "Our return policy:\n"
            "• 10-day return window for most items\n"
            "• *FREE* doorstep pickup\n"
            "• Full refund guaranteed"
        )

    def _handle_payment(self) -> str:
        return (
            "💳 *Payment Issue*\n\n"
            "I'm sorry you're facing a payment issue! This will be escalated to our payment team.\n\n"
            "In the meantime:\n"
            "1. *If money was deducted but order not placed* → Usually auto-reversed in 24 hours\n"
            "2. *If double charged* → Share your *Transaction ID / UTR*\n"
            "3. *If payment pending* → Check your bank app for status\n\n"
            "Please share your *Transaction ID* and I'll raise this immediately."
        )

    def _handle_delivery(self, order_id: Optional[str]) -> str:
        if order_id:
            return (
                f"🚚 *Delivery Issue — {order_id}*\n\n"
                "I understand the frustration with delivery delays! Let me check this for you.\n\n"
                "🔍 *Checking with delivery partner...*\n\n"
                "Common solutions:\n"
                "• If OTP not generated → Try from the app\n"
                "• If agent not reachable → We'll arrange a re-delivery\n"
                "• If package missing → We'll file an investigation\n\n"
                "A support agent will contact you within *2 hours*."
            )
        return (
            "🚚 *Delivery Issue*\n\n"
            "Please share your *Order ID* so I can check the delivery status and contact the courier partner.\n\n"
            "Common delivery issues I can help with:\n"
            "• Package not delivered\n"
            "• Wrong delivery address\n"
            "• Delivery agent not available\n"
            "• Package marked delivered but not received"
        )

    def _handle_complaint(self) -> str:
        return (
            "😟 *Your Complaint Has Been Registered*\n\n"
            "I'm truly sorry about your experience. Your feedback matters a lot to us.\n\n"
            "🎫 *A priority ticket is being created*. A senior agent will:\n"
            "• Contact you within *1 hour*\n"
            "• Review your case personally\n"
            "• Ensure this doesn't happen again\n\n"
            "Please share any additional details (order ID, photos, etc.) to speed up resolution."
        )

    def _handle_faq(self, text: str) -> Optional[str]:
        result = self.faq.search(text)
        if result:
            return result["answer"]
        return None

    def _fallback_response(self) -> str:
        return (
            "🤔 *I'm not sure I understood that.*\n\n"
            "Let me suggest some options that might help:\n\n"
            "📦 *Track Order* — Share your Order ID\n"
            "❌ *Cancel Order* — Type 'cancel'\n"
            "💰 *Refund* — Type 'refund'\n"
            "🔄 *Return* — Type 'return item'\n"
            "🚚 *Delivery Issue* — Type 'delivery problem'\n"
            "👤 *Human Agent* — Type /escalate\n\n"
            "Or try rephrasing your question and I'll do my best! 😊"
        )
