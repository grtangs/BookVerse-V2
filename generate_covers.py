import os
import json
from PIL import Image, ImageDraw, ImageFont

def generate_book_covers():
    os.makedirs("data/covers", exist_ok=True)
    with open("data/books.json", "r", encoding="utf-8") as f:
        books = json.load(f)

    # Rich color palettes for genres
    palettes = {
        "Mystery": (("#1E1B4B", "#312E81"), "#A7F3D0", "🔍"),
        "Magical Realism": (("#831843", "#9D174D"), "#FDE68A", "✨"),
        "Romance": (("#991B1B", "#B91C1C"), "#FECACA", "🌹"),
        "Poetry": (("#065F46", "#047857"), "#D1FAE5", "📜"),
        "Classic Fiction": (("#78350F", "#92400E"), "#FEF3C7", "🌾"),
        "Philosophical": (("#1F2937", "#374151"), "#E0E7FF", "💡"),
        "Classics": (("#312E81", "#4338CA"), "#F5D0FE", "🏛️"),
        "Mythology": (("#581C87", "#6B21A8"), "#FDE047", "⚡"),
        "Historical Fiction": (("#7C2D12", "#9A3412"), "#FFEDD5", "🕌"),
        "Sci-Fi": (("#0F172A", "#1E293B"), "#38BDF8", "🚀"),
        "Contemporary Fiction": (("#064E3B", "#065F46"), "#A7F3D0", "🌿")
    }

    width, height = 450, 650

    for book in books:
        genre = book.get("genre", "Classics")
        (bg_start, bg_end), accent_color, icon = palettes.get(genre, (("#1E1B4B", "#312E81"), "#60A5FA", "📖"))
        
        def hex_to_rgb(hex_str):
            hex_str = hex_str.lstrip('#')
            return tuple(int(hex_str[i:i+2], 16) for i in (0, 2, 4))
        
        c1 = hex_to_rgb(bg_start)
        c2 = hex_to_rgb(bg_end)
        accent = hex_to_rgb(accent_color)
        
        img = Image.new("RGB", (width, height), c1)
        draw = ImageDraw.Draw(img)
        
        # Vertical gradient
        for y in range(height):
            r = int(c1[0] + (c2[0] - c1[0]) * (y / height))
            g = int(c1[1] + (c2[1] - c1[1]) * (y / height))
            b = int(c1[2] + (c2[2] - c1[2]) * (y / height))
            draw.line([(0, y), (width, y)], fill=(r, g, b))

        # Gold Outer Borders
        draw.rectangle([16, 16, width - 16, height - 16], outline=accent, width=3)
        draw.rectangle([24, 24, width - 24, height - 24], outline=(255, 255, 255, 60), width=1)
        
        # Spine detail on left
        draw.rectangle([16, 16, 32, height - 16], fill=accent)

        # Header Badge
        draw.rectangle([65, 45, width - 65, 82], fill=(0, 0, 0, 140), outline=accent, width=1)
        lang = book["language"].upper()
        draw.text((width // 2, 63), f"BOOKVERSE • {lang}", fill=accent, anchor="mm")

        # Book Title (wrapped)
        title = book["title"]
        words = title.split()
        lines = []
        cur_line = ""
        for w in words:
            if len(cur_line + " " + w) > 16:
                lines.append(cur_line)
                cur_line = w
            else:
                cur_line += " " + w if cur_line else w
        if cur_line:
            lines.append(cur_line)

        # Center Decorative Frame
        draw.ellipse([width//2 - 45, height//2 - 95, width//2 + 45, height//2 - 5], outline=accent, width=3)
        draw.text((width // 2, height//2 - 50), "📖", fill=(255, 255, 255), anchor="mm")

        title_y = height // 2 + 35
        for line in lines:
            draw.text((width // 2, title_y), line, fill=(255, 255, 255), anchor="mm")
            title_y += 32

        # Author & Genre
        draw.text((width // 2, title_y + 25), f"by {book['author']}", fill=accent, anchor="mm")
        
        # Genre Badge
        draw.rectangle([120, title_y + 55, width - 120, title_y + 85], fill=(0, 0, 0, 150), outline=accent, width=1)
        draw.text((width // 2, title_y + 70), genre.upper(), fill=(255, 255, 255), anchor="mm")

        # Price Banner at Bottom
        draw.rectangle([40, height - 85, width - 40, height - 45], fill=(0, 0, 0, 180), outline=accent, width=1)
        price_str = f"₹{book['price_inr']}  |  ${book['price_usd']:.2f} USD"
        draw.text((width // 2, height - 65), price_str, fill=(255, 255, 255), anchor="mm")

        # Save Cover PNG
        base_name = book["id"]
        cover_filename = f"{base_name}_cover.png"
        thumb_filename = f"{base_name}_thumb.png"
        
        cover_path = os.path.join("data/covers", cover_filename)
        thumb_path = os.path.join("data/covers", thumb_filename)
        
        img.save(cover_path, "PNG")
        
        # Generate Thumbnail PNG (200x300)
        thumb_img = img.resize((200, 300), Image.Resampling.LANCZOS)
        thumb_img.save(thumb_path, "PNG")

        # Update book record
        book["cover_image_url"] = cover_path
        book["thumbnail_url"] = thumb_path
        print(f"Generated cover: {cover_path} and thumbnail: {thumb_path}")

    # Save updated books.json
    with open("data/books.json", "w", encoding="utf-8") as out:
        json.dump(books, out, indent=2)

if __name__ == "__main__":
    generate_book_covers()
