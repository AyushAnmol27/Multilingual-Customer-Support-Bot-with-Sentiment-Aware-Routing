"""
nlp/sentiment_analyzer.py
──────────────────────────
Lexicon-based sentiment analysis with multilingual support.
Classifies text as: positive / neutral / negative
"""

import re
from dataclasses import dataclass


@dataclass
class SentimentResult:
    label: str          # positive / neutral / negative
    score: float        # -1.0 to +1.0
    emoji: str
    intensity: str      # mild / moderate / strong


# ── Sentiment lexicons ────────────────────────────────────────────────────────

POSITIVE_WORDS = {
    # English
    "great", "excellent", "wonderful", "amazing", "fantastic", "love", "happy",
    "satisfied", "helpful", "good", "nice", "best", "perfect", "awesome", "thank",
    "thanks", "appreciate", "pleased", "brilliant", "outstanding", "superb",
    "fast", "quick", "prompt", "efficient", "professional", "friendly",
    # Hindi (transliterated)
    "accha", "badhiya", "shukriya", "dhanyawad", "khush", "theek",
    # Spanish
    "gracias", "excelente", "bueno", "perfecto", "genial", "maravilloso",
    "feliz", "contento", "rápido",
}

NEGATIVE_WORDS = {
    # English — mild
    "bad", "poor", "issue", "problem", "wrong", "slow", "late", "missing",
    "confused", "unclear", "wait", "waiting",
    # English — moderate
    "frustrated", "disappointed", "unhappy", "annoyed", "upset", "angry",
    "horrible", "terrible", "awful", "broken", "damaged", "defective",
    "useless", "incompetent", "pathetic", "ridiculous", "cheating",
    # English — strong
    "furious", "disgusting", "outrageous", "unacceptable", "worst",
    "fraud", "scam", "ridiculous", "disgusted", "criminal",
    "never again", "lawsuit", "legal action", "refund immediately",
    "total waste", "complete waste", "absolute worst",
    # Hindi
    "bekaar", "kharab", "bahut bura", "gussa", "tang", "pareshaan",
    # Spanish
    "malo", "terrible", "horrible", "enojado", "frustrado", "péssimo",
}

INTENSIFIERS = {
    "very", "so", "extremely", "really", "absolutely", "completely",
    "totally", "utterly", "deeply", "highly", "incredibly", "terribly",
    "bahut",   # Hindi: very
    "muy",     # Spanish: very
}

NEGATIONS = {
    "not", "never", "no", "don't", "didn't", "doesn't", "won't", "can't",
    "cannot", "isn't", "wasn't", "nahi", "na", "no",
}

ANGER_PHRASES = [
    r"\bworst.*ever\b",
    r"\bterrible\s+service\b",
    r"\bawful\s+experience\b",
    r"\bscam\b",
    r"\bfraud\b",
    r"\bcheating\b",
    r"\blegal action\b",
    r"\blawsuit\b",
    r"\bnever.*again\b",
    r"\bwaste.*money\b",
    r"\bsteal\b",
    r"\bcheat\b",
    r"\bfaking\b",
    r"\bfake.*product\b",
    r"\bgorila\b",            # Spanish angry slang
    r"\bestafa\b",            # Spanish: scam
    r"\bthoda sa gussa\b",    # Hindi: a bit angry
    r"\bbahut gussa\b",       # Hindi: very angry
    r"\bghanta\b",            # Hindi expletive
]

EXCLAMATION_BOOST = 0.1     # each ! adds to negativity


class SentimentAnalyzer:
    """Lightweight lexicon-based sentiment analyzer."""

    def analyze(self, text: str) -> SentimentResult:
        """Analyze the sentiment of the given text."""
        text_lower = text.lower().strip()
        tokens = re.findall(r"\b\w+\b", text_lower)

        # ── Anger phrase detection (strong signal) ───────────────────────────
        for phrase in ANGER_PHRASES:
            if re.search(phrase, text_lower, re.IGNORECASE):
                return SentimentResult(
                    label="negative",
                    score=-0.9,
                    emoji="😠",
                    intensity="strong",
                )

        # ── Token scoring ────────────────────────────────────────────────────
        score = 0.0
        neg_active = False

        for i, token in enumerate(tokens):
            if token in NEGATIONS:
                neg_active = True
                continue

            multiplier = 1.0
            # Check previous token for intensifier
            if i > 0 and tokens[i - 1] in INTENSIFIERS:
                multiplier = 1.5

            if token in POSITIVE_WORDS:
                if neg_active:
                    score -= 0.5 * multiplier
                    neg_active = False
                else:
                    score += 0.5 * multiplier

            elif token in NEGATIVE_WORDS:
                if neg_active:
                    score += 0.3 * multiplier     # double negative = mild positive
                    neg_active = False
                else:
                    score -= 0.5 * multiplier
            else:
                if neg_active and i < len(tokens) - 1:
                    # Negation still pending — carry forward one token
                    pass
                else:
                    neg_active = False

        # ── Exclamation marks add emotional intensity ─────────────────────────
        excl_count = text.count("!")
        if score < 0:
            score -= excl_count * EXCLAMATION_BOOST
        elif score > 0:
            score += excl_count * EXCLAMATION_BOOST

        # ── All-caps boosts intensity ─────────────────────────────────────────
        caps_words = sum(1 for w in text.split() if w.isupper() and len(w) > 2)
        if caps_words >= 2:
            if score < 0:
                score *= 1.3
            elif score > 0:
                score *= 1.2

        # Clamp to [-1, 1]
        score = max(-1.0, min(1.0, score))

        # ── Label assignment ─────────────────────────────────────────────────
        if score >= 0.2:
            label, emoji = "positive", "🙂"
        elif score <= -0.2:
            label, emoji = "negative", "😠"
        else:
            label, emoji = "neutral", "😐"

        # ── Intensity ────────────────────────────────────────────────────────
        abs_score = abs(score)
        if abs_score >= 0.7:
            intensity = "strong"
        elif abs_score >= 0.35:
            intensity = "moderate"
        else:
            intensity = "mild"

        return SentimentResult(
            label=label,
            score=round(score, 3),
            emoji=emoji,
            intensity=intensity,
        )

    def is_escalation_sentiment(self, result: SentimentResult) -> bool:
        """Return True if sentiment warrants immediate escalation."""
        return result.label == "negative" and result.intensity in ("moderate", "strong")
