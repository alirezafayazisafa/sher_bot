"""
ماژول مدیریت لاگ‌ها با الگوی Singleton
"""
import logging
import sys
from typing import Optional


class Logger:
    """کلاس Singleton برای مدیریت لاگ‌ها"""
    
    _instance: Optional[logging.Logger] = None
    _initialized: bool = False
    
    @classmethod
    def get_logger(cls, name: str = "SheranoBot") -> logging.Logger:
        """
        دریافت instance لاگر (Singleton Pattern)
        
        Args:
            name: نام لاگر
            
        Returns:
            logging.Logger: instance لاگر
        """
        if cls._instance is None or not cls._initialized:
            cls._instance = logging.getLogger(name)
            cls._instance.setLevel(logging.INFO)
            
            # حذف handlerهای قبلی
            cls._instance.handlers.clear()
            
            # تنظیم handler برای console
            handler = logging.StreamHandler(sys.stdout)
            handler.setLevel(logging.INFO)
            
            # فرمت لاگ
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            handler.setFormatter(formatter)
            
            cls._instance.addHandler(handler)
            cls._initialized = True
        
        return cls._instance

    def __getattr__(self, attr: str):
        """Delegate Logger() calls to the shared logging.Logger instance."""
        return getattr(self.get_logger(), attr)
