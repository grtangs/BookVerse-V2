# 📖 BookVerse OS — Global Literature Commerce & AI Intelligence Platform

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Gradio UI](https://img.shields.io/badge/UI-Gradio_5.0-orange.svg)](https://gradio.app/)
[![Database](https://img.shields.io/badge/database-SQLite3-lightgrey.svg)](https://www.sqlite.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

**BookVerse OS** is a full-stack, enterprise-grade e-commerce and AI-driven literature platform designed for global book discovery, dual-currency transactions (INR ₹ / USD $), role-based identity management, fulfillment logistics, and intelligent customer support.

---

## 🌟 Key Features

### 1. 📚 Curated Global Literature Catalog
- Curated collection of 15 international literary masterpieces across 7+ languages (English, Spanish, Japanese, Hindi, French, Russian, Arabic) and diverse genres (Classics, Magical Realism, Philosophy, Dystopian, Poetry).
- Dynamic search and multi-attribute filtering by title, author, language, and genre.
- High-resolution SVG/PNG book covers rendered with Base64 Data URIs for fast loading.

### 2. 💱 Dual Currency Financial Engine
- Live dual-currency pricing in both **Indian Rupees (INR ₹)** and **US Dollars ($ USD)**.
- Subtotal, 5% GST/Sales Tax calculation, and free international delivery above ₹999 / $12.00 USD.

### 3. 🔐 Role-Based Access Control (RBAC) & Authentication
- **Role-Gated Interface:** Dynamic UI adapting to **Admin (Maintainer)** vs **Customer** roles.
- **Cryptographic Security:** SHA-256 password hashing with unique random cryptographic salts stored in SQLite.
- **Registration Flow:** New customer registration with input validation (username, password length, email verification).
- **Default Account Types:**
  - **👑 Admin (Maintainer):** `<admin_username>` / `<admin_password>` (Full dashboard & system ledger access)
  - **👤 Customer Account:** `<customer_username>` / `<customer_password>` (Storefront, cart & support copilot access)

### 4. 📊 Executive Dashboard & Logistics (Admin Only)
- **Executive Analytics:** Gross Merchandise Value (GMV), total order volume, active catalog stock threshold alerts, and AI-driven literature demand velocity.
- **Orders & Shipping Status Tracker:** Real-time fulfillment ledger displaying customer details, item breakdowns, settled currency amounts, carrier information, and live tracking IDs.
- **Interactive Shipping Updater:** Fulfillment console for updating shipment status (`Processing` ➔ `Shipped` ➔ `In Transit` ➔ `Delivered`).
- **User Directory:** Telemetry showing total registered customer accounts and system maintainers.

### 5. 🛒 Cart, Checkout & Payment Simulation
- Real-time stock limit validation preventing backorders.
- Checkout form validation (Full Name, Address, and 10–15 digit Mobile number).
- Payment gateway simulator (200 OK vs Bank Decline) with hooks for Razorpay integration.
- Itemized post-payment invoice generation.

### 6. 🤖 Agentic AI Customer Support Copilot
- AI Support Assistant with tools for:
  - **Order & Shipping Lookup:** Secure identity-verified order and live shipment tracking queries.
  - **Catalog Search:** Real-time search by author, title, genre, and language.
  - **Policy FAQ Engine:** Instant policy answers on shipping rates, 30-day returns, accepted payment methods, and currencies.
  - **Human Escalation:** Automatic ticketing for complex inquiries logged to `escalations.log`.

---

## 👥 Role & Permissions Matrix

| Feature / View | 👑 Admin (Maintainer) | 👤 Customer | 🔒 Guest / Unauthenticated |
| :--- | :---: | :---: | :---: |
| **Browse & Filter Catalog** | ✅ | ✅ | ✅ |
| **Product Details View** | ✅ | ✅ | ✅ |
| **Add to Cart & Cart Review** | ✅ | ✅ | ✅ |
| **Checkout & Place Orders** | ✅ | ✅ | ⚠️ (Prompts login/details) |
| **Order Invoices & Confirmation** | ✅ | ✅ (Own active order) | ✅ (Active order) |
| **AI Support Copilot** | ✅ | ✅ (Can query shipping) | ✅ |
| **User Registration & Login** | ✅ | ✅ | ✅ |
| **📊 Executive Dashboard** | ✅ | 🚫 Hidden | 🚫 Hidden |
| **📦 Orders & Shipping Ledger** | ✅ | 🚫 Hidden | 🚫 Hidden |
| **👥 User Directory Ledger** | ✅ | 🚫 Hidden | 🚫 Hidden |
| **📜 SQLite DB Raw Dump** | ✅ | 🚫 Hidden | 🚫 Hidden |

---

## 📁 Project Architecture & File Structure

```text
BookVerse/
├── app.py                     # Main Gradio application, UI layouts, and reactive event bindings
├── catalog.py                 # Book inventory, filtering, Base64 image encoding, and pricing
├── cart.py                    # Cart state management, stock checking, and financial calculations
├── checkout.py                # Form validation, checkout summary cards, and itemized invoices
├── payment.py                 # Payment processing simulator and Razorpay integration hooks
├── database.py                # SQLite database management, user auth, and order persistence
├── orders_view.py             # SaaS table renderers for shipping status and user directory
├── chatbot.py                 # LangGraph / Groq AI agent with order lookup and FAQ tools
├── generate_covers_svg.py     # Script to generate SVG book cover artwork
├── orders.db                  # Local SQLite database storing orders and user credentials
├── requirements.txt           # Project Python dependencies
├── test_app_flow.py           # Comprehensive unit and integration test suite (10 test suites)
├── test_chatbot_graph.py      # Automated tests for chatbot tools and fallback handling
└── data/
    ├── books.json             # Seed inventory catalog (15 international titles)
    └── covers/                # High-resolution book cover assets
```

---

## 🚀 Getting Started

### 1. Prerequisites
- **Python 3.10+**
- **pip** package manager

### 2. Installation

Clone the repository and install dependencies:

```bash
# Clone the repository
git clone https://github.com/grtangs/BookVerse-V2.git
cd BookVerse-V2

# Create a virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

### 3. Environment Configuration

Create a `.env` file from the provided template:

```bash
cp .env.example .env
```

Add your optional API keys in `.env`:

```env
# Optional: Set Groq API Key for live LLM inference (app runs in fallback mode if not provided)
GROQ_API_KEY=gsk_your_groq_api_key_here

# Application Port
PORT=7860
```

### 4. Running the Application

Launch the local development server:

```bash
python app.py
```

The application will start at:
👉 **`http://localhost:7860`** (or `http://127.0.0.1:7860`)

---

## ☁️ Cloud Deployment (Vercel)

This application includes a built-in [`vercel.json`](file:///c:/Users/Anurag_Gupta/workspace/BookVerse/vercel.json) configuration for Vercel Python serverless deployment.

1. Push your repository to GitHub.
2. Import the project on [Vercel](https://vercel.com/new).
3. Vercel automatically detects the Python preset and deploys `app.py` via ASGI.

---

## 🧪 Automated Testing

BookVerse comes with automated test suites verifying all backend and UI logic:

### Run End-to-End System Tests
```bash
python test_app_flow.py
```
*Verifies database initialization, password hashing, admin and customer authentication, new user registration validation, catalog filtering, cart totals, checkout form validation, order persistence, shipping status updates, AI support responses, and Gradio Blocks graph compilation.*

### Run AI Support Agent Tests
```bash
python test_chatbot_graph.py
```
*Verifies chatbot order lookup with mobile identity verification, catalog search, policy FAQ answering, and human escalation ticketing.*

---

## 🔐 Sample Account Roles & Access Matrix

| Account Role | Sample Username | Sample Password | Target Role | Access Level |
| :--- | :--- | :--- | :--- | :--- |
| **Admin** | `<admin_username>` | `<admin_password>` | Maintainer | Full Access (Dashboard, Shipping, User Directory, DB Ledger) |
| **Customer** | `<customer_username>` | `<customer_password>` | Customer | Customer Storefront, Cart & Support AI Copilot |

---

## 📄 License
This project is open-source and available under the [MIT License](LICENSE).
