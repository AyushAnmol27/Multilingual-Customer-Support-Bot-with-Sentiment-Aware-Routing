"""
nlp/language_detector.py
────────────────────────
Simple, fast language detection with fallback.
Uses langdetect library with handcrafted Hindi keyword overrides.
"""

from dataclasses import dataclass
from loguru import logger

try:
    from langdetect import detect, DetectorFactory, LangDetectException
    DetectorFactory.seed = 42   # deterministic results
    LANGDETECT_AVAILABLE = True
except ImportError:
    LANGDETECT_AVAILABLE = False
    logger.warning("langdetect not installed — defaulting to English")


@dataclass
class LanguageResult:
    code: str       # e.g., 'en', 'hi', 'es'
    name: str       # e.g., 'English', 'Hindi', 'Spanish'
    confidence: str # high / medium / low


LANGUAGE_NAMES = {
    "en": "English",
    "hi": "Hindi",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "pt": "Portuguese",
    "ar": "Arabic",
    "zh-cn": "Chinese",
    "ja": "Japanese",
    "ko": "Korean",
}

# Devanagari script range — definitely Hindi/Marathi
DEVANAGARI_RANGE = ("\u0900", "\u097F")

# Common Hindi transliteration keywords
HINDI_KEYWORDS = {
    "kahan", "mera", "order", "kab", "milega", "nahi", "hai", "aaya",
    "bahut", "accha", "kharab", "wapas", "paise", "refund", "cancel",
    "karna", "dena", "dijiye", "batao", "please", "bhai", "yaar",
    "kya", "ho", "gaya", "kar", "do", "bata", "abhi", "tak",
    "mujhe", "mila", "nahi", "hua", "tha", "raha", "rahe",
}

SPANISH_KEYWORDS = {
    "dónde", "donde", "mi", "pedido", "quiero", "cancelar", "reembolso",
    "devolver", "pago", "gracias", "ayuda", "problema", "error",
    "hola", "cómo", "cuando", "cuándo", "está", "no", "sí",
}


class LanguageDetector:
    """Detect message language with Hindi transliteration support."""

    def detect(self, text: str) -> LanguageResult:
        """Detect language of the given text."""
        text_stripped = text.strip()

        # ── Check for Devanagari script (native Hindi) ────────────────────────
        for char in text_stripped:
            if DEVANAGARI_RANGE[0] <= char <= DEVANAGARI_RANGE[1]:
                return LanguageResult("hi", "Hindi", "high")

        tokens = set(text_stripped.lower().split())

        # ── Hindi transliteration check ───────────────────────────────────────
        hi_matches = tokens.intersection(HINDI_KEYWORDS)
        es_matches = tokens.intersection(SPANISH_KEYWORDS)

        if len(hi_matches) >= 2:
            return LanguageResult("hi", "Hindi", "high" if len(hi_matches) >= 3 else "medium")

        if len(es_matches) >= 2:
            return LanguageResult("es", "Spanish", "high" if len(es_matches) >= 3 else "medium")

        # ── Use langdetect for everything else ────────────────────────────────
        if LANGDETECT_AVAILABLE and len(text_stripped) >= 5:
            try:
                code = detect(text_stripped)
                # Map zh-cn, zh-tw → zh
                if code.startswith("zh"):
                    code = "zh"
                lang_name = LANGUAGE_NAMES.get(code, code.upper())
                confidence = "high" if len(text_stripped) > 20 else "medium"
                return LanguageResult(code, lang_name, confidence)
            except (LangDetectException, Exception):
                pass

        return LanguageResult("en", "English", "low")

    def get_greeting(self, lang_code: str) -> str:
        """Return a language-appropriate greeting string."""
        greetings = {
            "hi": "नमस्ते! मैं ShopBot हूँ। 🙏",
            "es": "¡Hola! Soy ShopBot. 👋",
            "en": "Hello! I'm ShopBot. 👋",
        }
        return greetings.get(lang_code, greetings["en"])

    def get_fallback_prompt(self, lang_code: str) -> str:
        """Return a language-appropriate 'please rephrase' prompt."""
        prompts = {
            "hi": "मुझे समझ नहीं आया। क्या आप दोबारा बता सकते हैं?",
            "es": "No entendí eso. ¿Puedes reformularlo, por favor?",
            "en": "I didn't quite understand that. Could you rephrase or choose an option below?",
        }
        return prompts.get(lang_code, prompts["en"])
