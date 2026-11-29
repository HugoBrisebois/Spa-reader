import io
import hashlib
import logging
import re
from pathlib import Path
import requests
from PIL import Image, ImageTk

logger = logging.getLogger(__name__)

class bookData:
    last_raw_image = None
    USER_AGENT = "Spa reader()"
    CACHE_DIR = Path("data/covers")

    @staticmethod
    def clean_book_title(raw_filename: str) -> str:
        # remove file extensions if present (e.g., .epub, .pdf)
        title = re.sub(r'\.(epub|pdf|mobi|txt)$', '', raw_filename, flags=re.IGNORECASE)
    
        # replace underscores and hyphens used as spaces with actual spaces
        title = title.replace('_', ' ')
    
        # strip out common junk suffixes like "Full book" & "Unabridged"
        title = re.sub(r'(?i)\b(full\s*book|unabridged|audiobook)\b', '', title)
    
        # remove leading numbers and separators typical of series (e.g., "4 - " or "2 -_ ")
        title = re.sub(r'^\d+\s*[-_]+\s*', '', title)
    
        # remove author names or publication years in parentheses or trailing dashes (e.g., " - Frank Herbert (1981)")
        title = re.sub(r'\s*-\s*[A-Z][a-z]+(\s+[A-Z][a-z]+)*\s*(\(\d{4}\))?', '', title)
        title = re.sub(r'\s*\(\d{4}\)', '', title)  # Remove stray years like (1981)
    
        # clean up extra whitespace
        return ' '.join(title.split()).strip()

    @staticmethod
    def _get_cache_path(book_title: str) -> Path:
        bookData.CACHE_DIR.mkdir(parents=True, exist_ok=True)
        slug = hashlib.sha256(book_title.lower().encode("utf-8")).hexdigest()[:16]
        return bookData.CACHE_DIR / f"{slug}.jpg"

    @staticmethod
    def getBookOLID(book_title: str) -> str | None:
        base_url = "https://openlibrary.org"
        headers = {
            "User-Agent": bookData.USER_AGENT
      }
        
        try:
            # Query Open Library with our cleaned title
            r = requests.get(f"{base_url}/search.json?q={book_title}", headers=headers, timeout=10)
            
            if r.status_code == 200:
                data = r.json()
                docs = data.get("docs", [])
                
                if docs:
                    first_book = docs[0]
                    
                    # Open Library provides a 'cover_i' (Cover ID) if available
                    cover_id = first_book.get("cover_i")
                    
                    if cover_id:
                        # Return the direct image URL (sizes can be 'S', 'M', 'L')
                        return f"https://covers.openlibrary.org/b/id/{cover_id}-L.jpg"
                    
                    # Fallback: check for ISBN if cover_i is missing
                    isbns = first_book.get("isbn", [])
                    if isbns:
                        return f"https://covers.openlibrary.org/b/isbn/{isbns[0]}-L.jpg"
                        
            print("No cover found for this title.")
            return None
            
        except requests.exceptions.RequestException as e:
            print(f"Network error fetching cover: {e}")
            return None

    @staticmethod
    def get_cover_for_title(book_title: str, width: int = 14, height: int = 210):
        # loads cover art from local disk cache first, falling back to Openlibrary
        if not book_title or book_title.lower() == "no book yet":
            bookData.last_raw_image = None
            return None

        cache_path = bookData._get_cache_path(book_title)

        # try local disk cache first
        if cache_path.is_file():
            try:
                pil_image = Image.open(cache_path).convert("RGB")
                bookData.last_raw_image = pil_image.copy()
                resized = pil_image = pil_image.copy()
                return ImageTk.PhotoImage(resized)
            except Exception as e:
                logger.warning("Corrupt cached cover at %s, re-downloading: %s", cache_path, e)


            # download from open library and save to disk cache
            url = bookData.getBookOLID(book_title)
            if not url:
                bookData.last_raw_image = None
                return None

            try:
                 response = requests.get(url, headers={"USER-AGENT": bookData.USER_AGENT}, timeout= 10)
                 if response.status_code == 200:
                     pil_image = Image.open(io.BytesIO(response.content)).convert("RGB")
                     pil_image.save(cache_path, format="JPEG", quality=90)
                     bookData.last_raw_image = pil_image.copy()
                     resized = pil_image.resize((width, height), Image.Resampling.LANCZOS)
                     return ImageTk.PhotoImage(resized)
            except Exception as e:
                logger.warning("Failed to download cover image: %s", e)

            bookData.last_raw_image = None
            return None