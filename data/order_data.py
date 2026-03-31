"""
data/order_data.py
──────────────────
Simulated order database for demonstration.
In production, replace with actual DB / API calls.
"""

from datetime import datetime, timedelta

# ── Simulated order records ──────────────────────────────────────────────────
MOCK_ORDERS: dict[str, dict] = {
    "ORD100001": {
        "order_id": "ORD100001",
        "customer_name": "Rahul Sharma",
        "product": "Samsung Galaxy S24 Ultra",
        "price": 124999,
        "status": "delivered",
        "order_date": (datetime.now() - timedelta(days=10)).strftime("%d %b %Y"),
        "delivery_date": (datetime.now() - timedelta(days=3)).strftime("%d %b %Y"),
        "tracking_id": "FEDEX7821903",
        "courier": "FedEx",
        "address": "123 MG Road, Bangalore, KA 560001",
    },
    "ORD100002": {
        "order_id": "ORD100002",
        "customer_name": "Priya Patel",
        "product": "Nike Air Max 90",
        "price": 8999,
        "status": "out_for_delivery",
        "order_date": (datetime.now() - timedelta(days=5)).strftime("%d %b %Y"),
        "delivery_date": datetime.now().strftime("%d %b %Y"),
        "tracking_id": "DTDC9932541",
        "courier": "DTDC",
        "address": "45 Linking Road, Mumbai, MH 400050",
    },
    "ORD100003": {
        "order_id": "ORD100003",
        "customer_name": "Amit Kumar",
        "product": "LG 55\" 4K OLED TV",
        "price": 89999,
        "status": "shipped",
        "order_date": (datetime.now() - timedelta(days=2)).strftime("%d %b %Y"),
        "expected_delivery": (datetime.now() + timedelta(days=3)).strftime("%d %b %Y"),
        "tracking_id": "BLUEDRT4872",
        "courier": "Blue Dart",
        "address": "7 Civil Lines, Delhi, DL 110054",
    },
    "ORD100004": {
        "order_id": "ORD100004",
        "customer_name": "Sneha Reddy",
        "product": "Lakme Foundation Set",
        "price": 1299,
        "status": "processing",
        "order_date": datetime.now().strftime("%d %b %Y"),
        "expected_delivery": (datetime.now() + timedelta(days=5)).strftime("%d %b %Y"),
        "tracking_id": None,
        "courier": "Delhivery",
        "address": "22 Jubilee Hills, Hyderabad, TS 500033",
    },
    "ORD100005": {
        "order_id": "ORD100005",
        "customer_name": "Vikram Singh",
        "product": "Apple MacBook Air M3",
        "price": 114900,
        "status": "cancelled",
        "order_date": (datetime.now() - timedelta(days=8)).strftime("%d %b %Y"),
        "cancellation_date": (datetime.now() - timedelta(days=6)).strftime("%d %b %Y"),
        "refund_status": "processed",
        "refund_date": (datetime.now() - timedelta(days=4)).strftime("%d %b %Y"),
        "tracking_id": None,
        "courier": None,
        "address": "88 Park Street, Kolkata, WB 700016",
    },
    "ORD100006": {
        "order_id": "ORD100006",
        "customer_name": "Anita Joshi",
        "product": "Whirlpool 8KG Washing Machine",
        "price": 32999,
        "status": "return_initiated",
        "order_date": (datetime.now() - timedelta(days=15)).strftime("%d %b %Y"),
        "delivery_date": (datetime.now() - timedelta(days=7)).strftime("%d %b %Y"),
        "return_pickup": (datetime.now() + timedelta(days=1)).strftime("%d %b %Y"),
        "refund_status": "pending",
        "tracking_id": "BLUEDRT9901",
        "courier": "Blue Dart",
        "address": "34 Baner Road, Pune, MH 411045",
    },
}


def get_order_status_message(order_id: str) -> str:
    """Return a formatted status message for a given order ID."""
    order_id = order_id.upper().strip()
    order = MOCK_ORDERS.get(order_id)

    if not order:
        return (
            f"❌ *Order Not Found*\n\n"
            f"No order found with ID `{order_id}`.\n\n"
            "Please double-check and try again, or type /support for help."
        )

    status_map = {
        "processing": _processing_msg,
        "shipped": _shipped_msg,
        "out_for_delivery": _out_for_delivery_msg,
        "delivered": _delivered_msg,
        "cancelled": _cancelled_msg,
        "return_initiated": _return_msg,
    }

    builder = status_map.get(order["status"], _unknown_msg)
    return builder(order)


# ── Status message builders ──────────────────────────────────────────────────

def _processing_msg(o: dict) -> str:
    return (
        f"📋 *Order Status — Processing*\n\n"
        f"🛍️ *Product*: {o['product']}\n"
        f"💰 *Amount*: ₹{o['price']:,}\n"
        f"📅 *Order Date*: {o['order_date']}\n"
        f"📦 *Courier*: {o['courier']}\n"
        f"🏠 *Delivery To*: {o['address']}\n\n"
        f"⏳ Your order is being *packed and processed*.\n"
        f"📅 *Expected Delivery*: {o.get('expected_delivery', 'TBD')}\n\n"
        f"_You'll receive a tracking ID once shipped!_"
    )


def _shipped_msg(o: dict) -> str:
    return (
        f"🚚 *Order Status — Shipped*\n\n"
        f"🛍️ *Product*: {o['product']}\n"
        f"💰 *Amount*: ₹{o['price']:,}\n"
        f"📅 *Order Date*: {o['order_date']}\n"
        f"📦 *Courier*: {o['courier']}\n"
        f"🔎 *Tracking ID*: `{o.get('tracking_id', 'N/A')}`\n"
        f"🏠 *Delivery To*: {o['address']}\n\n"
        f"✅ Your order is *on its way*!\n"
        f"📅 *Expected Delivery*: {o.get('expected_delivery', 'TBD')}"
    )


def _out_for_delivery_msg(o: dict) -> str:
    return (
        f"🏃 *Order Status — Out for Delivery!*\n\n"
        f"🛍️ *Product*: {o['product']}\n"
        f"💰 *Amount*: ₹{o['price']:,}\n"
        f"📦 *Courier*: {o['courier']}\n"
        f"🔎 *Tracking ID*: `{o.get('tracking_id', 'N/A')}`\n"
        f"🏠 *Delivery To*: {o['address']}\n\n"
        f"🎉 Your order will be *delivered today* (by 9 PM)!\n"
        f"📞 The delivery agent will call you before arriving.\n\n"
        f"_Please keep your phone reachable._"
    )


def _delivered_msg(o: dict) -> str:
    return (
        f"✅ *Order Status — Delivered!*\n\n"
        f"🛍️ *Product*: {o['product']}\n"
        f"💰 *Amount*: ₹{o['price']:,}\n"
        f"📅 *Delivered On*: {o.get('delivery_date', 'N/A')}\n"
        f"📦 *Courier*: {o['courier']}\n"
        f"🏠 *Delivered To*: {o['address']}\n\n"
        f"😊 Hope you're enjoying your purchase!\n\n"
        f"Need to *return or refund*? Type /return or /refund"
    )


def _cancelled_msg(o: dict) -> str:
    return (
        f"❌ *Order Status — Cancelled*\n\n"
        f"🛍️ *Product*: {o['product']}\n"
        f"💰 *Amount*: ₹{o['price']:,}\n"
        f"📅 *Order Date*: {o['order_date']}\n"
        f"📅 *Cancelled On*: {o.get('cancellation_date', 'N/A')}\n\n"
        f"💰 *Refund Status*: {o.get('refund_status', 'N/A').title()}\n"
        f"📅 *Refund Date*: {o.get('refund_date', 'N/A')}\n\n"
        f"_If you haven't received your refund, type /refund for help._"
    )


def _return_msg(o: dict) -> str:
    return (
        f"🔄 *Order Status — Return Initiated*\n\n"
        f"🛍️ *Product*: {o['product']}\n"
        f"💰 *Amount*: ₹{o['price']:,}\n"
        f"📅 *Delivered On*: {o.get('delivery_date', 'N/A')}\n"
        f"🚚 *Pickup Scheduled*: {o.get('return_pickup', 'TBD')}\n\n"
        f"💰 *Refund Status*: {o.get('refund_status', 'Pending').title()}\n\n"
        f"_Refund will be processed within 5–7 days after pickup._"
    )


def _unknown_msg(o: dict) -> str:
    return (
        f"🔍 *Order Found — Status Unclear*\n\n"
        f"Order ID: `{o['order_id']}`\n"
        f"Product: {o['product']}\n\n"
        f"Please contact our support team for more details.\n"
        f"Type /escalate to reach a human agent."
    )
