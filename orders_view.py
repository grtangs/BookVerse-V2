"""
===============================================================================
BOOKVERSE ORDERS & USER DIRECTORY VIEW MODULE (Admin SaaS Visualizer)
===============================================================================
This module provides HTML table renderers for administrator dashboards,
including live global orders, shipping telemetry status badges, tracking codes,
and user account directories.
===============================================================================
"""

import html
from database import list_orders, update_order_shipping
from catalog import format_price

def render_orders_shipping_table_html(currency: str = "BOTH") -> str:
    """
    Renders an enterprise SaaS table displaying all orders with their 
    shipping statuses, tracking IDs, carriers, and payment status (Admin Only).
    
    Args:
        currency (str, optional): Currency display mode ('BOTH', 'INR', 'USD'). Defaults to 'BOTH'.
        
    Returns:
        str: Formatted HTML table card.
    """
    orders = list_orders()
    if not orders:
        return """
        <div class="bv-empty-state" style="padding: 40px; text-align: center;">
            <div class="bv-empty-icon" style="font-size: 2.5rem; margin-bottom: 12px;">📦</div>
            <h3 class="bv-empty-title" style="font-size: 1.1rem; font-weight: 700; color: var(--bv-text-primary);">No Orders Recorded Yet</h3>
            <p class="bv-empty-desc" style="color: var(--bv-text-muted);">When customers place orders via checkout, they will appear here in real-time with shipping telemetry.</p>
        </div>
        """

    rows_html = ""
    for o in orders:
        order_id = o.get("order_id", "N/A")
        customer_name = o.get("customer_name", "Anonymous")
        username = o.get("username", "guest")
        created_at = o.get("created_at", "N/A")
        total_inr = o.get("total_inr", 0)
        total_usd = o.get("total_usd", 0)
        shipping_status = o.get("shipping_status", "Processing")
        tracking_num = o.get("tracking_number", "N/A") or "Pending"
        carrier = o.get("carrier", "BookVerse Express")
        items = o.get("items", [])
        items_count = sum(item.get("qty", 1) for item in items) if isinstance(items, list) else 1

        price_str = format_price(total_inr, total_usd, currency)

        # Badge styling based on shipping status
        if shipping_status == "Delivered":
            status_badge = '<span class="bv-badge bv-badge-success">✓ Delivered</span>'
        elif shipping_status == "In Transit":
            status_badge = '<span class="bv-badge bv-badge-info">🚚 In Transit</span>'
        elif shipping_status == "Shipped":
            status_badge = '<span class="bv-badge bv-badge-info">✈️ Shipped</span>'
        else: # Processing / Pending
            status_badge = '<span class="bv-badge bv-badge-warning">⏳ Processing</span>'

        rows_html += f"""
        <tr class="bv-table-row">
            <td>
                <strong style="color: var(--bv-primary); font-size: 0.88rem;">{html.escape(order_id)}</strong>
                <div style="font-size: 0.76rem; color: var(--bv-text-muted);">{html.escape(created_at)}</div>
            </td>
            <td>
                <strong>{html.escape(customer_name)}</strong>
                <div style="font-size: 0.76rem; color: var(--bv-text-muted);">@{html.escape(username)}</div>
            </td>
            <td>
                <span class="bv-badge bv-badge-neutral">{items_count} item(s)</span>
            </td>
            <td>
                <strong style="color: var(--bv-text-primary);">{price_str}</strong>
            </td>
            <td>
                {status_badge}
            </td>
            <td>
                <div style="font-weight: 600; font-size: 0.84rem;">{html.escape(carrier)}</div>
                <div style="font-size: 0.76rem; font-family: monospace; color: var(--bv-text-muted);">{html.escape(tracking_num)}</div>
            </td>
            <td>
                <span class="bv-badge bv-badge-success">PAID</span>
            </td>
        </tr>
        """

    return f"""
    <div class="bv-table-card">
        <div class="bv-table-header-bar">
            <div>
                <span class="bv-table-heading">Global Orders & Shipping Management</span>
                <span style="font-size: 0.8rem; color: var(--bv-text-muted); margin-left: 8px;">({len(orders)} Total Orders)</span>
            </div>
            <span class="bv-badge bv-badge-live" style="background: #ecfdf5; color: #065f46; border: 1px solid #a7f3d0; font-weight: 600;">● Live Ledger Sync</span>
        </div>
        <div class="bv-table-responsive">
            <table class="bv-saas-table">
                <thead>
                    <tr>
                        <th>Order ID & Date</th>
                        <th>Customer / User</th>
                        <th>Items</th>
                        <th>Amount Settled</th>
                        <th>Shipping Status</th>
                        <th>Carrier & Tracking</th>
                        <th>Payment</th>
                    </tr>
                </thead>
                <tbody>
                    {rows_html}
                </tbody>
            </table>
        </div>
    </div>
    """

def get_order_ids_list() -> list[str]:
    """
    Returns a list of all order IDs for dropdown selectors in the admin console.
    
    Returns:
        list[str]: List of order ID strings.
    """
    orders = list_orders()
    return [o["order_id"] for o in orders]

def render_users_table_html() -> str:
    """
    Renders an enterprise SaaS table displaying all registered users,
    account counts, and active roles (Admin Only).
    
    Returns:
        str: Formatted HTML table card with KPI metrics.
    """
    from database import list_users
    users = list_users()
    if not users:
        return "<p>No users found in database.</p>"

    admin_count = sum(1 for u in users if u.get("role") == "admin")
    customer_count = sum(1 for u in users if u.get("role") != "admin")

    rows_html = ""
    for u in users:
        uname = u.get("username", "")
        fname = u.get("full_name", "")
        email = u.get("email", "")
        role = u.get("role", "user")
        created_at = u.get("created_at", "N/A")

        if role == "admin":
            role_badge = '<span class="bv-badge bv-badge-warning" style="background: #fdf4ff; color: #86198f; border: 1px solid #f0abfc; font-weight: 700;">👑 Admin</span>'
        else:
            role_badge = '<span class="bv-badge bv-badge-info" style="background: #eff6ff; color: #1e40af; border: 1px solid #bfdbfe; font-weight: 700;">👤 Customer</span>'

        rows_html += f"""
        <tr class="bv-table-row">
            <td>
                <strong>{html.escape(fname)}</strong>
            </td>
            <td>
                <code style="font-size: 0.85rem; color: var(--bv-primary);">@{html.escape(uname)}</code>
            </td>
            <td>
                <span style="font-size: 0.86rem; color: var(--bv-text-secondary);">{html.escape(email)}</span>
            </td>
            <td>
                {role_badge}
            </td>
            <td>
                <span style="font-size: 0.82rem; color: var(--bv-text-muted);">{html.escape(created_at)}</span>
            </td>
            <td>
                <span class="bv-badge bv-badge-success">● Registered</span>
            </td>
        </tr>
        """

    return f"""
    <div class="bv-kpi-grid" style="margin-bottom: 16px;">
        <div class="bv-kpi-card" style="padding: 14px 18px;">
            <div class="bv-kpi-header">
                <span class="bv-kpi-label">Total Registered Accounts</span>
                <span class="bv-kpi-icon">👥</span>
            </div>
            <div class="bv-kpi-val" style="font-size: 1.5rem;">{len(users)} Accounts</div>
            <div class="bv-kpi-footer">
                <span class="bv-kpi-trend">{admin_count} Admin</span>
                <span class="bv-kpi-sub">• {customer_count} Customers</span>
            </div>
        </div>
        <div class="bv-kpi-card" style="padding: 14px 18px;">
            <div class="bv-kpi-header">
                <span class="bv-kpi-label">Authentication Engine</span>
                <span class="bv-kpi-icon">🔒</span>
            </div>
            <div class="bv-kpi-val" style="font-size: 1.5rem;">SHA-256 + Salt</div>
            <div class="bv-kpi-footer">
                <span class="bv-kpi-trend">RBAC Active</span>
                <span class="bv-kpi-sub">SQLite orders.db</span>
            </div>
        </div>
    </div>

    <div class="bv-table-card">
        <div class="bv-table-header-bar">
            <div>
                <span class="bv-table-heading">User Directory & Active Accounts Ledger</span>
                <span style="font-size: 0.8rem; color: var(--bv-text-muted); margin-left: 8px;">({len(users)} Total Users)</span>
            </div>
            <span class="bv-badge bv-badge-live" style="background: #ecfdf5; color: #065f46; border: 1px solid #a7f3d0; font-weight: 600;">● Active Directory</span>
        </div>
        <div class="bv-table-responsive">
            <table class="bv-saas-table">
                <thead>
                    <tr>
                        <th>Full Name</th>
                        <th>Username</th>
                        <th>Email Address</th>
                        <th>System Role</th>
                        <th>Created Timestamp</th>
                        <th>Account Status</th>
                    </tr>
                </thead>
                <tbody>
                    {rows_html}
                </tbody>
            </table>
        </div>
    </div>
    """
