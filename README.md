# ShopBot — E-Commerce Customer Support Telegram Bot

> 🤖 A production-ready, AI-powered customer support chatbot for e-commerce platforms — built in Python with async Telegram integration, multi-language NLP, semantic FAQ search, and intelligent escalation.

---

## 🏗️ Architecture

```
c-bot/
├── main.py                    ← Entry point
├── requirements.txt
├── .env                       ← Your secrets (not committed)
│
├── bot/
│   └── handlers/
│       ├── command_handlers.py   ← /start /track /refund etc.
│       ├── message_handler.py    ← NLP pipeline (free-text)
│       ├── callback_handler.py   ← InlineKeyboard buttons
│       └── error_handler.py      ← Global error handling
│
├── nlp/
│   ├── intent_detector.py     ← Keyword + regex intent classification
│   ├── sentiment_analyzer.py  ← Lexicon-based sentiment (pos/neu/neg)
│   ├── language_detector.py   ← EN/HI/ES detection
│   └── faq_engine.py          ← FAISS semantic search + keyword fallback
│
├── services/
│   ├── decision_engine.py     ← Core routing logic
│   └── escalation_service.py  ← Ticket creation + notification
│
├── database/
│   └── db_manager.py          ← Async SQLite (users, sessions, tickets, logs)
│
├── data/
│   ├── faq_data.py            ← 20+ FAQ entries (EN/HI/ES)
│   └── order_data.py          ← Mock order database + formatters
│
└── utils/
    ├── keyboards.py           ← All InlineKeyboard builders
    ├── message_formatter.py   ← Response templates
    ├── logger.py              ← Loguru configuration
    └── rate_limiter.py        ← Sliding-window rate limiter
```

---

## ⚡ Quick Setup (5 Minutes)

### Step 1 — Create a Telegram Bot

1. Open Telegram → search **@BotFather**
2. Send `/newbot`
3. Follow prompts → you'll get a **bot token** like:
   ```
   7123456789:AAHxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```

### Step 2 — Clone & Install

```bash
# Navigate to project
cd d:\projectAiml\c-bot

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3 — Configure Environment

```bash
# Edit .env file (already created)
# Set your bot token:
TELEGRAM_BOT_TOKEN=7123456789:AAHxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### Step 4 — Run the Bot

```bash
python main.py
```

You should see:

```
  ____  _                 ____        _
 / ___|| |__   ___  _ __ | __ )  ___ | |_
 \___ \| '_ \ / _ \| '_ \|  _ \ / _ \| __|
...

🚀 ShopBot is LIVE! Listening for messages...
```

Open Telegram → search your bot → `/start` 🎉

---

## 🧠 How It Works

```
User Message
     │
     ▼
Rate Limiter ──── Too many? → Warn user
     │
     ▼
Language Detector (EN / HI / ES)
     │
     ▼
Intent Detector (keyword + regex scoring)
     │
     ▼
Sentiment Analyzer (lexicon-based)
     │
     ▼
Decision Engine
     │
     ├── Normal? ──► FAQ Search / Order Lookup / Handler
     │
     └── Angry / Complex? ──► Escalation Service
                                    │
                                    ▼
                             Create DB Ticket
                             Notify User
```

---

## 🎯 Supported Intents

| Intent | Example |
|--------|---------|
| `order_status` | "Where is my order?" / "ORD100001" |
| `cancel_order` | "Cancel my order" / "cancel karna hai" |
| `refund_request` | "I want a refund" / "paise wapas do" |
| `return_request` | "Return damaged item" / "product wapas karna" |
| `payment_issue` | "Money deducted no order" / "payment failed" |
| `delivery_issue` | "Not delivered yet" / "delivery delay" |
| `complaint` | "Terrible service!" / "worst experience" |
| `faq` | "What is return policy?" / "free shipping?" |
| `greeting` | "hi" / "hello" / "namaste" |
| `fallback` | Unknown queries → suggest options |

---

## 🌐 Language Support

| Language | Detection |
|----------|-----------|
| 🇬🇧 English | Full |
| 🇮🇳 Hindi (transliterated) | `kahan`, `mera`, `nahi`, `wapas`... |
| 🇮🇳 Hindi (Devanagari) | `मेरा ऑर्डर कहाँ है?` |
| 🇪🇸 Spanish | `dónde`, `pedido`, `cancelar`... |

---

## 📦 Demo Order IDs (for testing)

| Order ID | Status |
|----------|--------|
| `ORD100001` | ✅ Delivered |
| `ORD100002` | 🏃 Out for Delivery |
| `ORD100003` | 🚚 Shipped |
| `ORD100004` | ⏳ Processing |
| `ORD100005` | ❌ Cancelled (refund done) |
| `ORD100006` | 🔄 Return Initiated |

---

## 🧪 Test Scenarios

```
# 1. Order tracking
"Where is my order?"          → asks for Order ID
"ORD100002"                   → shows live tracking card

# 2. Hindi query
"Mera order kahan hai?"       → responds with Order ID prompt

# 3. Angry user → escalation
"This is terrible service!"   → apologizes + creates ticket automatically

# 4. Tracking by ID
/track ORD100001              → instant status card with action buttons

# 5. FAQ
"What is your return policy?" → full return policy answer

# 6. Spanish
"¿Dónde está mi pedido?"     → asks for Order ID in Spanish

# 7. Human agent
/escalate                     → confirm → ticket created

# 8. Damaged product
"I received a damaged phone"  → return instructions + escalation
```

---

## 📊 Database Schema

The bot automatically creates an SQLite database at `database/chatbot.db`:

| Table | Purpose |
|-------|---------|
| `users` | User profiles, message counts |
| `sessions` | Conversation sessions per user |
| `conversation_logs` | Full message history with NLP tags |
| `support_tickets` | Escalated issues (open/in_progress/resolved) |
| `order_queries` | Analytics on order lookup patterns |

---

## 🛡️ Features

- ✅ **Rate limiting** — 20 messages/min per user
- ✅ **FAISS semantic search** — finds closest FAQ even with typos
- ✅ **Keyword fallback** — works even without ML libraries
- ✅ **Rotating logs** — `logs/shopbot.log` + `logs/errors.log`
- ✅ **Async SQLite** — non-blocking database operations
- ✅ **Global error handler** — bot never crashes
- ✅ **Structured responses** — Markdown formatted, with action buttons
- ✅ **Session tracking** — context preserved across messages

---

## 💡 Production Checklist

- [ ] Replace mock order data with real API/DB calls
- [ ] Add webhook mode instead of polling (for production)
- [ ] Connect to real payment gateway for payment issue resolution
- [ ] Set up SMS/email notifications for ticket creation
- [ ] Add admin panel commands (view tickets, resolve, etc.)
- [ ] Deploy to a VPS / cloud (Railway, Render, EC2)

---

## 📞 Helpline (Demo)
- 📞 `1800-XXX-XXXX` (Toll Free)
- 📧 `support@shopbot.com`
- 🤖 Available 24/7 via this bot
