"""
nlp/intent_detector.py
──────────────────────
Rule-based + keyword intent classification with confidence scoring.
No external API required — fast and deterministic.
"""

import re
from dataclasses import dataclass
from typing import Optional


@dataclass
class IntentResult:
    intent: str
    confidence: float
    matched_keywords: list[str]


# ── Intent keyword map ───────────────────────────────────────────────────────
# Each intent has a list of weighted keyword patterns.
# Weight > 1.0 = stronger signal.

INTENT_PATTERNS: dict[str, list[tuple[str, float]]] = {
    "order_status": [
        (r"\border\b", 1.0),
        (r"\btrack\b", 1.2),
        (r"\bwhere\b.{0,20}\border\b", 1.5),
        (r"\bstatus\b", 1.0),
        (r"\bORD\d+\b", 2.0),          # literal order ID
        (r"\bkahan\b", 1.0),           # Hindi: where
        (r"\bparcel\b", 0.9),
        (r"\bpackage\b", 0.9),
        (r"\bshipment\b", 1.0),
        (r"\bdónde\b", 1.0),           # Spanish: where
        (r"\bpedido\b", 1.0),          # Spanish: order
        (r"\bdelivery status\b", 1.5),
        (r"\bnot received\b", 1.0),
        (r"\bhaven'?t received\b", 1.0),
        (r"\bexpected delivery\b", 1.2),
        (r"\bwhen.*arrive\b", 1.0),
        (r"\barrived\b", 0.8),
    ],
    "cancel_order": [
        (r"\bcancel\b", 2.0),
        (r"\bcancellation\b", 1.8),
        (r"\bstop.*order\b", 1.5),
        (r"\bdon't want\b", 1.0),
        (r"\bcancel karna\b", 1.8),    # Hindi
        (r"\bcancelar\b", 1.8),        # Spanish
        (r"\bcancelación\b", 1.8),
    ],
    "refund_request": [
        (r"\brefund\b", 2.0),
        (r"\bmoney back\b", 1.8),
        (r"\bget.*money\b", 1.2),
        (r"\bpaise wapas\b", 1.8),     # Hindi: money back
        (r"\preembolso\b", 1.8),       # Spanish: refund
        (r"\bchar?geback\b", 1.5),
        (r"\brefund nahi\b", 1.8),
    ],
    "return_request": [
        (r"\breturn\b", 2.0),
        (r"\bsend.*back\b", 1.5),
        (r"\bexchange\b", 1.5),
        (r"\bwapas\b", 1.5),           # Hindi: back
        (r"\bdamaged\b", 1.2),
        (r"\bdefective\b", 1.2),
        (r"\bbroken\b", 1.2),
        (r"\bwrong.*product\b", 1.5),
        (r"\bwrong.*item\b", 1.5),
        (r"\bdevuelva\b", 1.5),        # Spanish: return
        (r"\bdevolución\b", 1.5),
    ],
    "payment_issue": [
        (r"\bpayment\b", 1.5),
        (r"\bcharged\b", 1.5),
        (r"\bdeducted\b", 1.8),
        (r"\btransaction\b", 1.5),
        (r"\bdouble charged\b", 2.0),
        (r"\bpago\b", 1.5),            # Spanish: payment
        (r"\bbhugtan\b", 1.5),         # Hindi: payment
        (r"\bUTR\b", 2.0),
        (r"\bUPI\b", 1.2),
        (r"\bfailed.*payment\b", 1.8),
        (r"\bpayment.*failed\b", 1.8),
        (r"\bmoney.*deducted\b", 2.0),
        (r"\bnot.*credited\b", 1.5),
    ],
    "delivery_issue": [
        (r"\bdelivery\b", 1.0),
        (r"\bdeliver\b", 1.0),
        (r"\bdelivered\b", 1.0),
        (r"\bnot.*delivered\b", 1.8),
        (r"\blate\b", 1.0),
        (r"\bdelay\b", 1.5),
        (r"\bdelayed\b", 1.5),
        (r"\boutside\b.{0,10}\bdoor\b", 1.0),
        (r"\bdelivery agent\b", 1.5),
        (r"\bmissing\b", 1.2),
        (r"\bnot arrived\b", 1.5),
        (r"\bdin nahi aaya\b", 1.5),   # Hindi
        (r"\bno llegó\b", 1.5),        # Spanish
    ],
    "complaint": [
        (r"\bcomplaint\b", 2.0),
        (r"\bterrible\b", 1.5),
        (r"\bawful\b", 1.5),
        (r"\bhorrible\b", 1.5),
        (r"\bdisgusting\b", 1.5),
        (r"\bunacceptable\b", 1.5),
        (r"\bworst\b", 1.5),
        (r"\bfraud\b", 2.0),
        (r"\bscam\b", 2.0),
        (r"\bcheat\b", 1.8),
        (r"\bbad.*service\b", 1.5),
        (r"\bpoor.*quality\b", 1.5),
        (r"\bfake\b", 1.8),
        (r"\bnever.*buy\b", 1.5),
    ],
    "faq": [
        (r"\bhow.*work\b", 1.0),
        (r"\bwhat.*policy\b", 1.2),
        (r"\breturn.*policy\b", 1.5),
        (r"\bshipping.*policy\b", 1.5),
        (r"\bpayment.*method\b", 1.2),
        (r"\baccept\b.{0,15}\bpayment\b", 1.2),
        (r"\bfree.*deliver\b", 1.2),
        (r"\bdiscount\b", 1.0),
        (r"\bcoupon\b", 1.0),
        (r"\bpromo\b", 1.0),
        (r"\bhours\b", 0.8),
        (r"\bcontact\b", 0.8),
        (r"\bhelp\b", 0.7),
        (r"\bsupport\b", 0.7),
        (r"\bwhen.*open\b", 1.0),
        (r"\bemi\b", 1.0),
        (r"\bwarranty\b", 1.2),
    ],
    "greeting": [
        (r"\bhello\b", 1.5),
        (r"\bhi\b(?!\w)", 1.5),
        (r"\bhey\b", 1.2),
        (r"\bgood morning\b", 1.5),
        (r"\bgood afternoon\b", 1.5),
        (r"\bgood evening\b", 1.5),
        (r"\bnamaste\b", 1.5),
        (r"\bnmste\b", 1.2),
        (r"\bhola\b", 1.5),
        (r"\bstart\b", 0.8),
    ],
}


class IntentDetector:
    """Fast rule-based intent detector with confidence scoring."""

    def detect(self, text: str) -> IntentResult:
        """
        Classify text into an intent.
        Returns IntentResult with intent, confidence (0.0–1.0), and matched keywords.
        """
        text_lower = text.lower().strip()

        scores: dict[str, float] = {}
        all_matched: dict[str, list[str]] = {}

        for intent, patterns in INTENT_PATTERNS.items():
            score = 0.0
            matched = []
            for pattern, weight in patterns:
                if re.search(pattern, text_lower, re.IGNORECASE):
                    score += weight
                    matched.append(pattern.replace(r"\b", "").strip())

            if score > 0:
                scores[intent] = score
                all_matched[intent] = matched

        # Check for bare order ID pattern (e.g., ORD123456)
        if re.search(r"\bord\d{4,}\b", text_lower, re.IGNORECASE):
            scores["order_status"] = scores.get("order_status", 0) + 3.0

        if not scores:
            return IntentResult("fallback", 0.0, [])

        best_intent = max(scores, key=lambda k: scores[k])
        total_score = sum(scores.values())
        confidence = min(scores[best_intent] / (total_score + 1e-9), 1.0)

        # Normalize confidence to a 0–1 range
        raw = scores[best_intent]
        confidence = min(raw / 5.0, 1.0)   # 5.0 = typical max single-intent score

        return IntentResult(
            intent=best_intent,
            confidence=round(confidence, 3),
            matched_keywords=all_matched.get(best_intent, [])[:5],
        )

    def extract_order_id(self, text: str) -> Optional[str]:
        """Extract an Order ID from text (e.g., ORD123456)."""
        match = re.search(r"\b(ORD\d{4,})\b", text, re.IGNORECASE)
        if match:
            return match.group(1).upper()
        # Also handle plain numeric IDs if prefixed differently
        match2 = re.search(r"\border[:\s#]*(\d{5,})\b", text, re.IGNORECASE)
        if match2:
            return f"ORD{match2.group(1)}"
        return None
