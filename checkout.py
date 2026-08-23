"""
===============================================================================
BOOKVERSE CHECKOUT MODULE (Form Validation & Invoice Template Engine)
===============================================================================
This module encapsulates customer checkout field validation (Name, Shipping Address,
Phone format), live order review HTML rendering, and formal post-payment invoice
rendering.
===============================================================================
"""

import re
import html
from cart import calculate_cart_totals
from catalog import format_price

def validate_checkout_fields(name: str, address: str, mobile: str) -> tuple[bool, str]:
    """
    Validates customer checkout form fields before payment processing.
    
    Args:
        name (str): Customer's full name (min 2 characters).
        address (str): Complete shipping destination (min 8 characters).
        mobile (str): Mobile contact phone number (10 to 15 digits).
        
    Returns:
        tuple[bool, str]: (is_valid: bool, error_or_success_message: str).
    """
    if not name or not name.strip():
        return False, "❌ Please enter your full name."
    
    if len(name.strip()) < 2:
        return False, "❌ Full name must be at least 2 characters long."
        
    if not address or not address.strip():
        return False, "❌ Please enter your complete shipping address."
        
    if len(address.strip()) < 8:
        return False, "❌ Shipping address must be detailed (street, city, zip code)."

    if not mobile or not mobile.strip():
        return False, "❌ Please enter your mobile contact number."

    # Validate mobile phone number (10 to 15 digits, optional leading +)
    clean_mobile = re.sub(r'[\s\-\(\)]', '', mobile.strip())
    mobile_pattern = r'^\+?[0-9]{10,15}$'
    
    if not re.match(mobile_pattern, clean_mobile):
        return False, "❌ Invalid mobile number format. Please enter a 10-15 digit phone number (e.g., 9876543210 or +1234567890)."

    return True, "Form fields are valid."

def render_checkout_summary_html(cart: list, name: str, address: str, mobile: str, currency: str = "BOTH") -> str:
    """
    Renders a modern SaaS preview of the checkout order before submitting payment.
    
    Args:
        cart (list): Active cart items list.
        name (str): Customer's full name.
        address (str): Shipping address.
        mobile (str): Contact phone number.
        currency (str, optional): Currency display mode. Defaults to 'BOTH'.
        
    Returns:
        str: Rendered HTML checkout review card.
    """
    if not cart:
        return """
        <div class="bv-alert-box bv-alert-warning" style="background: #fffbeb; border: 1px solid #fde68a; border-radius: 8px; padding: 14px; color: #92400e;">
            <strong>⚠️ Cart is empty</strong>
            <p style="margin-top: 4px; font-size: 0.85rem;">Please add titles from the catalog before proceeding with checkout.</p>
        </div>
        """

    totals = calculate_cart_totals(cart)
    
    items_list = ""
    for item in cart:
        item_total_inr = item["price_inr"] * item["qty"]
        item_total_usd = item["price_usd"] * item["qty"]
        item_price_str = format_price(item_total_inr, item_total_usd, currency)
        items_list += f"""
        <div class="bv-summary-item-card" style="display: flex; justify-content: space-between; align-items: center; padding: 8px 0; border-bottom: 1px solid #f1f5f9;">
            <div>
                <span style="font-size: 0.88rem; font-weight: 600; color: #0f172a; display: block;">{html.escape(item['title'])}</span>
                <span style="font-size: 0.76rem; color: #64748b;">Qty: {item['qty']} • {item['language']}</span>
            </div>
            <span style="font-weight: 600; font-size: 0.88rem; color: #0f172a;">{item_price_str}</span>
        </div>
        """

    total_price_str = format_price(totals["total_inr"], totals["total_usd"], currency)

    html_out = f"""
    <div class="bv-card bv-checkout-summary-card" style="background: var(--bv-surface); border: 1px solid var(--bv-border); border-radius: var(--bv-radius-lg); padding: 18px; box-shadow: var(--bv-shadow-xs);">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; border-bottom: 1px solid var(--bv-border); padding-bottom: 8px;">
            <h4 style="font-size: 0.95rem; font-weight: 700; color: var(--bv-text-primary); margin: 0;">Order Review</h4>
            <span class="bv-badge bv-badge-neutral">{totals['item_count']} items</span>
        </div>
        
        <div style="margin-bottom: 14px; font-size: 0.84rem; background: #f8fafc; padding: 10px; border-radius: 6px; border: 1px solid #e2e8f0;">
            <div style="margin-bottom: 4px;"><strong style="color: #64748b;">Recipient:</strong> {html.escape(name or 'Not specified yet')}</div>
            <div style="margin-bottom: 4px;"><strong style="color: #64748b;">Phone:</strong> {html.escape(mobile or 'Not specified yet')}</div>
            <div><strong style="color: #64748b;">Address:</strong> {html.escape(address or 'Not specified yet')}</div>
        </div>
        
        <div style="max-height: 180px; overflow-y: auto; margin-bottom: 14px;">
            {items_list}
        </div>
        
        <div style="border-top: 1px solid var(--bv-border); padding-top: 10px; display: flex; justify-content: space-between; align-items: flex-end;">
            <div>
                <div style="font-size: 0.78rem; font-weight: 700; text-transform: uppercase; color: #64748b;">Grand Total</div>
                <div style="font-size: 0.72rem; color: #94a3b8;">Includes GST & Delivery</div>
            </div>
            <div style="font-size: 1.2rem; font-weight: 800; color: var(--bv-primary);">{total_price_str}</div>
        </div>
    </div>
    """
    return html_out

def render_order_confirmation_html(order_result: dict, currency: str = "BOTH") -> str:
    """
    Renders an enterprise SaaS itemized invoice card after payment execution.
    
    Args:
        order_result (dict): Payment execution result dictionary containing status and order record.
        currency (str, optional): Currency display mode. Defaults to 'BOTH'.
        
    Returns:
        str: Rendered HTML receipt and itemized breakdown card.
    """
    if not order_result or not order_result.get("success"):
        msg = order_result.get("message", "Payment processing failed.") if order_result else "No active order found."
        return f"""
        <div class="bv-status-card bv-status-error-card" style="background: #fef2f2; border: 1px solid #fecaca; border-radius: var(--bv-radius-lg); padding: 24px; text-align: center;">
            <div style="font-size: 2.2rem; margin-bottom: 8px;">✕</div>
            <h3 style="font-size: 1.15rem; font-weight: 800; color: #991b1b; margin-bottom: 4px;">Payment Transaction Declined</h3>
            <p style="font-size: 0.88rem; color: #b91c1c;">{html.escape(msg)}</p>
        </div>
        """

    order = order_result["order"]
    order_id = order["order_id"]
    customer_name = order["customer_name"]
    address = order["address"]
    mobile = order["mobile"]
    items = order["items"]
    total_inr = order["total_inr"]
    total_usd = order["total_usd"]
    created_at = order["created_at"]
    shipping_status = order.get("shipping_status", "Processing")
    tracking_num = order.get("tracking_number", "BV-TRK-PENDING")
    carrier = order.get("carrier", "BookVerse Express")
    txn_id = order_result.get("transaction_id", "TXN-MOCK-OK")
    grand_total_str = format_price(total_inr, total_usd, currency)

    item_rows = ""
    for item in items:
        unit_str = format_price(item["price_inr"], item["price_usd"], currency)
        line_total = format_price(item["price_inr"] * item["qty"], item["price_usd"] * item["qty"], currency)
        item_rows += f"""
        <tr class="bv-table-row">
            <td style="padding: 10px 14px;">
                <strong>{html.escape(item['title'])}</strong>
                <span style="font-size: 0.78rem; color: #64748b; margin-left: 6px;">({item['language']})</span>
            </td>
            <td style="padding: 10px 14px;"><span class="bv-badge bv-badge-neutral">{item['qty']}</span></td>
            <td style="padding: 10px 14px;">{unit_str}</td>
            <td style="padding: 10px 14px;"><strong style="color: var(--bv-primary);">{line_total}</strong></td>
        </tr>
        """

    return f"""
    <div class="bv-invoice-container" style="background: var(--bv-surface); border: 1px solid var(--bv-border); border-radius: var(--bv-radius-lg); padding: 24px; box-shadow: var(--bv-shadow-sm);">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; border-bottom: 1px solid var(--bv-border); padding-bottom: 16px; margin-bottom: 18px;">
            <div>
                <span class="bv-badge bv-badge-success" style="margin-bottom: 6px;">✓ Payment Verified & Settled</span>
                <h2 style="font-size: 1.4rem; font-weight: 800; color: #0f172a; margin: 4px 0 2px 0;">Order Confirmed</h2>
                <p style="font-size: 0.85rem; color: #64748b; margin: 0;">Thank you for your purchase with BookVerse Global Literature.</p>
            </div>
            <div style="text-align: right;">
                <div style="font-size: 0.75rem; color: #64748b; text-transform: uppercase; font-weight: 600;">Order Identifier</div>
                <div style="font-size: 1.2rem; font-weight: 800; color: var(--bv-primary);">{order_id}</div>
                <div style="font-size: 0.78rem; color: #94a3b8; margin-top: 2px;">Ref: <code>{txn_id}</code> • {created_at}</div>
            </div>
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 18px;">
            <div style="background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 14px;">
                <span style="font-size: 0.76rem; font-weight: 700; text-transform: uppercase; color: #64748b; display: block; margin-bottom: 6px;">Shipping & Consignee</span>
                <p style="font-size: 0.92rem; font-weight: 600; margin: 0 0 2px 0;">{html.escape(customer_name)}</p>
                <p style="font-size: 0.84rem; color: #475569; margin: 0 0 2px 0;">{html.escape(address)}</p>
                <p style="font-size: 0.84rem; color: #475569; margin: 0;">📞 {html.escape(mobile)}</p>
            </div>
            <div style="background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 14px;">
                <span style="font-size: 0.76rem; font-weight: 700; text-transform: uppercase; color: #64748b; display: block; margin-bottom: 6px;">Dispatch & Tracking</span>
                <p style="font-size: 0.88rem; margin: 0 0 2px 0;">Status: <span class="bv-badge bv-badge-info">{shipping_status}</span></p>
                <p style="font-size: 0.84rem; color: #475569; margin: 0 0 2px 0;">Carrier: <strong>{html.escape(carrier)}</strong></p>
                <p style="font-size: 0.84rem; color: #475569; margin: 0;">Tracking: <code>{html.escape(tracking_num)}</code></p>
            </div>
        </div>

        <div class="bv-table-card" style="margin-bottom: 16px;">
            <div class="bv-table-header-bar">
                <span class="bv-table-heading">Itemized Invoice Breakdown</span>
                <span class="bv-badge bv-badge-info">{len(items)} Unique Items</span>
            </div>
            <div class="bv-table-responsive">
                <table class="bv-saas-table">
                    <thead>
                        <tr>
                            <th>Book Title & Edition</th>
                            <th>Quantity</th>
                            <th>Unit Rate</th>
                            <th>Net Total</th>
                        </tr>
                    </thead>
                    <tbody>
                        {item_rows}
                    </tbody>
                </table>
            </div>
        </div>

        <div style="display: flex; justify-content: space-between; align-items: center; border-top: 1px solid var(--bv-border); padding-top: 12px;">
            <div style="font-size: 0.82rem; color: #64748b;">🔒 Persisted to SQLite database ledger (<code>orders.db</code>).</div>
            <div style="font-size: 1.25rem; font-weight: 800; color: var(--bv-primary);">Total Paid: {grand_total_str}</div>
        </div>
    </div>
    """
