import os
import sys
from chatbot import (
    lookup_order,
    search_catalog,
    answer_faq,
    escalate_to_human,
    respond_to_query_graph,
)
from database import save_order

# Force utf-8 encoding for stdout on Windows
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def test_chatbot_tools_and_graph():
    print("--- 1. Testing Order Lookup Tool with Identity Check ---")
    # Save a test order
    import time
    test_id = f"BV-ORD-TEST-{int(time.time())}"
    test_order = save_order(
        order_id=test_id,
        customer_name="Test Customer",
        address="123 Test Street",
        mobile="+19876543210",
        items=[{"title": "The Shadow of the Wind", "qty": 1, "price_inr": 499, "price_usd": 6.99}],
        total_inr=499.0,
        total_usd=6.99,
        payment_status="PAID"
    )

    # Tool invocation 1: Missing mobile number
    res_no_mobile = lookup_order.invoke({"order_id": test_id, "mobile": ""})
    assert "Identity Check Required" in res_no_mobile or "mobile number" in res_no_mobile, "Identity check failed to trigger when mobile is missing!"
    print("[OK] Identity check triggered when mobile is missing.")

    # Tool invocation 2: Incorrect mobile number
    res_wrong_mobile = lookup_order.invoke({"order_id": test_id, "mobile": "1111111111"})
    assert "Identity Check Failed" in res_wrong_mobile or "does not match" in res_wrong_mobile, "Identity check failed to reject mismatched mobile!"
    print("[OK] Mismatched mobile number rejected correctly.")

    # Tool invocation 3: Valid matching mobile number
    res_valid = lookup_order.invoke({"order_id": test_id, "mobile": "+19876543210"})
    assert "Order Found" in res_valid and "Test Customer" in res_valid, "Order details failed to return on valid identity match!"
    print("[OK] Order details retrieved successfully upon mobile identity verification.")

    print("\n--- 2. Testing Catalog Search Tool ---")
    cat_res = search_catalog.invoke({"query": "Spanish"})
    assert "The Shadow of the Wind" in cat_res or "Solitude" in cat_res, "Catalog search tool failed!"
    print(f"[OK] Catalog Search Tool Output:\n{cat_res[:120]}...")

    print("\n--- 3. Testing FAQ Tool ---")
    faq_res = answer_faq.invoke({"topic": "shipping"})
    assert "Shipping Policy" in faq_res or "days" in faq_res, "FAQ tool failed for shipping topic!"
    print(f"[OK] FAQ Tool Output:\n{faq_res[:100]}...")

    print("\n--- 4. Testing Human Escalation Tool ---")
    esc_res = escalate_to_human.invoke({"summary": "Customer requested damaged book exchange."})
    assert "Escalated to Human Support" in esc_res and "TICK-" in esc_res, "Escalation tool failed!"
    assert os.path.exists("escalations.log"), "escalations.log was not created!"
    print(f"[OK] Escalation Tool Output: {esc_res}")

    print("\n--- 5. Testing Response Handler (Graph or Fallback) ---")
    response = respond_to_query_graph("What is your returns policy?")
    assert len(response) > 10, "Response handler returned empty string!"
    print(f"[OK] Chatbot Handler Response:\n{response[:100]}...")

    print("\n🎉 ALL LANGGRAPH CHATBOT TESTS PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    test_chatbot_tools_and_graph()
