import os
import json

def generate_svg_covers():
    os.makedirs("data/covers", exist_ok=True)
    with open("data/books.json", "r", encoding="utf-8") as f:
        books = json.load(f)

    palettes = {
        "Mystery": (("#1e1b4b", "#312e81"), "#a7f3d0"),
        "Magical Realism": (("#831843", "#9d174d"), "#fde68a"),
        "Romance": (("#991b1b", "#b91c1c"), "#fecaca"),
        "Poetry": (("#065f46", "#047857"), "#d1fae5"),
        "Classic Fiction": (("#78350f", "#92400e"), "#fef3c7"),
        "Philosophical": (("#1f2937", "#374151"), "#e0e7ff"),
        "Classics": (("#312e81", "#4338ca"), "#f5d0fe"),
        "Mythology": (("#581c87", "#6b21a8"), "#fde047"),
        "Historical Fiction": (("#7c2d12", "#9a3412"), "#ffedd5"),
        "Sci-Fi": (("#0f172a", "#1e293b"), "#38bdf8"),
        "Contemporary Fiction": (("#064e3b", "#065f46"), "#a7f3d0")
    }

    for book in books:
        genre = book.get("genre", "Classics")
        (bg1, bg2), accent = palettes.get(genre, (("#1e1b4b", "#312e81"), "#60a5fa"))
        
        title = book["title"]
        author = book["author"]
        lang = book["language"].upper()
        price_inr = book["price_inr"]
        price_usd = book["price_usd"]
        
        # Format title lines
        words = title.split()
        lines = []
        cur = ""
        for w in words:
            if len(cur + " " + w) > 16:
                lines.append(cur)
                cur = w
            else:
                cur = cur + " " + w if cur else w
        if cur:
            lines.append(cur)

        t_tspans = "".join([f'<tspan x="200" dy="32">{l}</tspan>' for l in lines])

        svg_content = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 600" width="100%" height="100%">
  <defs>
    <linearGradient id="bg_{book['id']}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{bg1}" />
      <stop offset="100%" stop-color="{bg2}" />
    </linearGradient>
    <filter id="shadow" x="-10%" y="-10%" width="120%" height="120%">
      <feDropShadow dx="0" dy="8" stdDeviation="6" flood-color="#000000" flood-opacity="0.5"/>
    </filter>
  </defs>

  <!-- Background -->
  <rect width="400" height="600" rx="12" fill="url(#bg_{book['id']})" />
  
  <!-- Outer Gold Border -->
  <rect x="16" y="16" width="368" height="568" rx="8" fill="none" stroke="{accent}" stroke-width="2" stroke-opacity="0.8"/>
  <rect x="22" y="22" width="356" height="556" rx="6" fill="none" stroke="#ffffff" stroke-width="1" stroke-opacity="0.2"/>

  <!-- Left Spine Detail -->
  <rect x="16" y="16" width="16" height="568" fill="{accent}" opacity="0.85"/>
  <line x1="32" y1="16" x2="32" y2="584" stroke="#000000" stroke-width="2" opacity="0.3"/>

  <!-- Header Badge -->
  <rect x="60" y="45" width="280" height="34" rx="17" fill="#000000" fill-opacity="0.4" stroke="{accent}" stroke-width="1"/>
  <text x="200" y="67" font-family="'Segoe UI', Roboto, sans-serif" font-size="13" font-weight="700" fill="{accent}" text-anchor="middle" letter-spacing="2">BOOKVERSE • {lang}</text>

  <!-- Decorative Book Icon / Emblem -->
  <circle cx="200" cy="180" r="45" fill="none" stroke="{accent}" stroke-width="2" stroke-dasharray="4,2"/>
  <text x="200" y="192" font-size="38" text-anchor="middle">📖</text>

  <!-- Book Title -->
  <text x="200" y="270" font-family="'Georgia', serif" font-size="24" font-weight="bold" fill="#ffffff" text-anchor="middle" filter="url(#shadow)">
    {t_tspans}
  </text>

  <!-- Author -->
  <text x="200" y="430" font-family="'Segoe UI', Roboto, sans-serif" font-size="16" font-style="italic" fill="{accent}" text-anchor="middle">by {author}</text>

  <!-- Genre Badge -->
  <rect x="120" y="465" width="160" height="26" rx="13" fill="{accent}" fill-opacity="0.2"/>
  <text x="200" y="482" font-family="'Segoe UI', Roboto, sans-serif" font-size="12" font-weight="600" fill="#ffffff" text-anchor="middle" letter-spacing="1">{genre.upper()}</text>

  <!-- Price Banner at Bottom -->
  <rect x="40" y="520" width="320" height="42" rx="8" fill="#000000" fill-opacity="0.6" stroke="{accent}" stroke-width="1"/>
  <text x="200" y="546" font-family="'Segoe UI', Roboto, sans-serif" font-size="16" font-weight="bold" fill="#ffffff" text-anchor="middle">₹{price_inr} <tspan fill="{accent}">|</tspan> ${price_usd} USD</text>
</svg>'''

        filename = os.path.basename(book["cover_image_url"]).replace(".png", ".svg")
        # Update book's cover_image_url in json if needed, or save both .png and .svg
        save_path = os.path.join("data/covers", filename)
        with open(save_path, "w", encoding="utf-8") as out:
            out.write(svg_content)
        print(f"Generated SVG cover: {save_path}")

    # Also update books.json to point to svg files
    for book in books:
        book["cover_image_url"] = book["cover_image_url"].replace(".png", ".svg")
    with open("data/books.json", "w", encoding="utf-8") as out:
        json.dump(books, out, indent=2)

if __name__ == "__main__":
    generate_svg_covers()
