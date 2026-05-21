"""
مدل‌های داده
OCP: قابل گسترش بدون تغییر
"""
from dataclasses import dataclass
from typing import Optional
from ..utils.persian_text import format_poem_body, normalize_persian, rtl


@dataclass
class Poem:
    """مدل شعر"""
    
    poem_text: str
    poet: str
    title: str
    book: str
    id: Optional[int] = None
    
    def get_preview(self, max_length: int = 700) -> str:
        """پیش‌نمایش شعر بدون قطع کردن وسط کلمه."""
        if len(self.poem_text) <= max_length:
            return self.poem_text
        preview = self.poem_text[:max_length].rsplit(" ", 1)[0].rstrip()
        return f"{preview}…"
    
    def format_display(self, max_length: Optional[int] = None) -> str:
        """فرمت نمایش؛ اگر max_length ارسال نشود شعر کامل نمایش داده می‌شود."""
        title = normalize_persian(self.title) or "بدون عنوان"
        poet = normalize_persian(self.poet)
        book = normalize_persian(self.book)
        raw_body = self.get_preview(max_length) if max_length else self.poem_text
        poem_body = format_poem_body(raw_body)

        text = f"📖 {title}\n"
        text += f"✍️ {poet}\n"
        if book:
            text += f"📚 {book}\n"
        text += f"\n{poem_body.strip()}"
        return rtl(text)
    
    def __str__(self) -> str:
        return f"{self.title} - {self.poet}"


@dataclass
class PoetStats:
    """آمار شاعر"""
    
    name: str
    poem_count: int
    books: list[str]
    
    def format_display(self) -> str:
        """فرمت نمایش"""
        text = f"✍️ {normalize_persian(self.name)}\n"
        text += f"📊 تعداد اشعار: {self.poem_count}\n"
        if self.books:
            text += f"📚 منابع: {', '.join(self.books[:3])}"
        return rtl(text)


@dataclass
class Faal:
    """مدل فال حافظ"""

    poem_text: str
    interpretation: str
    id: Optional[int] = None

    def format_display(self) -> str:
        poem_body = format_poem_body(self.poem_text)
        interpretation = normalize_persian(self.interpretation)

        text = "🔮 فال حافظ\n"
        text += "✍️ حافظ شیرازی\n\n"
        text += f"📖 غزل:\n{poem_body.strip()}\n\n"
        text += f"🪄 تعبیر:\n{interpretation.strip()}"
        return rtl(text)
