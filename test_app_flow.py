import os
import sys
import json
from database import (
    init_db,
    create_user,
    authenticate_user,
    get_user,
    list_users,
    save_order,
    get_order,
    list_orders,
    update_order_shipping
)
from catalog import load_catalog, filter_books, get_book_by_id
from cart import init_cart, add_to_cart, calculate_cart_totals
from checkout import validate_checkout_fields
from payment import process_payment
from chatbot import respond_to_query_graph
from orders_view import render_orders_shipping_table_html, get_order_ids_list

# Force utf-8 encoding for stdout on Windows
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def run_tests():
    print("--- 1. Testing Database Initialization & Seeding ---")
    init_db()
    assert os.path.exists("orders.db"), "Database file orders.db was not created!"
    
    users = list_users()
    usernames = [u["username"] for u in users]
    assert "admin" in usernames, "Admin user not seeded!"
    assert "alice" in usernames, "Sample user alice not seeded!"
    assert "bob" in usernames, "Sample user bob not seeded!"
    print(f"[OK] SQLite Database initialized with seeded users: {usernames}")

    print("\n--- 2. Testing User Authentication (Admin & Sample Users) ---")
    # Test Admin login
    ok, msg, admin_user = authenticate_user("admin", "admin123")
    assert ok is True and admin_user["role"] == "admin", "Admin authentication failed!"
    print(f"[OK] Admin logged in: {admin_user['full_name']} (Role: {admin_user['role']})")

    # Test Sample User login (Alice)
    ok, msg, alice_user = authenticate_user("alice", "password123")
    assert ok is True and alice_user["role"] == "user", "Alice authentication failed!"
    print(f"[OK] Sample user logged in: {alice_user['full_name']} (Role: {alice_user['role']})")

    # Test invalid password
    ok, msg, _ = authenticate_user("admin", "wrongpassword")
    assert ok is False, "Failed to reject invalid password!"
    print("[OK] Correctly rejected invalid password.")

    print("\n--- 3. Testing New User Registration Flow ---")
    # Test duplicate user rejection
    ok, msg, _ = create_user("alice", "pass12345", "Alice Duplicate", "alice2@example.com")
    assert ok is False, "Failed to reject duplicate username!"
    print("[OK] Duplicate username check passed.")

    # Test short password rejection
    ok, msg, _ = create_user("charlie_test", "123", "Charlie", "charlie@example.com")
    assert ok is False, "Failed to reject short password!"
    print("[OK] Short password validation passed.")

    # Register a new user
    import time
    new_uname = f"test_user_{int(time.time())}"
    ok, msg, new_user = create_user(new_uname, "securepass123", "Charlie Test", f"{new_uname}@example.com", role="user")
    assert ok is True and new_user is not None, f"User registration failed: {msg}"
    assert new_user["role"] == "user", "New registered user role should default to 'user'"
    print(f"[OK] Successfully registered new customer: {new_user['username']} (Role: {new_user['role']})")

    # Authenticate newly registered user
    ok, msg, logged_new = authenticate_user(new_uname, "securepass123")
    assert ok is True, "Failed to authenticate newly registered user!"
    print("[OK] Successfully authenticated newly registered user.")

    print("\n--- 4. Testing Catalog Loading & Filtering ---")
    books = load_catalog()
    assert len(books) == 15, f"Expected 15 books in catalog, got {len(books)}"
    print(f"[OK] Loaded {len(books)} seed books.")

    filtered_spanish = filter_books(selected_language="Spanish")
    assert len(filtered_spanish) >= 2, "Expected Spanish books in catalog"
    print(f"[OK] Filtered Spanish books: {[b['title'] for b in filtered_spanish]}")

    print("\n--- 5. Testing Cart State Operations & Currency Math ---")
    cart = init_cart()
    cart, msg1 = add_to_cart(cart, "bk_001", books, qty=2)
    cart, msg2 = add_to_cart(cart, "bk_003", books, qty=1)
    
    totals = calculate_cart_totals(cart)
    assert totals["item_count"] == 3, f"Expected 3 items in cart, got {totals['item_count']}"
    assert totals["total_inr"] > 0 and totals["total_usd"] > 0, "Cart total math failed!"
    print(f"[OK] Cart Totals: INR {totals['total_inr']:.2f} / USD {totals['total_usd']:.2f}")

    print("\n--- 6. Testing Checkout Validation ---")
    # Test invalid mobile
    is_valid, err = validate_checkout_fields("Alice Johnson", "123 Main St, New York, NY 10001", "invalid_phone")
    assert not is_valid, "Failed to catch invalid mobile number!"
    print("[OK] Caught invalid mobile format correctly.")

    # Test valid fields
    is_valid, err = validate_checkout_fields("Alice Johnson", "123 Main St, New York, NY 10001", "+19876543210")
    assert is_valid, f"Validation failed for valid input: {err}"
    print("[OK] Validated checkout form successfully.")

    print("\n--- 7. Testing Payment, User Order Linking & Shipping Telemetry ---")
    payment_res = process_payment(
        customer_name="Alice Johnson",
        address="123 Main St, New York, NY 10001",
        mobile="+19876543210",
        items=cart,
        total_inr=totals["total_inr"],
        total_usd=totals["total_usd"],
        simulate_success=True,
        username="alice"
    )

    assert payment_res["success"] is True, "Payment failed when simulate_success=True"
    order_id = payment_res["order_id"]
    print(f"[OK] Payment processed. Order ID: {order_id}")

    # Fetch order from SQLite
    saved_order = get_order(order_id)
    assert saved_order is not None, "Failed to retrieve order from SQLite database!"
    assert saved_order["customer_name"] == "Alice Johnson", "Customer name mismatch in DB"
    assert saved_order["username"] == "alice", "Username linking mismatch in DB"
    assert saved_order["shipping_status"] == "Processing", "Default shipping status mismatch"
    assert len(saved_order["items"]) == 2, "Items list count mismatch in DB"
    print(f"[OK] Order verified in SQLite: User='{saved_order['username']}', Status='{saved_order['shipping_status']}', Tracking='{saved_order['tracking_number']}'")

    print("\n--- 8. Testing Admin Shipping Status Update Console ---")
    # Update shipping status to 'In Transit'
    update_ok = update_order_shipping(order_id, "In Transit", tracking_number="BV-TRK-EXP-999", carrier="FedEx Global")
    assert update_ok is True, "Failed to update shipping status!"
    
    updated_order = get_order(order_id)
    assert updated_order["shipping_status"] == "In Transit", "Shipping status did not update to 'In Transit'!"
    assert updated_order["carrier"] == "FedEx Global", "Carrier did not update!"
    print(f"[OK] Admin updated order status: Status='{updated_order['shipping_status']}', Carrier='{updated_order['carrier']}'")

    # Render shipping table HTML
    table_html = render_orders_shipping_table_html()
    assert order_id in table_html, "Order ID not rendered in shipping table HTML!"
    print("[OK] Orders & Shipping HTML table generated successfully.")

    print("\n--- 9. Testing Chatbot Support (LangChain FAQ) ---")
    reply1 = respond_to_query_graph("What is your shipping policy?")
    assert "ship" in reply1.lower() or "delivery" in reply1.lower(), "Chatbot failed shipping query"
    print(f"[OK] Chatbot Response: {reply1[:80]}...")

    print("\n--- 10. Testing App UI Initialization (Gradio Blocks Graph) ---")
    from app import demo
    assert demo is not None, "Failed to instantiate Gradio demo!"
    print(f"[OK] Gradio App UI initialized successfully with {len(demo.blocks)} Blocks elements.")

    print("\n========================================================")
    print("ALL 10 UNIT & INTEGRATION TESTS PASSED SUCCESSFULLY!")
    print("========================================================")

if __name__ == "__main__":
    run_tests()
