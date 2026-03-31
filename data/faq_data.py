"""
data/faq_data.py
─────────────────
FAQ knowledge base for the e-commerce support bot.
Covers order, payment, return, shipping, account topics
in English, Hindi, and Spanish.
"""

FAQ_DATA = [
    # ── Order Status ────────────────────────────────────────────────────────
    {
        "question": "How can I track my order?",
        "answer": (
            "📦 *Track Your Order*\n\n"
            "You can track your order by:\n"
            "1. Entering your *Order ID* here in the chat\n"
            "2. Visiting *My Orders* on our website/app\n"
            "3. Checking the tracking link in your SMS/email\n\n"
            "Just type your Order ID (e.g., *ORD123456*) and I'll fetch the status instantly!"
        ),
        "category": "order_status",
    },
    {
        "question": "Where is my order? I haven't received it yet.",
        "answer": (
            "📦 *Order Location*\n\n"
            "Please share your *Order ID* and I'll check the current status for you right away.\n\n"
            "Typical delivery timelines:\n"
            "• Standard: 5–7 business days\n"
            "• Express: 1–2 business days\n"
            "• Same-day: by 9 PM today"
        ),
        "category": "order_status",
    },
    {
        "question": "Mera order kahan hai? (Hindi)",
        "answer": (
            "📦 *Order Status (Hindi)*\n\n"
            "Apna *Order ID* share karein, main turant status check karta hoon! 🙂\n\n"
            "Aap *My Orders* section mein bhi apna order track kar sakte hain."
        ),
        "category": "order_status",
    },
    {
        "question": "¿Dónde está mi pedido? (Spanish)",
        "answer": (
            "📦 *Estado del Pedido*\n\n"
            "Por favor comparte tu *ID de pedido* y verificaré el estado de inmediato.\n\n"
            "También puedes rastrear tu pedido en la sección *Mis Pedidos*."
        ),
        "category": "order_status",
    },
    # ── Cancellation ─────────────────────────────────────────────────────────
    {
        "question": "How do I cancel my order?",
        "answer": (
            "❌ *Cancel Your Order*\n\n"
            "Orders can be cancelled *before dispatch*. Here's how:\n"
            "1. Go to *My Orders* → Select the order\n"
            "2. Tap *Cancel Order* → Choose a reason\n"
            "3. Refund processed in 3–5 business days\n\n"
            "If the order is already shipped, you'll need to *Return* it after delivery.\n"
            "Type your Order ID here to check if cancellation is still possible."
        ),
        "category": "cancel_order",
    },
    {
        "question": "I want to cancel my order immediately!",
        "answer": (
            "❌ *Order Cancellation*\n\n"
            "I'll help you cancel right away! Please share your *Order ID* so I can check "
            "if cancellation is still possible (only available before dispatch).\n\n"
            "If already dispatched → we'll initiate a *return + refund* for you."
        ),
        "category": "cancel_order",
    },
    # ── Refund ──────────────────────────────────────────────────────────────
    {
        "question": "How do I get a refund?",
        "answer": (
            "💰 *Refund Policy*\n\n"
            "Refunds are processed within *5–7 business days* after we receive the returned item.\n\n"
            "Refund Timeline:\n"
            "• UPI / Wallets: 1–2 days\n"
            "• Credit/Debit Card: 3–5 days\n"
            "• Net Banking: 3–5 days\n"
            "• COD → Bank Transfer: 5–7 days\n\n"
            "To initiate a refund, first raise a *return request* with your Order ID."
        ),
        "category": "refund_request",
    },
    {
        "question": "Refund nahi mila abhi tak (Hindi)",
        "answer": (
            "💰 *Refund Status*\n\n"
            "Agar aapka refund nahi mila, please apna *Order ID* share karein.\n"
            "Main turant check karta hoon!\n\n"
            "Refund timeline:\n"
            "• UPI/Wallet: 1-2 din\n"
            "• Card: 3-5 din\n"
            "• Bank transfer: 5-7 din"
        ),
        "category": "refund_request",
    },
    # ── Return ───────────────────────────────────────────────────────────────
    {
        "question": "How do I return a product?",
        "answer": (
            "🔄 *Return a Product*\n\n"
            "Returns are accepted within *10 days* of delivery for most categories.\n\n"
            "Steps to Return:\n"
            "1. Go to *My Orders* → Select the order\n"
            "2. Tap *Return Item* → Choose reason (Damaged / Wrong item / Not needed)\n"
            "3. Schedule a pickup at your doorstep (FREE)\n"
            "4. Refund in 5–7 days after pickup\n\n"
            "📌 *Non-returnable*: Perishables, intimate wear, digital products"
        ),
        "category": "return_request",
    },
    {
        "question": "I received a damaged product",
        "answer": (
            "😟 *Damaged Product — We're Sorry!*\n\n"
            "Please share:\n"
            "1. Your *Order ID*\n"
            "2. A *photo* of the damaged item\n\n"
            "We will:\n"
            "• Arrange an immediate *pickup + replacement*\n"
            "• Process a *full refund* if replacement isn't available\n"
            "• Escalate to quality team\n\n"
            "No questions asked — your satisfaction is our priority! 🙏"
        ),
        "category": "return_request",
    },
    # ── Payment ──────────────────────────────────────────────────────────────
    {
        "question": "I was charged but order not placed.",
        "answer": (
            "💳 *Payment Deducted — Order Not Placed*\n\n"
            "Don't worry! This happens sometimes. Here's what to do:\n\n"
            "1. Check your *bank statement* — it may be a temporary hold\n"
            "2. Wait *24 hours* — most auto-reverse\n"
            "3. If not reversed → share your *Transaction ID / UTR Number*\n\n"
            "I'll raise this with our payment team immediately! 🔍"
        ),
        "category": "payment_issue",
    },
    {
        "question": "Payment failed but money got deducted",
        "answer": (
            "💳 *Payment Issue*\n\n"
            "This is a *bank-side issue* in 90% of cases and reverses automatically within 24 hours.\n\n"
            "If not reversed within 24 hours:\n"
            "• Share your *Transaction ID* or *UTR*\n"
            "• We'll provide a *payment reference* for your bank\n"
            "• Or we can convert to *store credits* (instant)"
        ),
        "category": "payment_issue",
    },
    # ── Delivery ─────────────────────────────────────────────────────────────
    {
        "question": "Delivery is taking too long.",
        "answer": (
            "🚚 *Delayed Delivery*\n\n"
            "We apologize for the delay! Share your *Order ID* and I'll:\n"
            "• Check current location of your package\n"
            "• Contact the delivery partner\n"
            "• Provide an updated estimate\n\n"
            "If delayed by more than 5 days beyond the estimate, we'll *auto-refund* shipping charges."
        ),
        "category": "delivery_issue",
    },
    {
        "question": "Delivery agent is not coming / wrong PIN",
        "answer": (
            "🚚 *Delivery Issue*\n\n"
            "Common solutions:\n"
            "1. Ensure your *address & PIN code* are correct\n"
            "2. Check if a *delivery attempt* was made (SMS notification)\n"
            "3. Some partners try 3 times before returning\n\n"
            "Share your Order ID → I'll contact the delivery partner directly for you!"
        ),
        "category": "delivery_issue",
    },
    # ── General FAQ ──────────────────────────────────────────────────────────
    {
        "question": "What are your customer support hours?",
        "answer": (
            "🕒 *Support Hours*\n\n"
            "🤖 *AI Support (this bot)*: 24/7\n"
            "👤 *Human Agents*: 9 AM – 9 PM (Mon–Sun)\n"
            "📞 *Helpline*: 1800-XXX-XXXX (Toll Free)\n"
            "📧 *Email*: support@shopbot.com\n\n"
            "Response time: < 2 hours during business hours"
        ),
        "category": "faq",
    },
    {
        "question": "What payment methods do you accept?",
        "answer": (
            "💳 *Accepted Payment Methods*\n\n"
            "• UPI (PhonePe, GPay, Paytm, BHIM)\n"
            "• Credit / Debit Cards (Visa, Mastercard, RuPay)\n"
            "• Net Banking (All major banks)\n"
            "• Wallets (Amazon Pay, Paytm)\n"
            "• Cash on Delivery (COD) — Available on select orders\n"
            "• EMI — 0% EMI on orders above ₹3000\n"
            "• Buy Now Pay Later (BNPL)"
        ),
        "category": "faq",
    },
    {
        "question": "Do you offer free shipping?",
        "answer": (
            "🚚 *Shipping Policy*\n\n"
            "✅ *Free delivery*: Orders above ₹499\n"
            "💰 *₹49 shipping*: Orders below ₹499\n"
            "⚡ *Express delivery*: ₹99 extra (1–2 days)\n"
            "🏙️ *Same-day*: ₹149 (Select cities before 12 PM)\n\n"
            "Prime/Premium members get *unlimited free delivery* on all orders!"
        ),
        "category": "faq",
    },
    {
        "question": "How do I change my delivery address?",
        "answer": (
            "📍 *Change Delivery Address*\n\n"
            "Address can be changed *before the order is packed*:\n"
            "1. Go to *My Orders* → Select order → *Edit Address*\n"
            "2. Or contact us immediately with your Order ID\n\n"
            "⚠️ *After dispatch*: Address change is not possible. "
            "You'll need to reject delivery and re-order."
        ),
        "category": "faq",
    },
    {
        "question": "How do I contact customer support?",
        "answer": (
            "📞 *Contact Customer Support*\n\n"
            "You're already talking to our AI! Here's more:\n\n"
            "💬 *Chat*: This bot (24/7)\n"
            "📞 *Call*: 1800-XXX-XXXX (9 AM – 9 PM)\n"
            "📧 *Email*: support@shopbot.com\n"
            "🌐 *Website*: Help section in the app\n\n"
            "Type /escalate to connect with a human agent."
        ),
        "category": "faq",
    },
    {
        "question": "What is the return window?",
        "answer": (
            "🔄 *Return Window*\n\n"
            "• Electronics: 7 days\n"
            "• Clothing & Fashion: 10 days\n"
            "• Furniture: 7 days (manufacturing defect only)\n"
            "• Books: 5 days (damaged only)\n"
            "• Grocery / Food: 24 hours\n"
            "• Digital Products: Non-returnable\n\n"
            "All returns are *FREE pickup* from your doorstep."
        ),
        "category": "return_request",
    },
]
