import gradio as gr
import json
import os
import re
import html
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from catalog import (
    HERO_TAGLINES,
    load_catalog,
    get_unique_languages,
    get_unique_genres,
    filter_books,
    get_book_by_id,
    format_price,
    get_image_base64,
    render_book_card_html
)
from cart import (
    init_cart,
    add_to_cart,
    update_cart_item_qty,
    remove_from_cart,
    clear_cart,
    calculate_cart_totals,
    render_cart_html
)
from checkout import (
    validate_checkout_fields,
    render_checkout_summary_html,
    render_order_confirmation_html
)
from payment import process_payment
from chatbot import respond_to_query_graph
from database import (
    init_db,
    create_user,
    authenticate_user,
    get_user,
    list_users,
    list_orders,
    update_order_shipping
)
from orders_view import (
    render_orders_shipping_table_html,
    render_users_table_html,
    get_order_ids_list
)

# =============================================================================
# ENTERPRISE SAAS DESIGN SYSTEM & CSS TOKENS
# Inspired by Linear, Stripe, Vercel, Ramp, and Notion
# =============================================================================
CUSTOM_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --bv-canvas-bg: #f8fafc;
    --bv-surface: #ffffff;
    --bv-surface-hover: #f1f5f9;
    --bv-surface-muted: #f8fafc;
    
    --bv-border: #e2e8f0;
    --bv-border-subtle: #f1f5f9;
    --bv-border-focus: #4f46e5;
    
    --bv-primary: #4f46e5;
    --bv-primary-hover: #4338ca;
    --bv-primary-light: #eef2ff;
    
    --bv-text-primary: #0f172a;
    --bv-text-secondary: #475569;
    --bv-text-muted: #94a3b8;
    
    --bv-success: #10b981;
    --bv-success-bg: #ecfdf5;
    --bv-success-border: #a7f3d0;
    
    --bv-warning: #f59e0b;
    --bv-warning-bg: #fffbeb;
    --bv-warning-border: #fde68a;
    
    --bv-danger: #ef4444;
    --bv-danger-bg: #fef2f2;
    --bv-danger-border: #fecaca;
    
    --bv-info: #0284c7;
    --bv-info-bg: #f0f9ff;
    --bv-info-border: #bae6fd;
    
    --bv-shadow-xs: 0 1px 2px 0 rgba(0, 0, 0, 0.04);
    --bv-shadow-sm: 0 1px 3px 0 rgba(0, 0, 0, 0.06), 0 1px 2px -1px rgba(0, 0, 0, 0.04);
    --bv-shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.06), 0 2px 4px -2px rgba(0, 0, 0, 0.04);
    --bv-shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.06), 0 4px 6px -4px rgba(0, 0, 0, 0.03);
    
    --bv-radius-sm: 6px;
    --bv-radius-md: 10px;
    --bv-radius-lg: 14px;
    --bv-radius-xl: 18px;
}

/* Global Reset & Typography */
body, .gradio-container, .gradio-container * {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
    -webkit-font-smoothing: antialiased;
}

.gradio-container {
    background-color: var(--bv-canvas-bg) !important;
    max-width: 1360px !important;
    margin: 0 auto !important;
    padding: 24px 20px !important;
}

/* Typography Hierarchy */
h1, h2, h3, h4, h5, h6 {
    color: var(--bv-text-primary) !important;
    font-weight: 700 !important;
    letter-spacing: -0.02em !important;
}

p, span, div, li, td, th {
    color: var(--bv-text-secondary);
}

strong, b {
    color: var(--bv-text-primary) !important;
}

/* Form Controls & Inputs */
label, label span, [data-testid="block-label"], .block-title {
    color: var(--bv-text-primary) !important;
    font-size: 0.86rem !important;
    font-weight: 600 !important;
    margin-bottom: 6px !important;
    display: inline-block !important;
}

input, textarea, select, .gr-input, .gr-dropdown, .gr-box, [data-testid="textbox"] input {
    background-color: var(--bv-surface) !important;
    color: var(--bv-text-primary) !important;
    border: 1px solid var(--bv-border) !important;
    border-radius: var(--bv-radius-md) !important;
    font-size: 0.92rem !important;
    font-weight: 500 !important;
    padding: 10px 14px !important;
    box-shadow: var(--bv-shadow-xs) !important;
    transition: all 0.15s ease-in-out !important;
}

input:focus, textarea:focus, select:focus {
    border-color: var(--bv-primary) !important;
    box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.15) !important;
    outline: none !important;
}

input::placeholder, textarea::placeholder {
    color: var(--bv-text-muted) !important;
    font-weight: 400 !important;
}

/* Top Header & Application Shell Bar */
.bv-saas-top-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: var(--bv-surface);
    border: 1px solid var(--bv-border);
    border-radius: var(--bv-radius-lg);
    padding: 14px 20px;
    margin-bottom: 12px;
    box-shadow: var(--bv-shadow-xs);
}

.bv-brand-section {
    display: flex;
    align-items: center;
    gap: 12px;
}

.bv-brand-logo-badge {
    background: linear-gradient(135deg, #4f46e5 0%, #3730a3 100%);
    color: #ffffff !important;
    font-weight: 800;
    font-size: 1.1rem;
    padding: 8px 12px;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(79, 70, 229, 0.25);
}

.bv-brand-title {
    font-size: 1.15rem !important;
    font-weight: 800 !important;
    color: var(--bv-text-primary) !important;
    margin: 0 !important;
    line-height: 1.2;
}

.bv-brand-sub {
    font-size: 0.78rem !important;
    color: var(--bv-text-muted) !important;
    margin: 0 !important;
}

.bv-header-meta-pills {
    display: flex;
    align-items: center;
    gap: 10px;
}

.bv-pill-tag {
    font-size: 0.8rem;
    font-weight: 600;
    padding: 5px 12px;
    border-radius: 20px;
    background: var(--bv-surface-muted);
    border: 1px solid var(--bv-border);
    color: var(--bv-text-secondary) !important;
}

.bv-pill-tag.bv-pill-live {
    background: var(--bv-success-bg);
    border-color: var(--bv-success-border);
    color: var(--bv-success) !important;
}

/* User Session Bar */
.bv-user-session-bar {
    display: flex !important;
    justify-content: space-between !important;
    align-items: center !important;
    background: #ffffff !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 10px !important;
    padding: 10px 18px !important;
    margin-bottom: 16px !important;
    box-shadow: 0 1px 2px rgba(0,0,0,0.03) !important;
}

.bv-auth-badge-admin {
    background: #fdf4ff;
    color: #86198f !important;
    border: 1px solid #f0abfc;
    font-weight: 700;
    font-size: 0.82rem;
    padding: 4px 12px;
    border-radius: 12px;
}

.bv-auth-badge-user {
    background: #eff6ff;
    color: #1e40af !important;
    border: 1px solid #bfdbfe;
    font-weight: 700;
    font-size: 0.82rem;
    padding: 4px 12px;
    border-radius: 12px;
}

/* Nav Buttons Bar */
.bv-nav-bar {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 14px;
}

/* Tab Navigation Buttons */
.gr-button {
    border-radius: var(--bv-radius-md) !important;
    font-size: 0.88rem !important;
    font-weight: 600 !important;
    padding: 8px 16px !important;
    transition: all 0.15s ease-in-out !important;
    box-shadow: var(--bv-shadow-xs) !important;
}

.gr-button-primary {
    background: var(--bv-primary) !important;
    color: #ffffff !important;
    border: 1px solid var(--bv-primary) !important;
}

.gr-button-primary:hover {
    background: var(--bv-primary-hover) !important;
    border-color: var(--bv-primary-hover) !important;
    box-shadow: 0 4px 8px rgba(79, 70, 229, 0.25) !important;
}

.gr-button-secondary {
    background: var(--bv-surface) !important;
    color: var(--bv-text-primary) !important;
    border: 1px solid var(--bv-border) !important;
}

.gr-button-secondary:hover {
    background: var(--bv-surface-hover) !important;
    border-color: #cbd5e1 !important;
}

.gr-button-stop {
    background: var(--bv-danger) !important;
    color: #ffffff !important;
    border: 1px solid var(--bv-danger) !important;
}

/* Executive Dashboard KPI Cards */
.bv-kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 16px;
    margin-bottom: 22px;
}

.bv-kpi-card {
    background: var(--bv-surface);
    border: 1px solid var(--bv-border);
    border-radius: var(--bv-radius-lg);
    padding: 18px 20px;
    box-shadow: var(--bv-shadow-xs);
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}

.bv-kpi-card:hover {
    transform: translateY(-2px);
    box-shadow: var(--bv-shadow-md);
}

.bv-kpi-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
}

.bv-kpi-label {
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--bv-text-muted);
    text-transform: uppercase;
    letter-spacing: 0.04em;
}

.bv-kpi-icon {
    font-size: 1.1rem;
}

.bv-kpi-val {
    font-size: 1.7rem;
    font-weight: 800;
    color: var(--bv-text-primary) !important;
    margin: 4px 0;
    letter-spacing: -0.03em;
}

.bv-kpi-footer {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 0.8rem;
}

.bv-kpi-trend {
    font-weight: 700;
    color: var(--bv-success) !important;
}

.bv-kpi-sub {
    color: var(--bv-text-muted);
}

/* AI Insights Banner */
.bv-ai-insight-box {
    background: linear-gradient(135deg, #f8fafc 0%, #eef2ff 100%);
    border: 1px solid #c7d2fe;
    border-radius: var(--bv-radius-lg);
    padding: 16px 20px;
    display: flex;
    align-items: flex-start;
    gap: 14px;
    margin-bottom: 22px;
    box-shadow: var(--bv-shadow-xs);
}

.bv-ai-sparkle-badge {
    background: #4f46e5;
    color: #ffffff;
    font-size: 0.8rem;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 6px;
    white-space: nowrap;
    margin-top: 2px;
}

.bv-ai-insight-content {
    flex: 1;
}

.bv-ai-insight-title {
    font-size: 0.95rem;
    font-weight: 700;
    color: var(--bv-text-primary) !important;
    margin: 0 0 4px 0;
}

.bv-ai-insight-text {
    font-size: 0.88rem;
    color: var(--bv-text-secondary) !important;
    margin: 0;
    line-height: 1.45;
}

/* Status Badges */
.bv-badge {
    display: inline-flex;
    align-items: center;
    font-size: 0.76rem;
    font-weight: 600;
    padding: 3px 9px;
    border-radius: 12px;
    letter-spacing: 0.01em;
}

.bv-badge-success {
    background: var(--bv-success-bg);
    color: #065f46 !important;
    border: 1px solid var(--bv-success-border);
}

.bv-badge-warning {
    background: var(--bv-warning-bg);
    color: #92400e !important;
    border: 1px solid var(--bv-warning-border);
}

.bv-badge-info {
    background: var(--bv-info-bg);
    color: #075985 !important;
    border: 1px solid var(--bv-info-border);
}

.bv-badge-neutral {
    background: var(--bv-surface-muted);
    color: var(--bv-text-secondary) !important;
    border: 1px solid var(--bv-border);
}

/* Catalog SaaS Product Card */
.bv-card-wrapper {
    background: var(--bv-surface) !important;
    border: 1px solid var(--bv-border) !important;
    border-radius: var(--bv-radius-lg) !important;
    padding: 16px !important;
    box-shadow: var(--bv-shadow-xs) !important;
    display: flex !important;
    flex-direction: column !important;
    transition: all 0.2s ease-in-out !important;
    margin-bottom: 16px !important;
}

.bv-card-wrapper:hover {
    border-color: #cbd5e1 !important;
    box-shadow: var(--bv-shadow-md) !important;
    transform: translateY(-2px) !important;
}

.bv-cover-container {
    position: relative;
    width: 100%;
    height: 250px;
    border-radius: var(--bv-radius-md);
    overflow: hidden;
    background: #f1f5f9;
    margin-bottom: 12px;
}

.bv-cover-img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.bv-lang-badge {
    position: absolute;
    top: 8px;
    right: 8px;
    background: rgba(15, 23, 42, 0.8);
    color: #ffffff !important;
    padding: 3px 9px;
    border-radius: 10px;
    font-size: 0.74rem;
    font-weight: 600;
    backdrop-filter: blur(4px);
}

.bv-genre-badge {
    font-size: 0.72rem;
    color: var(--bv-primary) !important;
    background: var(--bv-primary-light);
    border: 1px solid #c7d2fe;
    padding: 2px 8px;
    border-radius: 6px;
    text-transform: uppercase;
    font-weight: 700;
    letter-spacing: 0.04em;
    display: inline-block;
    margin-bottom: 6px;
}

.bv-book-title-heading {
    font-size: 1.05rem !important;
    font-weight: 700 !important;
    color: var(--bv-text-primary) !important;
    margin: 2px 0 3px 0 !important;
    line-height: 1.3 !important;
}

.bv-book-author-text {
    font-size: 0.84rem !important;
    color: var(--bv-text-secondary) !important;
    margin-bottom: 8px !important;
}

.bv-book-price-tag {
    font-size: 1.08rem !important;
    font-weight: 700 !important;
    color: var(--bv-primary) !important;
    margin: 4px 0 10px 0 !important;
}

/* Modern Data Table */
.bv-table-card {
    background: var(--bv-surface);
    border: 1px solid var(--bv-border);
    border-radius: var(--bv-radius-lg);
    box-shadow: var(--bv-shadow-xs);
    overflow: hidden;
}

.bv-table-header-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 14px 18px;
    background: var(--bv-surface-muted);
    border-bottom: 1px solid var(--bv-border);
}

.bv-table-heading {
    font-size: 0.9rem;
    font-weight: 700;
    color: var(--bv-text-primary);
}

.bv-table-responsive {
    overflow-x: auto;
}

.bv-saas-table {
    width: 100%;
    border-collapse: collapse;
    text-align: left;
}

.bv-saas-table th {
    background: var(--bv-surface-muted);
    color: var(--bv-text-muted) !important;
    font-size: 0.76rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    padding: 12px 18px;
    border-bottom: 1px solid var(--bv-border);
}

.bv-saas-table td {
    padding: 14px 18px;
    border-bottom: 1px solid var(--bv-border-subtle);
    color: var(--bv-text-primary) !important;
    font-size: 0.88rem;
    vertical-align: middle;
}

.bv-table-row:hover {
    background-color: var(--bv-surface-hover);
}

/* Chat Support UI */
#tab_chat, [id="tab_chat"], #chatbot_ui, #chatbot_ui [data-testid="chatbot"] {
    background-color: var(--bv-surface) !important;
}

#tab_chat *, [id="tab_chat"] *, #chatbot_ui *, #chat_input * {
    color: #000000 !important;
}
"""

def create_bookverse_app():
    """
    Constructs and returns the complete Gradio application instance for BookVerse OS.
    Handles layout components, authentication state, and role-based view visibility.
    """
    init_db()
    catalog_data = load_catalog()
    languages = get_unique_languages(catalog_data)
    genres = get_unique_genres(catalog_data)

    with gr.Blocks(title="BookVerse OS — Global Literature Platform") as demo:
        
        # State variables (Starts in Clean Default Guest session on landing page)
        auth_state = gr.State({
            "logged_in": False,
            "username": "guest",
            "full_name": "Guest Visitor",
            "email": "",
            "role": "guest"
        })
        cart_state = gr.State([])
        selected_book_id = gr.State("bk_001")
        selected_currency = gr.State("BOTH")

        # ---------------------------------------------------------------------
        # TOP ENTERPRISE HEADER
        # ---------------------------------------------------------------------
        with gr.Row():
            with gr.Column():
                gr.HTML(
                    """
                    <div class="bv-saas-top-header">
                        <div class="bv-brand-section">
                            <div class="bv-brand-logo-badge">📖 BV</div>
                            <div>
                                <h1 class="bv-brand-title">BookVerse OS</h1>
                                <p class="bv-brand-sub">Enterprise Global Literature Commerce & AI Intelligence Platform</p>
                            </div>
                        </div>
                        <div class="bv-header-meta-pills">
                            <span class="bv-pill-tag bv-pill-live">● Operational (v2.5 Enterprise)</span>
                            <span class="bv-pill-tag">🌐 15+ Languages</span>
                            <span class="bv-pill-tag">💳 INR ₹ / USD $ Dual Engine</span>
                        </div>
                    </div>
                    """
                )

        # ---------------------------------------------------------------------
        # ACTIVE USER SESSION BAR (Interactive Sign In / Sign Out Controls)
        # ---------------------------------------------------------------------
        def render_session_bar_html(auth):
            if not auth or not auth.get("logged_in"):
                return """
                <div style="display: flex; align-items: center; gap: 8px;">
                    <span style="font-size: 0.95rem; font-weight: 700; color: #0f172a;">🔒 Guest Visitor</span>
                    <span class="bv-badge bv-badge-neutral" style="font-size: 0.78rem;">Guest Mode</span>
                </div>
                """
            role = auth.get("role", "user")
            fname = auth.get("full_name", "User")
            
            if role == "admin":
                badge = '<span class="bv-auth-badge-admin">👑 Admin / Maintainer</span>'
            else:
                badge = '<span class="bv-auth-badge-user">👤 Customer Account</span>'

            return f"""
            <div style="display: flex; align-items: center; gap: 12px;">
                <span style="font-size: 0.95rem; font-weight: 700; color: #0f172a;">{html.escape(fname)}</span>
                {badge}
            </div>
            """

        with gr.Row(elem_classes=["bv-user-session-bar"]):
            with gr.Column(scale=4):
                user_session_banner = gr.HTML(render_session_bar_html(auth_state.value))
            with gr.Column(scale=1, min_width=160):
                top_btn_signin = gr.Button("🔑 Sign In / Sign Up", size="sm", variant="primary", visible=True)
                top_btn_signout = gr.Button("🚪 Sign Out", size="sm", variant="stop", visible=False)

        # ---------------------------------------------------------------------
        # TOP NAVIGATION BAR (Role-Responsive Buttons)
        # ---------------------------------------------------------------------
        with gr.Row(elem_classes=["bv-nav-bar"]):
            nav_btn_auth = gr.Button("🔐 Account / Login", variant="primary", size="sm")
            nav_btn_dash = gr.Button("📊 Dashboard", variant="secondary", size="sm", visible=False)
            nav_btn_shipping = gr.Button("📦 Orders & Shipping", variant="secondary", size="sm", visible=False)
            nav_btn_users = gr.Button("👥 Users Directory", variant="secondary", size="sm", visible=False)
            nav_btn_catalog = gr.Button("📚 Catalog", variant="secondary", size="sm")
            nav_btn_detail = gr.Button("📖 Product Details", variant="secondary", size="sm")
            nav_btn_cart = gr.Button("🛒 Shopping Cart", variant="secondary", size="sm")
            nav_btn_checkout = gr.Button("💳 Checkout", variant="secondary", size="sm")
            nav_btn_confirm = gr.Button("🧾 Confirmation", variant="secondary", size="sm")
            nav_btn_chat = gr.Button("🤖 AI Support", variant="secondary", size="sm")
            nav_btn_db = gr.Button("📜 DB Ledger", variant="secondary", size="sm", visible=False)

        # Live Cart Status Summary Header
        cart_status_banner = gr.Markdown("🛒 **Active Cart:** 0 item(s) | Estimated Total: **₹0.00 ($0.00 USD)** | Engine: **BOTH**")

        # ---------------------------------------------------------------------
        # TABS INTERFACE (Strict Role Visibility Gating)
        # ---------------------------------------------------------------------
        with gr.Tabs() as tabs:

            # =================================================================
            # TAB: LOGIN & USER REGISTRATION FLOW
            # =================================================================
            with gr.Tab("🔐 Account & Login", id="tab_auth") as tab_auth:
                gr.Markdown("### 🔐 BookVerse Identity & Access Management")

                with gr.Tabs() as auth_subtabs:
                    
                    # Subtab 1: Clean Secure Sign In
                    with gr.Tab("🔑 Sign In"):
                        with gr.Row():
                            with gr.Column(scale=1):
                                gr.Markdown("#### 🔑 Account Sign In")
                                gr.Markdown("Sign in with your username and password to access your BookVerse account.")
                                
                                login_username_in = gr.Textbox(label="Username *", placeholder="Enter your username", value="")
                                login_password_in = gr.Textbox(label="Password *", type="password", placeholder="Enter your password", value="")
                                btn_do_login = gr.Button("Sign In ➔", variant="primary")
                                login_feedback = gr.Markdown()

                    # Subtab 2: Register New User
                    with gr.Tab("📝 Register New User"):
                        gr.Markdown("#### 📝 Create a New Customer Profile")
                        gr.Markdown("Register a new standard user account to browse books, add items to cart, place orders, and chat with AI Support.")
                        
                        with gr.Row():
                            with gr.Column(scale=1):
                                reg_username_in = gr.Textbox(label="Desired Username (3-25 alphanumeric chars) *", placeholder="e.g. charlie")
                                reg_fullname_in = gr.Textbox(label="Full Name *", placeholder="e.g. Charlie Brown")
                                reg_email_in = gr.Textbox(label="Email Address *", placeholder="e.g. charlie@example.com")
                            
                            with gr.Column(scale=1):
                                reg_password_in = gr.Textbox(label="Password (min 6 chars) *", type="password", placeholder="Choose a secure password")
                                reg_confirm_password_in = gr.Textbox(label="Confirm Password *", type="password", placeholder="Re-enter password")
                                gr.HTML("""
                                <div style="font-size: 0.8rem; color: #64748b; padding: 8px 0;">
                                    ℹ️ <em>New registrations receive standard customer permissions. All customer data is safely persisted in the local SQLite ledger.</em>
                                </div>
                                """)
                                btn_do_register = gr.Button("Create Account & Auto Sign In ➔", variant="primary")
                        
                        register_feedback = gr.Markdown()

                    # Subtab 3: Active Session & Logout
                    with gr.Tab("👤 Active Session & Logout"):
                        current_session_info = gr.Markdown("### Current Logged-in Account:\n**Guest Visitor** — **Guest Mode**")
                        btn_do_logout = gr.Button("🚪 Sign Out", variant="stop")
                        logout_feedback = gr.Markdown()

            # =================================================================
            # TAB 0: EXECUTIVE SAAS DASHBOARD (Admin Only - Hidden by Default)
            # =================================================================
            with gr.Tab("📊 Executive Dashboard", id="tab_dashboard", visible=False) as tab_dash:
                gr.HTML(
                    """
                    <div class="bv-kpi-grid">
                        <div class="bv-kpi-card">
                            <div class="bv-kpi-header">
                                <span class="bv-kpi-label">Gross Merchandise Value</span>
                                <span class="bv-kpi-icon">📈</span>
                            </div>
                            <div class="bv-kpi-val">₹1,24,580</div>
                            <div class="bv-kpi-footer">
                                <span class="bv-kpi-trend">↑ +14.2%</span>
                                <span class="bv-kpi-sub">vs last month ($1,540 USD)</span>
                            </div>
                        </div>
                        <div class="bv-kpi-card">
                            <div class="bv-kpi-header">
                                <span class="bv-kpi-label">Global Orders Placed</span>
                                <span class="bv-kpi-icon">📦</span>
                            </div>
                            <div class="bv-kpi-val">48 Orders</div>
                            <div class="bv-kpi-footer">
                                <span class="bv-kpi-trend">↑ 100%</span>
                                <span class="bv-kpi-sub">Saved to SQLite Ledger</span>
                            </div>
                        </div>
                        <div class="bv-kpi-card">
                            <div class="bv-kpi-header">
                                <span class="bv-kpi-label">Active Catalog Titles</span>
                                <span class="bv-kpi-icon">📚</span>
                            </div>
                            <div class="bv-kpi-val">15 Masterpieces</div>
                            <div class="bv-kpi-footer">
                                <span class="bv-kpi-trend">7 Languages</span>
                                <span class="bv-kpi-sub">Nobel & World Classics</span>
                            </div>
                        </div>
                        <div class="bv-kpi-card">
                            <div class="bv-kpi-header">
                                <span class="bv-kpi-label">Avg Order Value (AOV)</span>
                                <span class="bv-kpi-icon">⚡</span>
                            </div>
                            <div class="bv-kpi-val">₹2,595</div>
                            <div class="bv-kpi-footer">
                                <span class="bv-kpi-trend">↑ +8.4%</span>
                                <span class="bv-kpi-sub">Dual Currency Settled</span>
                            </div>
                        </div>
                    </div>

                    <div class="bv-ai-insight-box">
                        <span class="bv-ai-sparkle-badge">✨ AI INSIGHT</span>
                        <div class="bv-ai-insight-content">
                            <h4 class="bv-ai-insight-title">Q3 Global Literature Demand Velocity</h4>
                            <p class="bv-ai-insight-text">European and Asian historical masterpieces (Spanish, Japanese, Hindi) represent 68% of checkout volume. Stock threshold alert: 3 titles have fewer than 15 copies remaining in regional fulfillment hubs.</p>
                        </div>
                    </div>
                    """
                )

                gr.Markdown("### 🚀 Quick Launch Workflows")
                with gr.Row():
                    dash_btn_browse = gr.Button("📚 Browse International Catalog", variant="primary")
                    dash_btn_shipping = gr.Button("📦 Inspect Orders & Shipping", variant="secondary")
                    dash_btn_cart = gr.Button("🛒 Review Active Cart", variant="secondary")
                    dash_btn_copilot = gr.Button("🤖 Launch AI Support Copilot", variant="secondary")

            # =================================================================
            # TAB: ORDERS & SHIPPING STATUS (Admin Only - Hidden by Default)
            # =================================================================
            with gr.Tab("📦 Orders & Shipping Status", id="tab_shipping", visible=False) as tab_shipping:
                gr.Markdown("### 📦 Global Orders & Shipping Status Tracker")
                gr.Markdown("Real-time order fulfillment ledger, shipment dispatch telemetry, tracking codes, and carrier management.")
                
                orders_shipping_table_html = gr.HTML(render_orders_shipping_table_html())
                
                with gr.Row():
                    btn_refresh_shipping_table = gr.Button("🔄 Refresh Orders & Shipping Ledger", variant="secondary")

                gr.Markdown("### 🚚 Update Shipping Status (Fulfillment Console)")
                with gr.Row():
                    order_select_dropdown = gr.Dropdown(
                        choices=get_order_ids_list(),
                        label="Select Order ID",
                        scale=2
                    )
                    shipping_status_dropdown = gr.Dropdown(
                        choices=["Processing", "Shipped", "In Transit", "Delivered"],
                        value="Shipped",
                        label="New Shipping Status",
                        scale=1
                    )
                    carrier_dropdown = gr.Dropdown(
                        choices=["BookVerse Express", "FedEx Global", "DHL Express", "BlueDart International"],
                        value="BookVerse Express",
                        label="Carrier",
                        scale=1
                    )
                    tracking_input = gr.Textbox(
                        label="Tracking Number",
                        placeholder="e.g. BV-TRK-984521",
                        scale=1
                    )
                    btn_update_shipping = gr.Button("⚡ Update Shipment", variant="primary", scale=1)

                shipping_update_feedback = gr.Markdown()

            # =================================================================
            # TAB: USER DIRECTORY & ACTIVE ACCOUNTS (Admin Only - Hidden by Default)
            # =================================================================
            with gr.Tab("👥 User Directory & Accounts", id="tab_users", visible=False) as tab_users:
                gr.Markdown("### 👥 BookVerse User Directory & Active Accounts Ledger")
                gr.Markdown("Real-time telemetry showing registered users, customer accounts, and system maintainers.")
                
                users_active_table_html = gr.HTML(render_users_table_html())
                
                with gr.Row():
                    btn_refresh_users_table = gr.Button("🔄 Refresh User Directory", variant="primary")

            # =================================================================
            # TAB 1: CATALOG / PRODUCTS (Public / Customer / Admin)
            # =================================================================
            with gr.Tab("📚 Products & Catalog", id="tab_catalog") as tab_catalog:
                gr.Markdown("### 🔍 Search & Filter International Books")
                with gr.Row():
                    search_input = gr.Textbox(
                        placeholder="Search by title, author, or keyword...",
                        label="Search Catalog",
                        scale=3
                    )
                    lang_filter = gr.Dropdown(
                        choices=languages,
                        value="All Languages",
                        label="Language Filter",
                        scale=1
                    )
                    genre_filter = gr.Dropdown(
                        choices=genres,
                        value="All Genres",
                        label="Genre Filter",
                        scale=1
                    )
                    currency_toggle = gr.Dropdown(
                        choices=["BOTH", "INR", "USD"],
                        value="BOTH",
                        label="Display Currency",
                        scale=1
                    )

                catalog_notification = gr.Markdown()

                gr.Markdown("### 📖 Curated Catalog Data Grid")
                
                # Interactive Book Cards Grid (15 books rendered with direct buttons)
                book_card_buttons = {}
                book_card_add_buttons = {}

                with gr.Column():
                    for i in range(0, len(catalog_data), 3):
                        chunk = catalog_data[i:i+3]
                        with gr.Row():
                            for book in chunk:
                                b_id = book["id"]
                                with gr.Column(scale=1, elem_classes=["bv-card-wrapper"]):
                                    cover_url = book.get("cover_image_url", "")
                                    thumb_url = book.get("thumbnail_url", cover_url)
                                    b64_src = get_image_base64(thumb_url)
                                    
                                    card_html = gr.HTML(f"""
                                    <div class="bv-cover-container">
                                        <img src="{b64_src}" alt="{book['title']}" class="bv-cover-img"/>
                                        <span class="bv-lang-badge">{book['language']}</span>
                                    </div>
                                    <div class="bv-genre-badge">{book['genre']}</div>
                                    <div class="bv-book-title-heading">{book['title']}</div>
                                    <div class="bv-book-author-text">by {book['author']}</div>
                                    <div class="bv-book-price-tag">{format_price(book['price_inr'], book['price_usd'], 'BOTH')}</div>
                                    """)

                                    with gr.Row():
                                        btn_view = gr.Button(f"🔎 Details", variant="secondary", size="sm")
                                        btn_add = gr.Button(f"🛒 Add to Cart", variant="primary", size="sm")
                                        
                                        book_card_buttons[b_id] = btn_view
                                        book_card_add_buttons[b_id] = btn_add

            # =================================================================
            # TAB 2: BOOK DETAIL
            # =================================================================
            with gr.Tab("📖 Book Details", id="tab_detail") as tab_detail:
                gr.Markdown("### 📖 Product Detail Studio")
                
                with gr.Row():
                    with gr.Column(scale=1):
                        detail_cover_image = gr.Image(label="Book Cover Preview", interactive=False, height=450)
                    
                    with gr.Column(scale=2):
                        detail_title = gr.Markdown("## Title")
                        detail_author_lang = gr.Markdown("**Author & Language**")
                        detail_price = gr.Markdown("### Price")
                        detail_stock = gr.Markdown("**Stock Status**")
                        detail_desc = gr.Markdown("Description")
                        
                        with gr.Row():
                            detail_qty_number = gr.Number(value=1, minimum=1, maximum=10, label="Quantity", precision=0)
                            btn_detail_add_cart = gr.Button("🛒 Add to Cart", variant="primary")
                        
                        with gr.Row():
                            btn_back_catalog = gr.Button("⬅️ Back to Catalog", variant="secondary")
                            btn_detail_go_cart = gr.Button("💳 Go to Shopping Cart ➔", variant="secondary")

                detail_notification = gr.Markdown()

            # =================================================================
            # TAB 3: CART
            # =================================================================
            with gr.Tab("🛒 Shopping Cart", id="tab_cart") as tab_cart:
                gr.Markdown("### 🛒 Active Shopping Cart & Order Review")
                cart_view_html = gr.HTML()
                
                with gr.Row():
                    btn_cart_back_cat = gr.Button("⬅️ Continue Shopping", variant="secondary")
                    btn_clear_cart = gr.Button("🗑️ Clear Cart", variant="stop")
                    btn_refresh_cart = gr.Button("🔄 Refresh View", variant="secondary")
                    btn_proceed_checkout = gr.Button("💳 Proceed to Checkout ➔", variant="primary")

            # =================================================================
            # TAB 4: CHECKOUT
            # =================================================================
            with gr.Tab("💳 Checkout & Payment", id="tab_checkout") as tab_checkout:
                with gr.Row():
                    with gr.Column(scale=2):
                        gr.Markdown("### 📝 Customer Shipping & Billing Details")
                        input_name = gr.Textbox(label="Full Name *", placeholder="e.g. Eleanor Vance", value="")
                        input_address = gr.Textbox(
                            label="Complete Shipping Address *", 
                            placeholder="e.g. 742 Evergreen Terrace, Springfield, OR 97477",
                            value="123 Main St, New York, NY 10001",
                            lines=3
                        )
                        input_mobile = gr.Textbox(label="Mobile Contact Number (10-15 digits) *", placeholder="e.g. +19876543210 or 9876543210", value="+19876543210")
                        
                        gr.Markdown("### 🔒 Payment Gateway Simulator (Razorpay Ready)")
                        simulate_payment_toggle = gr.Radio(
                            choices=[("Simulate Payment Success (200 OK)", True), ("Simulate Bank Decline (Failure)", False)],
                            value=True,
                            label="Payment Outcome Simulator"
                        )
                        
                        checkout_error_box = gr.Markdown()
                        
                        with gr.Row():
                            btn_checkout_back_cart = gr.Button("⬅️ Return to Cart", variant="secondary")
                            btn_submit_order = gr.Button("⚡ Complete Order & Pay", variant="primary")

                    with gr.Column(scale=1):
                        checkout_summary_preview = gr.HTML()

            # =================================================================
            # TAB 5: ORDER CONFIRMATION
            # =================================================================
            with gr.Tab("🧾 Order Confirmation", id="tab_confirmation") as tab_confirm:
                confirmation_view_html = gr.HTML("""
                <div class="bv-empty-state" style="padding: 30px; text-align: center;">
                    <div class="bv-empty-icon" style="font-size: 2.2rem; margin-bottom: 8px;">🧾</div>
                    <h3 class="bv-empty-title" style="font-size: 1.1rem; font-weight: 700;">No Active Order Selected</h3>
                    <p class="bv-empty-desc" style="color: #64748b;">Complete checkout to view your official invoice, delivery tracking, and receipt.</p>
                </div>
                """)
                
                with gr.Row():
                    btn_confirm_back_cat = gr.Button("📚 Shop More Books", variant="primary")

            # =================================================================
            # TAB 6: CHAT SUPPORT / AI COPILOT
            # =================================================================
            with gr.Tab("🤖 AI Copilot Support", id="tab_chat", elem_id="tab_chat") as tab_chat:
                gr.Markdown("### 🤖 BookVerse AI Customer Support Copilot")
                gr.Markdown("Ask policy queries regarding global shipping rates, 30-day returns, currencies, or order tracking status.")
                
                chatbot_ui = gr.Chatbot(
                    value=[{"role": "assistant", "content": "Hello! I am your BookVerse Support Assistant 📚. How can I help you with shipping, returns, currencies, or order tracking today?"}],
                    height=400,
                    elem_id="chatbot_ui"
                )
                
                with gr.Row():
                    chat_input = gr.Textbox(placeholder="Type your question here...", label="Your Question", scale=4, elem_id="chat_input")
                    btn_send_chat = gr.Button("Send ➔", variant="primary", scale=1)
                
                with gr.Row():
                    btn_faq1 = gr.Button("🚚 Shipping Policy")
                    btn_faq2 = gr.Button("📦 Return & Refund")
                    btn_faq3 = gr.Button("💱 Currencies Accepted")
                    btn_faq4 = gr.Button("📍 Order Tracking")

            # =================================================================
            # TAB 7: DATABASE LEDGER (Admin Only - Hidden by Default)
            # =================================================================
            with gr.Tab("📜 SQLite DB Ledger", id="tab_db", visible=False) as tab_db:
                gr.Markdown("### 📜 SQLite Orders Database Ledger (`orders.db`)")
                gr.Markdown("Live telemetry, raw order persistence, and registered user accounts in SQLite.")
                
                with gr.Row():
                    btn_load_db_orders = gr.Button("🔄 Refresh Orders Table", variant="primary")
                    btn_load_db_users = gr.Button("👥 Refresh Users Table", variant="secondary")

                saved_orders_df = gr.JSON(label="Saved Orders Database Dump (orders.db)")
                saved_users_df = gr.JSON(label="Registered Users Database Dump (orders.db)")

        # ---------------------------------------------------------------------
        # HELPER & EVENT HANDLERS
        # ---------------------------------------------------------------------

        def get_cart_status_text(cart: list, curr: str) -> str:
            """Formats the header live cart summary bar string."""
            totals = calculate_cart_totals(cart)
            total_str = format_price(totals["total_inr"], totals["total_usd"], curr)
            return f"🛒 **Active Cart:** {totals['item_count']} item(s) | Estimated Total: **{total_str}** | Engine: **{curr}**"

        def update_book_detail(b_id: str, curr: str):
            """Updates book details view components for a chosen book ID."""
            book = get_book_by_id(b_id)
            if not book:
                return None, "## Book Not Found", "", "", "", "", ""
            
            cover_path = os.path.abspath(book.get("cover_image_url", "")) if book.get("cover_image_url") else None
            title_md = f"## {book['title']}"
            author_md = f"**Author:** {book['author']} | **Language:** {book['language']} | **Genre:** {book['genre']}"
            price_str = format_price(book['price_inr'], book['price_usd'], curr)
            price_md = f"### Price: <span style='color:#4f46e5;'>{price_str}</span>"
            stock_md = f"**In Stock:** {book['stock_qty']} copies available"
            desc_md = f"### Overview\n{book['description']}"
            
            return cover_path, title_md, author_md, price_md, stock_md, desc_md, ""

        def apply_role_visibility(auth: dict):
            """Updates UI components, top session bar, and tab visibilities based on user role."""
            is_logged_in = bool(auth and auth.get("logged_in"))
            is_admin = bool(is_logged_in and auth.get("role") == "admin")
            fname = auth.get("full_name", "Guest Visitor") if auth else "Guest Visitor"
            role_label = "Admin / Maintainer" if is_admin else ("Customer Account" if is_logged_in else "Guest Mode")

            session_html = render_session_bar_html(auth)
            current_sess_md = f"### Current Logged-in Account:\n**{fname}** — **{role_label}**"
            users_html = render_users_table_html() if is_admin else ""

            return (
                session_html,
                current_sess_md,
                gr.update(visible=not is_logged_in), # top_btn_signin
                gr.update(visible=is_logged_in),     # top_btn_signout
                gr.update(visible=is_admin),         # nav_btn_dash
                gr.update(visible=is_admin),         # nav_btn_shipping
                gr.update(visible=is_admin),         # nav_btn_users
                gr.update(visible=is_admin),         # nav_btn_db
                gr.update(visible=is_admin),         # tab_dash (gr.Tab)
                gr.update(visible=is_admin),         # tab_shipping (gr.Tab)
                gr.update(visible=is_admin),         # tab_users (gr.Tab)
                gr.update(visible=is_admin),         # tab_db (gr.Tab)
                users_html,                          # users_active_table_html
                fname if is_logged_in else ""        # default checkout customer name
            )

        # Authentication Handlers
        def handle_login(username, password):
            """Validates credentials and updates authentication state and role visibility."""
            success, msg, user = authenticate_user(username, password)
            if success and user:
                new_auth = {
                    "logged_in": True,
                    "username": user["username"],
                    "full_name": user["full_name"],
                    "email": user["email"],
                    "role": user["role"]
                }
                role_updates = apply_role_visibility(new_auth)
                target_tab = "tab_dashboard" if user["role"] == "admin" else "tab_catalog"
                return (
                    new_auth,
                    f"✅ {msg}",
                    gr.Tabs(selected=target_tab),
                    *role_updates
                )
            else:
                return (
                    gr.State(auth_state.value),
                    f"{msg}",
                    gr.Tabs(),
                    gr.update(), gr.update(), gr.update(), gr.update(), gr.update(),
                    gr.update(), gr.update(), gr.update(), gr.update(), gr.update(),
                    gr.update(), gr.update(), gr.update(), gr.update()
                )

        btn_do_login.click(
            fn=handle_login,
            inputs=[login_username_in, login_password_in],
            outputs=[
                auth_state,
                login_feedback,
                tabs,
                user_session_banner,
                current_session_info,
                top_btn_signin,
                top_btn_signout,
                nav_btn_dash,
                nav_btn_shipping,
                nav_btn_users,
                nav_btn_db,
                tab_dash,
                tab_shipping,
                tab_users,
                tab_db,
                users_active_table_html,
                input_name
            ]
        )

        # Registration Handler
        def handle_register(username, full_name, email, password, confirm_pw):
            """Processes new customer registration and automatically logs in."""
            if password != confirm_pw:
                return (
                    gr.State(auth_state.value),
                    "❌ Passwords do not match.",
                    gr.Tabs(),
                    gr.update(), gr.update(), gr.update(), gr.update(), gr.update(),
                    gr.update(), gr.update(), gr.update(), gr.update(), gr.update(),
                    gr.update(), gr.update(), gr.update(), gr.update()
                )

            success, msg, user = create_user(username, password, full_name, email, role="user")
            if success and user:
                new_auth = {
                    "logged_in": True,
                    "username": user["username"],
                    "full_name": user["full_name"],
                    "email": user["email"],
                    "role": user["role"]
                }
                role_updates = apply_role_visibility(new_auth)
                return (
                    new_auth,
                    f"✅ {msg}",
                    gr.Tabs(selected="tab_catalog"),
                    *role_updates
                )
            else:
                return (
                    gr.State(auth_state.value),
                    f"{msg}",
                    gr.Tabs(),
                    gr.update(), gr.update(), gr.update(), gr.update(), gr.update(),
                    gr.update(), gr.update(), gr.update(), gr.update(), gr.update(),
                    gr.update(), gr.update(), gr.update(), gr.update()
                )

        btn_do_register.click(
            fn=handle_register,
            inputs=[reg_username_in, reg_fullname_in, reg_email_in, reg_password_in, reg_confirm_password_in],
            outputs=[
                auth_state,
                register_feedback,
                tabs,
                user_session_banner,
                current_session_info,
                top_btn_signin,
                top_btn_signout,
                nav_btn_dash,
                nav_btn_shipping,
                nav_btn_users,
                nav_btn_db,
                tab_dash,
                tab_shipping,
                tab_users,
                tab_db,
                users_active_table_html,
                input_name
            ]
        )

        # Logout Handler
        def handle_logout():
            """Resets session back to unauthenticated Guest state and hides protected tabs."""
            guest_auth = {
                "logged_in": False,
                "username": "guest",
                "full_name": "Guest Visitor",
                "email": "",
                "role": "guest"
            }
            role_updates = apply_role_visibility(guest_auth)
            return (
                guest_auth,
                "✅ You have been signed out.",
                gr.Tabs(selected="tab_auth"),
                *role_updates
            )

        btn_do_logout.click(
            fn=handle_logout,
            outputs=[
                auth_state,
                logout_feedback,
                tabs,
                user_session_banner,
                current_session_info,
                top_btn_signin,
                top_btn_signout,
                nav_btn_dash,
                nav_btn_shipping,
                nav_btn_users,
                nav_btn_db,
                tab_dash,
                tab_shipping,
                tab_users,
                tab_db,
                users_active_table_html,
                input_name
            ]
        )

        top_btn_signout.click(
            fn=handle_logout,
            outputs=[
                auth_state,
                logout_feedback,
                tabs,
                user_session_banner,
                current_session_info,
                top_btn_signin,
                top_btn_signout,
                nav_btn_dash,
                nav_btn_shipping,
                nav_btn_users,
                nav_btn_db,
                tab_dash,
                tab_shipping,
                tab_users,
                tab_db,
                users_active_table_html,
                input_name
            ]
        )

        top_btn_signin.click(
            fn=lambda: gr.Tabs(selected="tab_auth"),
            outputs=[tabs]
        )

        # Shipping Update Handler (Admin)
        def handle_shipping_update(order_id: str, status: str, carrier: str, tracking: str):
            """Updates dispatch telemetry for an order."""
            if not order_id:
                return "❌ Please select an Order ID to update.", render_orders_shipping_table_html(), gr.update()
            
            ok = update_order_shipping(order_id, status, tracking, carrier)
            if ok:
                new_table = render_orders_shipping_table_html()
                new_dropdown = gr.update(choices=get_order_ids_list(), value=order_id)
                return f"✅ Order <strong>{order_id}</strong> updated to <strong>{status}</strong> ({carrier} / {tracking})", new_table, new_dropdown
            else:
                return f"❌ Failed to update order {order_id}.", render_orders_shipping_table_html(), gr.update()

        btn_update_shipping.click(
            fn=handle_shipping_update,
            inputs=[order_select_dropdown, shipping_status_dropdown, carrier_dropdown, tracking_input],
            outputs=[shipping_update_feedback, orders_shipping_table_html, order_select_dropdown]
        )

        btn_refresh_shipping_table.click(
            fn=lambda: (render_orders_shipping_table_html(), gr.update(choices=get_order_ids_list())),
            outputs=[orders_shipping_table_html, order_select_dropdown]
        )

        btn_refresh_users_table.click(
            fn=render_users_table_html,
            outputs=[users_active_table_html]
        )

        # Navigation Bar Buttons
        nav_btn_auth.click(fn=lambda: gr.Tabs(selected="tab_auth"), outputs=[tabs])
        nav_btn_dash.click(fn=lambda: gr.Tabs(selected="tab_dashboard"), outputs=[tabs])
        nav_btn_shipping.click(fn=lambda: gr.Tabs(selected="tab_shipping"), outputs=[tabs])
        nav_btn_users.click(fn=lambda: gr.Tabs(selected="tab_users"), outputs=[tabs])
        nav_btn_catalog.click(fn=lambda: gr.Tabs(selected="tab_catalog"), outputs=[tabs])
        nav_btn_detail.click(fn=lambda: gr.Tabs(selected="tab_detail"), outputs=[tabs])
        nav_btn_cart.click(fn=lambda: gr.Tabs(selected="tab_cart"), outputs=[tabs])
        nav_btn_checkout.click(fn=lambda: gr.Tabs(selected="tab_checkout"), outputs=[tabs])
        nav_btn_confirm.click(fn=lambda: gr.Tabs(selected="tab_confirmation"), outputs=[tabs])
        nav_btn_chat.click(fn=lambda: gr.Tabs(selected="tab_chat"), outputs=[tabs])
        nav_btn_db.click(fn=lambda: gr.Tabs(selected="tab_db"), outputs=[tabs])

        dash_btn_browse.click(fn=lambda: gr.Tabs(selected="tab_catalog"), outputs=[tabs])
        dash_btn_shipping.click(fn=lambda: gr.Tabs(selected="tab_shipping"), outputs=[tabs])
        dash_btn_cart.click(fn=lambda: gr.Tabs(selected="tab_cart"), outputs=[tabs])
        dash_btn_copilot.click(fn=lambda: gr.Tabs(selected="tab_chat"), outputs=[tabs])

        btn_back_catalog.click(fn=lambda: gr.Tabs(selected="tab_catalog"), outputs=[tabs])
        btn_cart_back_cat.click(fn=lambda: gr.Tabs(selected="tab_catalog"), outputs=[tabs])
        btn_checkout_back_cart.click(fn=lambda: gr.Tabs(selected="tab_cart"), outputs=[tabs])
        btn_confirm_back_cat.click(fn=lambda: gr.Tabs(selected="tab_catalog"), outputs=[tabs])

        # Bind event for EVERY book card in the catalog grid!
        for b_id, btn_view in book_card_buttons.items():
            def make_view_handler(target_id):
                return lambda curr: (
                    target_id,
                    *update_book_detail(target_id, curr),
                    gr.Tabs(selected="tab_detail")
                )
            
            btn_view.click(
                fn=make_view_handler(b_id),
                inputs=[currency_toggle],
                outputs=[selected_book_id, detail_cover_image, detail_title, detail_author_lang, detail_price, detail_stock, detail_desc, detail_notification, tabs]
            )

        for b_id, btn_add in book_card_add_buttons.items():
            def make_add_handler(target_id):
                return lambda cart, curr: (
                    add_to_cart(cart, target_id, load_catalog(), qty=1)[0],
                    add_to_cart(cart, target_id, load_catalog(), qty=1)[1],
                    render_cart_html(add_to_cart(cart, target_id, load_catalog(), qty=1)[0], curr),
                    get_cart_status_text(add_to_cart(cart, target_id, load_catalog(), qty=1)[0], curr)
                )

            btn_add.click(
                fn=make_add_handler(b_id),
                inputs=[cart_state, currency_toggle],
                outputs=[cart_state, catalog_notification, cart_view_html, cart_status_banner]
            )

        # Currency Change event
        def on_currency_change(cart, curr, b_id):
            cart_html = render_cart_html(cart, curr)
            status_txt = get_cart_status_text(cart, curr)
            detail_tuple = update_book_detail(b_id, curr)
            return cart_html, status_txt, curr, detail_tuple[3]

        currency_toggle.change(
            fn=on_currency_change,
            inputs=[cart_state, currency_toggle, selected_book_id],
            outputs=[cart_view_html, cart_status_banner, selected_currency, detail_price]
        )

        # Detail Add to Cart
        def detail_add_handler(cart, b_id, qty, curr):
            updated_cart, msg = add_to_cart(cart, b_id, load_catalog(), qty=int(qty or 1))
            c_html = render_cart_html(updated_cart, curr)
            status_txt = get_cart_status_text(updated_cart, curr)
            return updated_cart, msg, c_html, status_txt

        btn_detail_add_cart.click(
            fn=detail_add_handler,
            inputs=[cart_state, selected_book_id, detail_qty_number, currency_toggle],
            outputs=[cart_state, detail_notification, cart_view_html, cart_status_banner]
        )

        btn_detail_go_cart.click(
            fn=lambda: gr.Tabs(selected="tab_cart"),
            outputs=[tabs]
        )

        # Cart management handlers
        def update_cart_display(cart, curr):
            return render_cart_html(cart, curr)

        btn_refresh_cart.click(
            fn=update_cart_display,
            inputs=[cart_state, currency_toggle],
            outputs=[cart_view_html]
        )

        btn_clear_cart.click(
            fn=lambda curr: (clear_cart(), render_cart_html([], curr), get_cart_status_text([], curr)),
            inputs=[currency_toggle],
            outputs=[cart_state, cart_view_html, cart_status_banner]
        )

        btn_proceed_checkout.click(
            fn=lambda cart, name, addr, mob, curr: render_checkout_summary_html(cart, name, addr, mob, curr),
            inputs=[cart_state, input_name, input_address, input_mobile, currency_toggle],
            outputs=[checkout_summary_preview]
        ).then(
            fn=lambda: gr.Tabs(selected="tab_checkout"),
            outputs=[tabs]
        )

        # Live Checkout summary updater on input
        for input_elem in [input_name, input_address, input_mobile]:
            input_elem.change(
                fn=render_checkout_summary_html,
                inputs=[cart_state, input_name, input_address, input_mobile, currency_toggle],
                outputs=[checkout_summary_preview]
            )

        # Order Submit & Payment Handler
        def process_order_handler(cart, name, address, mobile, sim_success, curr, auth):
            if not cart:
                return (
                    cart,
                    "❌ Your cart is empty. Please add books from the catalog.",
                    render_order_confirmation_html(None, curr),
                    gr.Tabs(),
                    get_cart_status_text(cart, curr),
                    render_orders_shipping_table_html(),
                    gr.update()
                )

            is_valid, err_msg = validate_checkout_fields(name, address, mobile)
            if not is_valid:
                return (
                    cart,
                    err_msg,
                    render_order_confirmation_html(None, curr),
                    gr.Tabs(),
                    get_cart_status_text(cart, curr),
                    render_orders_shipping_table_html(),
                    gr.update()
                )

            totals = calculate_cart_totals(cart)
            username = auth.get("username", "guest") if auth else "guest"

            # Invoke payment.py
            payment_res = process_payment(
                customer_name=name.strip(),
                address=address.strip(),
                mobile=mobile.strip(),
                items=cart,
                total_inr=totals["total_inr"],
                total_usd=totals["total_usd"],
                simulate_success=sim_success,
                username=username
            )

            conf_html = render_order_confirmation_html(payment_res, curr)

            if payment_res.get("success"):
                new_cart = []
                c_html = render_cart_html(new_cart, curr)
                status_txt = get_cart_status_text(new_cart, curr)
                new_shipping_table = render_orders_shipping_table_html()
                new_dropdown = gr.update(choices=get_order_ids_list())
                return (
                    new_cart,
                    "✅ Order placed successfully! View confirmation below.",
                    conf_html,
                    gr.Tabs(selected="tab_confirmation"),
                    status_txt,
                    new_shipping_table,
                    new_dropdown
                )
            else:
                status_txt = get_cart_status_text(cart, curr)
                return (
                    cart,
                    f"❌ Payment Failed: {payment_res.get('message')}",
                    conf_html,
                    gr.Tabs(selected="tab_confirmation"),
                    status_txt,
                    render_orders_shipping_table_html(),
                    gr.update()
                )

        btn_submit_order.click(
            fn=process_order_handler,
            inputs=[cart_state, input_name, input_address, input_mobile, simulate_payment_toggle, currency_toggle, auth_state],
            outputs=[cart_state, checkout_error_box, confirmation_view_html, tabs, cart_status_banner, orders_shipping_table_html, order_select_dropdown]
        )

        # Database orders and users viewer (Admin)
        btn_load_db_orders.click(
            fn=list_orders,
            outputs=[saved_orders_df]
        )
        btn_load_db_users.click(
            fn=list_users,
            outputs=[saved_users_df]
        )

        # Chatbot handlers (LangGraph DeepSeek Agent)
        def chat_reply_handler(user_msg, history):
            if history is None:
                history = []
            if not user_msg or not user_msg.strip():
                return "", history
            response = respond_to_query_graph(user_msg, history)
            updated_history = list(history)
            updated_history.append({"role": "user", "content": user_msg})
            updated_history.append({"role": "assistant", "content": response})
            return "", updated_history

        btn_send_chat.click(
            fn=chat_reply_handler,
            inputs=[chat_input, chatbot_ui],
            outputs=[chat_input, chatbot_ui]
        )
        chat_input.submit(
            fn=chat_reply_handler,
            inputs=[chat_input, chatbot_ui],
            outputs=[chat_input, chatbot_ui]
        )

        # Quick FAQ Buttons
        btn_faq1.click(fn=lambda h: chat_reply_handler("What is your shipping policy?", h), inputs=[chatbot_ui], outputs=[chat_input, chatbot_ui])
        btn_faq2.click(fn=lambda h: chat_reply_handler("How do returns work?", h), inputs=[chatbot_ui], outputs=[chat_input, chatbot_ui])
        btn_faq3.click(fn=lambda h: chat_reply_handler("What currencies do you accept?", h), inputs=[chatbot_ui], outputs=[chat_input, chatbot_ui])
        btn_faq4.click(fn=lambda h: chat_reply_handler("How can I track my order?", h), inputs=[chatbot_ui], outputs=[chat_input, chatbot_ui])

        # Page Initializers
        demo.load(
            fn=update_book_detail,
            inputs=[selected_book_id, currency_toggle],
            outputs=[detail_cover_image, detail_title, detail_author_lang, detail_price, detail_stock, detail_desc, detail_notification]
        )

        demo.load(
            fn=render_cart_html,
            inputs=[cart_state, currency_toggle],
            outputs=[cart_view_html]
        )

        demo.load(
            fn=get_cart_status_text,
            inputs=[cart_state, currency_toggle],
            outputs=[cart_status_banner]
        )

    return demo

# -----------------------------------------------------------------------------
# TOP-LEVEL EXPORTS FOR DEPLOYMENT PLATFORMS
# (Hugging Face Spaces, Vercel, Render, AWS Lambda, WSGI/ASGI Servers)
# -----------------------------------------------------------------------------
from fastapi import FastAPI as _FastAPI

demo = create_bookverse_app()
_server = _FastAPI()
app = gr.mount_gradio_app(_server, demo, path="/", allowed_paths=["data/covers", "data"])
application = app
handler = app

if __name__ == "__main__":
    server_port = int(os.getenv("PORT", 7860))
    demo.launch(
        server_name="0.0.0.0",
        server_port=server_port,
        css=CUSTOM_CSS,
        theme=gr.themes.Soft(primary_hue="indigo"),
        allowed_paths=["data/covers", "data"],
        share=False
    )
