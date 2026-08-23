"""
===============================================================================
BOOKVERSE PAYMENT MODULE (Mock Payment Simulator & Razorpay Hook)
===============================================================================
This module encapsulates all payment transaction logic for the BookVerse
e-commerce platform. It generates unique order IDs, simulates transactions,
and persists orders to the database.

IMPORTANT INTEGRATION POINT FOR RAZORPAY:
To wire real payments via Razorpay later:
1. Install razorpay SDK: `pip install razorpay`
2. Set RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET environment variables.
3. Replace `process_payment()` implementation with Razorpay client creation:
   
   client = razorpay.Client(auth=(os.getenv("RAZORPAY_KEY_ID"), os.getenv("RAZORPAY_KEY_SECRET")))
   razorpay_order = client.order.create({
       "amount": int(amount_inr * 100), # Amount in paise
       "currency": "INR",
       "receipt": order_id,
       "payment_capture": 1
   })
===============================================================================
"""

import uuid
import time
from database import save_order

def process_payment(customer_name: str, address: str, mobile: str, items: list, 
                    total_inr: float, total_usd: float, simulate_success: bool = True, 
                    username: str = "guest") -> dict:
    """
    Processes checkout payment, generates order & transaction IDs, and persists the order.
    
    Args:
        customer_name (str): Customer's full name.
        address (str): Validated shipping address.
        mobile (str): Validated mobile contact number.
        items (list): Cart items list containing book dictionaries with qty.
        total_inr (float): Total amount payable in INR.
        total_usd (float): Total amount payable in USD.
        simulate_success (bool, optional): Whether to simulate a successful transaction (200 OK)
                                          or a bank decline (Failure). Defaults to True.
        username (str, optional): Logged-in username placing the order. Defaults to 'guest'.
        
    Returns:
        dict: Result dictionary containing:
              - 'success' (bool): Whether the transaction succeeded.
              - 'status' (str): 'SUCCESS' or 'FAILED'.
              - 'message' (str): Human-readable transaction message.
              - 'order_id' (str): Unique order identifier.
              - 'transaction_id' (str): Unique payment transaction reference.
              - 'order' (dict | None): Persisted database order record if successful.
    """
    # Generate unique order and transaction IDs
    timestamp_suffix = str(int(time.time()))[-4:]
    unique_hex = uuid.uuid4().hex[:6].upper()
    order_id = f"BV-ORD-{timestamp_suffix}-{unique_hex}"
    transaction_id = f"TXN-MOCK-{uuid.uuid4().hex[:10].upper()}"

    if not items:
        return {
            "success": False,
            "status": "FAILED",
            "message": "Cart is empty. Cannot process payment for empty order.",
            "order_id": None,
            "transaction_id": None,
            "order": None
        }

    # Simulate network delay for realistic user experience
    time.sleep(0.5)

    if simulate_success:
        # FUTURE RAZORPAY STEP:
        # Verify Razorpay signature here using client.utility.verify_payment_signature(...)
        
        # Save order to SQLite DB
        order_record = save_order(
            order_id=order_id,
            customer_name=customer_name,
            address=address,
            mobile=mobile,
            items=items,
            total_inr=total_inr,
            total_usd=total_usd,
            payment_status="PAID",
            username=username or "guest"
        )
        
        return {
            "success": True,
            "status": "SUCCESS",
            "message": f"Payment of ₹{total_inr:.2f} (${total_usd:.2f} USD) processed successfully!",
            "order_id": order_id,
            "transaction_id": transaction_id,
            "order": order_record
        }
    else:
        # Payment failure simulation
        return {
            "success": False,
            "status": "FAILED",
            "message": "Payment transaction failed or declined by issuing bank. Please try again.",
            "order_id": order_id,
            "transaction_id": transaction_id,
            "order": None
        }
