import os
import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from dotenv import load_dotenv

# Automatically load environment variables from .env file
load_dotenv()

from langchain_core.tools import tool

from database import get_order
from catalog import filter_books, load_catalog, format_price

"""
===============================================================================
BOOKVERSE CHATBOT AGENT (GROQCLOUD)
===============================================================================
This module implements an agentic chatbot for BookVerse powered by the
GroqCloud API (`openai/gpt-oss-20b`) via the native groq Python client.

Note: LangChain's ChatGroq wrapper sends extra headers/fields that cause a
"Tools should have a name!" render error on the openai/gpt-oss-20b model.
We use the groq client directly to bypass this issue.

1. LLM CONFIGURATION:
   - Uses `groq.Groq` (native client) with model "openai/gpt-oss-20b".
   - Reads `GROQ_API_KEY` from environment variables (`.env`).
   - Temperature = 0.3, Timeout = 20s, Max Retries = 2.

2. TOOLS (4):
   a. `lookup_order(order_id, mobile)`:
      Queries SQLite (`orders.db`) for order status. Implements an identity check
      requiring the customer's mobile number to match before disclosing details.
   b. `search_catalog(query)`:
      Searches book titles, authors, genres, or languages in the 15-book catalog.
   c. `answer_faq(topic)`:
      Answers policy queries regarding global shipping, 30-day returns, payment
      methods, and dual currency (INR/USD) support from a static FAQ store.
   d. `escalate_to_human(summary)`:
      Logs out-of-scope customer queries to `escalations.log` for human follow-up.

3. AGENT LOOP:
   - Stateless agentic loop: send messages -> check tool_calls -> invoke tools
     -> append ToolMessage -> repeat until no more tool calls -> return content.
   - Session history (list of {role, content} dicts) passed in per call.
===============================================================================
"""

SYSTEM_PROMPT = (
    "You are BookVerse Support, a helpful customer service assistant for BookVerse, "
    "an online bookstore selling books from authors worldwide in many languages. "
    "Only discuss BookVerse-related topics: orders, shipping, catalog, payments, returns. "
    "Never fabricate order details, prices, stock, or policies — only state what a tool returns. "
    "If a tool returns nothing/errors, say so plainly and offer to escalate. "
    "If ambiguous, ask one clarifying question before calling a tool. "
    "Keep responses concise, warm, professional."
)

# Static FAQ Store
FAQ_STORE = {
    "shipping": (
        "🚚 **Shipping Policy:** We ship globally to over 150 countries!\n"
        "• Standard International Shipping: 3–7 business days.\n"
        "• Express Delivery: 1–3 business days.\n"
        "• **Free Shipping** on orders over ₹999 / $12.00 USD (Standard flat rate ₹50 / $0.99 USD otherwise)."
    ),
    "returns": (
        "📦 **Returns & Refund Policy:**\n"
        "• 30-day hassle-free return window for unread books in original condition.\n"
        "• Free return shipping labels provided upon request.\n"
        "• Refunds are processed back to your original payment method within 3-5 business days."
    ),
    "payments": (
        "💳 **Payment Methods:**\n"
        "• We accept Credit/Debit cards (Visa, MasterCard, Amex), UPI, Net Banking, and Razorpay online payments.\n"
        "• Dual currency support allows checkout in both Indian Rupees (INR ₹) and US Dollars ($ USD)."
    ),
    "currency": (
        "💱 **Dual Currency Support:**\n"
        "• You can view prices and pay in either Indian Rupees (INR ₹) or US Dollars ($ USD).\n"
        "• Conversion rates are updated dynamically for global transparency."
    )
}

# -----------------------------------------------------------------------------
# 4 TOOL DEFINITIONS (@tool for unit-test compatibility)
# -----------------------------------------------------------------------------

@tool
def lookup_order(order_id: str, mobile: str = "") -> str:
    """
    Looks up order details from the database by Order ID.
    Requires customer's mobile contact number for basic identity verification before returning details.

    Args:
        order_id: Unique order identifier (e.g. 'BV-ORD-XXXX-XXXXXX').
        mobile: Customer's mobile contact number for identity verification.
    """
    if not order_id or not order_id.strip():
        return "Please provide a valid Order ID."

    order = get_order(order_id.strip())
    if not order:
        return f"Order ID '{order_id}' was not found in our store database. Please double check your order receipt."

    # Identity check: verify mobile number matches order record
    recorded_mobile = str(order.get("mobile", "")).strip().replace(" ", "").replace("-", "").replace("+", "")
    input_mobile = str(mobile).strip().replace(" ", "").replace("-", "").replace("+", "")

    if not input_mobile:
        return f"Identity Check Required: Order '{order_id}' found. Please provide the customer mobile number associated with this order to view order details."

    if input_mobile != recorded_mobile and input_mobile not in recorded_mobile and recorded_mobile not in input_mobile:
        return f"Identity Check Failed: The mobile number provided does not match the record for Order '{order_id}'. Please verify your phone number."

    items_summary = ", ".join([f"{item['title']} (x{item['qty']})" for item in order.get("items", [])])
    shipping_status = order.get("shipping_status", "Processing")
    tracking_num = order.get("tracking_number", "Pending") or "Pending"
    carrier = order.get("carrier", "BookVerse Express")
    
    return (
        f"✅ **Order Found:** {order['order_id']}\n"
        f"• Customer: {order['customer_name']}\n"
        f"• Payment Status: {order['payment_status']}\n"
        f"• 🚚 **Shipping Status:** {shipping_status} ({carrier} | Tracking: `{tracking_num}`)\n"
        f"• Shipping Address: {order['address']}\n"
        f"• Items: {items_summary}\n"
        f"• Total Paid: ₹{order['total_inr']:.2f} (${order['total_usd']:.2f} USD)\n"
        f"• Order Date: {order['created_at']}"
    )

@tool
def search_catalog(query: str) -> str:
    """
    Searches the BookVerse book catalog by title, author, language, or genre.

    Args:
        query: Search term for title, author, language, or genre.
    """
    if not query or not query.strip():
        return "Please enter a title, author, or genre to search the catalog."

    q_clean = query.strip()
    results = filter_books(search_query=q_clean)

    if not results:
        all_books = load_catalog()
        results = [b for b in all_books if q_clean.lower() in b.get("language", "").lower()]

    if not results:
        all_books = load_catalog()
        results = [b for b in all_books if q_clean.lower() in b.get("genre", "").lower()]

    if not results:
        return f"No books found matching '{query}'. Try searching for languages like Spanish, Japanese, Hindi, French, or genres like Mystery, Sci-Fi, Poetry."

    formatted = []
    for b in results[:5]:
        formatted.append(f"• **{b['title']}** by {b['author']} ({b['language']} | {b['genre']}) — ₹{b['price_inr']} / ${b['price_usd']:.2f} [Stock: {b['stock_qty']}]")

    return f"📚 **Matching Books for '{query}':**\n" + "\n".join(formatted)

@tool
def answer_faq(topic: str) -> str:
    """
    Answers store FAQs regarding shipping policy, returns policy, payment methods, or currency support.

    Args:
        topic: FAQ topic ('shipping', 'returns', 'payments', or 'currency').
    """
    topic_clean = topic.lower().strip()
    if "ship" in topic_clean or "deliver" in topic_clean:
        return FAQ_STORE["shipping"]
    elif "return" in topic_clean or "refund" in topic_clean:
        return FAQ_STORE["returns"]
    elif "pay" in topic_clean or "card" in topic_clean or "upi" in topic_clean or "razorpay" in topic_clean:
        return FAQ_STORE["payments"]
    elif "curr" in topic_clean or "inr" in topic_clean or "usd" in topic_clean or "dollar" in topic_clean:
        return FAQ_STORE["currency"]
    else:
        return (
            "BookVerse FAQ Topics:\n"
            "1. Shipping & International Delivery 🚚\n"
            "2. 30-Day Returns & Refunds 📦\n"
            "3. Accepted Payment Methods & Razorpay 💳\n"
            "4. Dual Currency (INR/USD) 💱"
        )

@tool
def escalate_to_human(summary: str) -> str:
    """
    Escalates complex, custom, or unresolved customer queries to human support representatives.

    Args:
        summary: Short summary of the customer's request or issue requiring escalation.
    """
    ticket_id = f"TICK-{int(datetime.now().timestamp())}"
    log_msg = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Ticket {ticket_id}: {summary}\n"

    try:
        with open("escalations.log", "a", encoding="utf-8") as f:
            f.write(log_msg)
    except Exception:
        pass

    return f"👨‍💼 **Escalated to Human Support:** Your issue has been logged under Ticket **#{ticket_id}**. A BookVerse human representative will review your request: '{summary}'."

TOOLS = [lookup_order, search_catalog, answer_faq, escalate_to_human]

# Build OpenAI-compatible tool schema list for the Groq API
def _build_tool_schemas() -> List[Dict[str, Any]]:
    from langchain_core.utils.function_calling import convert_to_openai_tool
    return [convert_to_openai_tool(t) for t in TOOLS]

TOOLS_MAP = {t.name: t for t in TOOLS}
TOOL_SCHEMAS = _build_tool_schemas()

# -----------------------------------------------------------------------------
# AGENTIC LOOP (Direct Groq Client — bypasses LangChain serialization bug)
# -----------------------------------------------------------------------------

def _get_groq_client():
    """Returns a configured Groq client if API key is available, else None."""
    load_dotenv()
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key or api_key == "your_groq_api_key_here":
        return None
    try:
        import groq
        return groq.Groq(api_key=api_key)
    except ImportError:
        logging.error("groq package not installed. Run: pip install groq")
        return None


def _run_agent_loop(client, messages: List[Dict], max_iterations: int = 6) -> str:
    """
    Lightweight agentic loop using raw Groq API:
      1. Call model with tools
      2. If tool_calls returned, invoke each tool and append results
      3. Repeat until no tool_calls or max_iterations reached
    """
    for iteration in range(max_iterations):
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=messages,
            tools=TOOL_SCHEMAS,
            temperature=0.3,
            timeout=20,
        )
        msg = response.choices[0].message

        # No tool calls — final answer
        if not msg.tool_calls:
            return msg.content or "I'm sorry, I couldn't generate a response. Please try again."

        # Append the assistant message with tool calls
        messages.append({
            "role": "assistant",
            "content": msg.content or "",
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {"name": tc.function.name, "arguments": tc.function.arguments}
                }
                for tc in msg.tool_calls
            ]
        })

        # Execute each tool call and append results
        for tc in msg.tool_calls:
            tool_name = tc.function.name
            try:
                tool_args = json.loads(tc.function.arguments)
            except json.JSONDecodeError:
                tool_args = {}

            tool_fn = TOOLS_MAP.get(tool_name)
            if tool_fn:
                try:
                    result = tool_fn.invoke(tool_args)
                except Exception as e:
                    result = f"Tool '{tool_name}' error: {e}"
            else:
                result = f"Tool '{tool_name}' not found."

            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "name": tool_name,
                "content": str(result)
            })

    return "I've completed my analysis. Is there anything else I can help you with?"


def respond_to_query_graph(user_message: str, history: Optional[List[Dict[str, str]]] = None) -> str:
    """
    Main entry point for processing customer queries via GroqCloud agent loop,
    with automatic fallback if GROQ_API_KEY is not set or network fails.
    """
    if not user_message or not user_message.strip():
        return "Hello! I am your BookVerse Support Assistant 📚. How can I help you with orders, catalog, shipping, or returns today?"

    client = _get_groq_client()

    if client is None:
        logging.warning("GROQ_API_KEY not configured in .env. Running in local fallback mode.")
        return _fallback_response(user_message)

    try:
        # Build message list with system prompt + history + current user message
        messages: List[Dict] = [{"role": "system", "content": SYSTEM_PROMPT}]

        if history:
            for msg in history:
                role = msg.get("role", "")
                content = msg.get("content", "")
                if role in ("user", "assistant") and content:
                    messages.append({"role": role, "content": content})

        messages.append({"role": "user", "content": user_message})

        return _run_agent_loop(client, messages)

    except Exception as e:
        logging.error(f"GroqCloud agent error: {e}")
        return f"⚠️ Chat Support Error: {e}\n\nOffline answer:\n" + _fallback_response(user_message)


def _fallback_response(user_message: str) -> str:
    """Offline rule-based fallback when GROQ_API_KEY is missing or unreachable."""
    query = user_message.lower().strip()

    if "order" in query or "status" in query or "bv-ord" in query:
        import re
        match = re.search(r'bv-ord-[\w\-]+', query, re.IGNORECASE)
        if match:
            order_id = match.group(0).upper()
            return lookup_order.invoke({"order_id": order_id, "mobile": ""})
        return "To lookup an order, please provide your Order ID (e.g. BV-ORD-XXXX) and mobile number."
    elif "ship" in query or "deliver" in query:
        return answer_faq.invoke({"topic": "shipping"})
    elif "return" in query or "refund" in query:
        return answer_faq.invoke({"topic": "returns"})
    elif "pay" in query or "razorpay" in query or "card" in query:
        return answer_faq.invoke({"topic": "payments"})
    elif "currency" in query or "inr" in query or "usd" in query:
        return answer_faq.invoke({"topic": "currency"})
    elif "book" in query or "author" in query or "search" in query:
        return search_catalog.invoke({"query": user_message})
    else:
        return (
            "ℹ️ *Note: GROQ_API_KEY is not configured. Running in offline fallback mode.*\n\n"
            "I can assist you with:\n"
            "• **Order Tracking** (e.g. 'Status of order BV-ORD-XXXX')\n"
            "• **Book Catalog Search** (e.g. 'Search Spanish books' or 'Books by Tagore')\n"
            "• **Store Policies** (Shipping, Returns, Payments, Currencies)\n"
            "• **Human Escalation** (e.g. 'Escalate my issue')"
        )
