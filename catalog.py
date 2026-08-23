"""
===============================================================================
BOOKVERSE CATALOG MODULE (International Book Inventory & Search Engine)
===============================================================================
This module manages catalog loading from `data/books.json`, filtering by language,
genre, and search terms, Base64 image encoding, and price currency conversions.
===============================================================================
"""

import json
import os
import base64

HERO_TAGLINES = [
    "🌍 Gateway to World Literature: Stories from 15+ Languages & 5 Continents",
    "📚 Discover Masterpieces by Global Nobel Laureates & Legendary Storytellers",
    "✨ Read Beyond Borders: Curated Classics in English, Spanish, Japanese, Hindi & More"
]

def get_image_base64(filepath: str) -> str:
    """
    Encodes a local image file into a Base64 Data URI for 100% fail-proof HTML rendering.
    
    Args:
        filepath (str): Local filesystem path to the image file (SVG, PNG, JPG).
        
    Returns:
        str: Base64 Data URI string, or empty string if file does not exist.
    """
    if not filepath:
        return ""
    # Normalize Windows backslashes
    clean_path = os.path.normpath(filepath)
    if not os.path.exists(clean_path):
        return ""
    try:
        with open(clean_path, "rb") as f:
            data = f.read()
        ext = os.path.splitext(clean_path)[1].lower().lstrip(".")
        mime_type = "image/svg+xml" if ext == "svg" else f"image/{ext}"
        return f"data:{mime_type};base64,{base64.b64encode(data).decode('utf-8')}"
    except Exception:
        return ""

def load_catalog() -> list[dict]:
    """
    Loads the global book catalog from `data/books.json`.
    
    Returns:
        list[dict]: List of book dictionaries containing title, author, language,
                   genre, price, description, and cover image paths.
    """
    data_path = os.path.join("data", "books.json")
    if os.path.exists(data_path):
        with open(data_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def get_unique_languages(books: list[dict]) -> list[str]:
    """
    Returns a sorted list of unique languages present in the catalog.
    
    Args:
        books (list[dict]): Catalog books list.
        
    Returns:
        list[str]: Sorted list of unique languages starting with 'All Languages'.
    """
    langs = sorted(list(set(b["language"] for b in books)))
    return ["All Languages"] + langs

def get_unique_genres(books: list[dict]) -> list[str]:
    """
    Returns a sorted list of unique literary genres present in the catalog.
    
    Args:
        books (list[dict]): Catalog books list.
        
    Returns:
        list[str]: Sorted list of unique genres starting with 'All Genres'.
    """
    genres = sorted(list(set(b["genre"] for b in books)))
    return ["All Genres"] + genres

def format_price(price_inr: float, price_usd: float, currency: str = "BOTH") -> str:
    """
    Formats price string according to selected currency preference.
    
    Args:
        price_inr (float): Price in Indian Rupees (₹).
        price_usd (float): Price in US Dollars ($).
        currency (str, optional): 'BOTH', 'INR', or 'USD'. Defaults to 'BOTH'.
        
    Returns:
        str: Formatted price string (e.g. '₹499.00 ($6.99 USD)').
    """
    if currency == "INR":
        return f"₹{price_inr:,.2f}"
    elif currency == "USD":
        return f"${price_usd:,.2f} USD"
    else:
        return f"₹{price_inr:,.2f} (${price_usd:,.2f} USD)"

def filter_books(search_query: str = "", selected_language: str = "All Languages", 
                 selected_genre: str = "All Genres") -> list[dict]:
    """
    Filters catalog books based on search term, language, and genre.
    
    Args:
        search_query (str, optional): Search keyword matching title, author, or description.
        selected_language (str, optional): Target language filter or 'All Languages'.
        selected_genre (str, optional): Target genre filter or 'All Genres'.
        
    Returns:
        list[dict]: Filtered list of matching book dictionaries.
    """
    books = load_catalog()
    filtered = []
    
    query = search_query.strip().lower() if search_query else ""
    
    for b in books:
        # Search match
        title_match = query in b["title"].lower()
        author_match = query in b["author"].lower()
        desc_match = query in b["description"].lower()
        matches_query = not query or (title_match or author_match or desc_match)

        # Language match
        matches_lang = (selected_language == "All Languages") or (b["language"] == selected_language)

        # Genre match
        matches_genre = (selected_genre == "All Genres") or (b["genre"] == selected_genre)

        if matches_query and matches_lang and matches_genre:
            filtered.append(b)
            
    return filtered

def get_book_by_id(book_id: str) -> dict | None:
    """
    Finds and returns a book dictionary by its unique ID.
    
    Args:
        book_id (str): Unique book identifier (e.g. 'bk_001').
        
    Returns:
        dict | None: Matching book dictionary or None if not found.
    """
    books = load_catalog()
    for b in books:
        if b["id"] == book_id:
            return b
    return None

def render_book_card_html(book: dict, currency: str = "BOTH") -> str:
    """
    Renders a modern enterprise SaaS HTML card for a book using Base64 Data URI.
    
    Args:
        book (dict): Book dictionary with metadata.
        currency (str, optional): Currency display mode. Defaults to 'BOTH'.
        
    Returns:
        str: Rendered HTML card snippet.
    """
    price_str = format_price(book['price_inr'], book['price_usd'], currency)
    thumb_path = book.get('thumbnail_url', book.get('cover_image_url', ''))
    b64_src = get_image_base64(thumb_path)
    
    html = f"""
    <div class="bv-saas-card">
        <div class="bv-card-media-wrapper">
            <img src="{b64_src}" alt="{book['title']}" class="bv-cover-img"/>
            <span class="bv-badge bv-badge-lang">{book['language']}</span>
        </div>
        <div class="bv-card-content">
            <div class="bv-card-meta-row">
                <span class="bv-badge bv-badge-genre">{book['genre']}</span>
                <span class="bv-stock-indicator">● {book['stock_qty']} in stock</span>
            </div>
            <h3 class="bv-card-title">{book['title']}</h3>
            <p class="bv-card-author">by {book['author']}</p>
            <p class="bv-card-desc">{book['description'][:95]}...</p>
            <div class="bv-card-price-row">
                <div class="bv-price-amount">{price_str}</div>
            </div>
        </div>
    </div>
    """
    return html
