"""
اعتبارسنجی ورودی‌ها
SRP: فقط مسئول validation
"""
from typing import Optional


class InputValidator:
    """اعتبارسنجی ورودی کاربر"""
    
    @staticmethod
    def validate_search_query(query: str) -> tuple[bool, Optional[str]]:
        """
        اعتبارسنجی کوئری جستجو
        
        Returns:
            (is_valid, error_message)
        """
        if not query or not query.strip():
            return False, "❌ متن جستجو خالی است"
        
        if len(query) < 2:
            return False, "❌ حداقل 2 کاراکتر وارد کنید"
        
        if len(query) > 100:
            return False, "❌ حداکثر 100 کاراکتر مجاز است"
        
        return True, None
    
    @staticmethod
    def sanitize_text(text: str) -> str:
        """پاکسازی متن از کاراکترهای مخرب"""
        return text.strip().replace('\x00', '')
