"""
===============================================================================
BOOKVERSE SHOPPING CART MODULE (State Management & Dual Currency Financials)
===============================================================================
This module manages in-memory shopping cart operations, item additions, quantity
adjustments, stock limit enforcement, dual-currency subtotal/tax/shipping calculations,
and HTML table rendering.
===============================================================================
"""

import html
from catalog import format_price, get_image_base64

def init_cart() -> list:
    """
    Initializes an empty shopping cart structure.
    
    Returns:
        list: Empty cart items list.
    """
    return []

def add_to_cart(cart: list, book_id: str, catalog_books: list, qty: int = 1) -> tuple[list, str]:
    """
    Adds a book to the active cart or increments item quantity if already present,
    enforcing inventory stock limits.
    
    Args:
        cart (list): Active cart items list.
        book_id (str): Unique book identifier to add.
        catalog_books (list): Current catalog list to check price and stock limits.
        qty (int, optional): Quantity to add. Defaults to 1.
        
    Returns:
        tuple[list, str]: (Updated cart list, Status feedback message).
    """
    if cart is None:
        cart = []
    
    # Copy cart list
    updated_cart = [dict(item) for item in cart]
    
    # Find book in catalog
    target_book = None
    for b in catalog_books:
        if b["id"] == book_id:
            target_book = b
            break
            
    if not target_book:
        return updated_cart, "❌ Book not found in catalog."

    # Check if item exists in cart
    existing_item = None
    for item in updated_cart:
        if item["id"] == book_id:
            existing_item = item
            break
            
    if existing_item:
        new_qty = existing_item["qty"] + qty
        if new_qty > target_book["stock_qty"]:
            return updated_cart, f"⚠️ Cannot add more. Stock limit for '{target_book['title']}' is {target_book['stock_qty']}."
        existing_item["qty"] = new_qty
    else:
        if qty > target_book["stock_qty"]:
            return updated_cart, f"⚠️ Stock limit for '{target_book['title']}' is {target_book['stock_qty']}."
        updated_cart.append({
            "id": target_book["id"],
            "title": target_book["title"],
            "author": target_book["author"],
            "language": target_book["language"],
            "price_inr": target_book["price_inr"],
            "price_usd": target_book["price_usd"],
            "cover_image_url": target_book.get("cover_image_url", ""),
            "thumbnail_url": target_book.get("thumbnail_url", target_book.get("cover_image_url", "")),
            "qty": qty
        })
        
    return updated_cart, f"✅ Added '{target_book['title']}' to your cart!"

def update_cart_item_qty(cart: list, book_id: str, delta: int) -> list:
    """
    Increments or decrements the quantity of an item in the cart.
    
    Args:
        cart (list): Active cart items list.
        book_id (str): Unique book ID to update.
        delta (int): Quantity change amount (+1 or -1).
        
    Returns:
        list: Updated cart items list.
    """
    if not cart:
        return []
    
    updated_cart = []
    for item in cart:
        item_copy = dict(item)
        if item_copy["id"] == book_id:
            new_qty = item_copy["qty"] + delta
            if new_qty > 0:
                item_copy["qty"] = new_qty
                updated_cart.append(item_copy)
        else:
            updated_cart.append(item_copy)
            
    return updated_cart

def remove_from_cart(cart: list, book_id: str) -> list:
    """
    Removes a book item entirely from the shopping cart.
    
    Args:
        cart (list): Active cart items list.
        book_id (str): Unique book ID to remove.
        
    Returns:
        list: Updated cart items list.
    """
    if not cart:
        return []
    return [item for item in cart if item["id"] != book_id]

def clear_cart() -> list:
    """
    Clears all items from the shopping cart.
    
    Returns:
        list: Fresh empty list.
    """
    return []

def calculate_cart_totals(cart: list) -> dict:
    """
    Calculates subtotal, estimated taxes (5% GST), shipping fee (Free above ₹999 / $12.00),
    and grand total in both INR and USD.
    
    Args:
        cart (list): Active cart items list.
        
    Returns:
        dict: Financial totals breakdown dictionary.
    """
    if not cart:
        return {
            "subtotal_inr": 0.0, "subtotal_usd": 0.0,
            "tax_inr": 0.0, "tax_usd": 0.0,
            "shipping_inr": 0.0, "shipping_usd": 0.0,
            "total_inr": 0.0, "total_usd": 0.0,
            "item_count": 0
        }

    subtotal_inr = sum(item["price_inr"] * item["qty"] for item in cart)
    subtotal_usd = sum(item["price_usd"] * item["qty"] for item in cart)
    item_count = sum(item["qty"] for item in cart)

    # 5% GST / Sales Tax
    tax_inr = round(subtotal_inr * 0.05, 2)
    tax_usd = round(subtotal_usd * 0.05, 2)

    # Free shipping on orders over ₹999 / $12 USD, otherwise flat rate
    if subtotal_inr >= 999.0 or subtotal_usd >= 12.0:
        shipping_inr = 0.0
        shipping_usd = 0.0
    else:
        shipping_inr = 50.0
        shipping_usd = 0.99

    total_inr = round(subtotal_inr + tax_inr + shipping_inr, 2)
    total_usd = round(subtotal_usd + tax_usd + shipping_usd, 2)

    return {
        "subtotal_inr": subtotal_inr,
        "subtotal_usd": subtotal_usd,
        "tax_inr": tax_inr,
        "tax_usd": tax_usd,
        "shipping_inr": shipping_inr,
        "shipping_usd": shipping_usd,
        "total_inr": total_inr,
        "total_usd": total_usd,
        "item_count": item_count
    }

def render_cart_html(cart: list, currency: str = "BOTH") -> str:
    """
    Renders an enterprise SaaS responsive HTML data table and order review card
    for items in the active cart.
    
    Args:
        cart (list): Active cart items list.
        currency (str, optional): Currency display mode ('BOTH', 'INR', 'USD'). Defaults to 'BOTH'.
        
    Returns:
        str: Rendered HTML cart and totals breakdown card.
    """
    if not cart:
        return """
        <div class="bv-empty-state" style="padding: 40px; text-align: center;">
            <div class="bv-empty-icon" style="font-size: 2.5rem; margin-bottom: 12px;">🛒</div>
            <h3 class="bv-empty-title" style="font-size: 1.1rem; font-weight: 700; color: var(--bv-text-primary);">Your Cart is Empty</h3>
            <p class="bv-empty-desc" style="color: var(--bv-text-muted);">Explore our international catalog and add Nobel masterpieces to your library.</p>
        </div>
        """

    totals = calculate_cart_totals(cart)
    
    rows_html = ""
    for item in cart:
        unit_str = format_price(item["price_inr"], item["price_usd"], currency)
        line_inr = item["price_inr"] * item["qty"]
        line_usd = item["price_usd"] * item["qty"]
        line_str = format_price(line_inr, line_usd, currency)
        thumb_path = item.get("thumbnail_url", item.get("cover_image_url", ""))
        b64_src = get_image_base64(thumb_path)
        
        rows_html += f"""
        <tr class="bv-table-row">
            <td>
                <div class="bv-cart-item-flex">
                    <img src="{b64_src}" alt="{html.escape(item['title'])}" class="bv-table-thumb" style="width: 42px; height: 58px; object-fit: cover; border-radius: 4px;"/>
                    <div>
                        <span class="bv-table-item-title" style="font-weight: 600;">{html.escape(item['title'])}</span>
                        <span class="bv-table-item-meta" style="font-size: 0.78rem; color: #64748b;">{html.escape(item['author'])} • {item['language']}</span>
                    </div>
                </div>
            </td>
            <td>{unit_str}</td>
            <td>
                <span class="bv-badge bv-badge-neutral">{item['qty']}</span>
            </td>
            <td>
                <strong class="bv-price-highlight" style="color: var(--bv-primary);">{line_str}</strong>
            </td>
        </tr>
        """

    subtotal_str = format_price(totals["subtotal_inr"], totals["subtotal_usd"], currency)
    tax_str = format_price(totals["tax_inr"], totals["tax_usd"], currency)
    ship_str = "FREE" if totals["shipping_inr"] == 0 else format_price(totals["shipping_inr"], totals["shipping_usd"], currency)
    total_str = format_price(totals["total_inr"], totals["total_usd"], currency)

    html_out = f"""
    <div class="bv-cart-layout-grid">
        <div class="bv-table-card">
            <div class="bv-table-header-bar">
                <span class="bv-table-heading">Itemized Cart ({totals['item_count']} items)</span>
                <span class="bv-badge bv-badge-info">Active Selection</span>
            </div>
            <div class="bv-table-responsive">
                <table class="bv-saas-table">
                    <thead>
                        <tr>
                            <th>Book Title & Edition</th>
                            <th>Unit Rate</th>
                            <th>Qty</th>
                            <th>Line Total</th>
                        </tr>
                    </thead>
                    <tbody>
                        {rows_html}
                    </tbody>
                </table>
            </div>
        </div>
        
        <div class="bv-card bv-cart-summary-card" style="background: var(--bv-surface); border: 1px solid var(--bv-border); border-radius: var(--bv-radius-lg); padding: 18px; box-shadow: var(--bv-shadow-xs);">
            <h4 style="font-size: 0.95rem; font-weight: 700; margin-bottom: 14px; border-bottom: 1px solid var(--bv-border); padding-bottom: 8px;">Order Financial Summary</h4>
            <div style="display: flex; justify-content: space-between; margin-bottom: 8px; font-size: 0.88rem;">
                <span style="color: #64748b;">Subtotal</span>
                <span>{subtotal_str}</span>
            </div>
            <div style="display: flex; justify-content: space-between; margin-bottom: 8px; font-size: 0.88rem;">
                <span style="color: #64748b;">GST / Sales Tax (5%)</span>
                <span>{tax_str}</span>
            </div>
            <div style="display: flex; justify-content: space-between; margin-bottom: 12px; font-size: 0.88rem;">
                <span style="color: #64748b;">Global Shipping</span>
                <span style="font-weight: 600; color: #059669;">{ship_str}</span>
            </div>
            <div style="border-top: 1px solid var(--bv-border); padding-top: 12px; display: flex; justify-content: space-between; align-items: flex-end;">
                <div>
                    <div style="font-size: 0.78rem; font-weight: 700; text-transform: uppercase; color: #64748b;">Total Payable</div>
                    <div style="font-size: 0.72rem; color: #94a3b8;">All taxes & duty included</div>
                </div>
                <div style="font-size: 1.25rem; font-weight: 800; color: var(--bv-primary);">{total_str}</div>
            </div>
        </div>
    </div>
    """
    return html_out
