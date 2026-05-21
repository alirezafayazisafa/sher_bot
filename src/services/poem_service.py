"""
لایه منطق کسب‌وکار
SRP: فقط مسئول business logic
DIP: وابسته به interface نه implementation
"""
from typing import List, Optional
from ..database.poem_repository import IPoemRepository
from ..database.models import Faal, Poem, PoetStats
from ..database.faal_repository import FaalRepository
from ..services.cache_service import CacheService
from ..utils.logger import Logger
from ..utils.validators import InputValidator
from ..utils.persian_text import normalize_persian


class PoemService:
    """سرویس مدیریت اشعار"""
    
    def __init__(
        self,
        repository: IPoemRepository,
        cache: CacheService,
        faal_repository: Optional[FaalRepository] = None,
        max_search_results: int = 1000,
        max_poem_length: int = 700
    ):
        self._repo = repository
        self._faal_repo = faal_repository
        self._cache = cache
        self._max_search_results = max_search_results
        self._max_length = max_poem_length
        self._logger = Logger()
        self._validator = InputValidator()
    
    def get_random_poem(self) -> Optional[Poem]:
        """دریافت شعر تصادفی"""
        poem = self._repo.get_random_poem()
        if poem:
            self._logger.info(f"شعر تصادفی: {poem.title}")
        return poem

    def get_random_faal(self) -> Optional[Faal]:
        """دریافت فال حافظ تصادفی"""
        if not self._faal_repo:
            self._logger.error("مخزن فال حافظ تنظیم نشده است")
            return None

        faal = self._faal_repo.get_random_faal()
        if faal:
            self._logger.info(f"فال حافظ تصادفی: {faal.id}")
        return faal

    def get_poem_by_id(self, poem_id: int) -> Optional[Poem]:
        """دریافت یک شعر مشخص برای callback دکمه‌ها"""
        poem = self._repo.get_poem_by_id(poem_id)
        if poem:
            self._logger.info(f"نمایش شعر انتخابی: {poem.title}")
        return poem

    def get_poems_by_ids(self, poem_ids: List[int]) -> List[Poem]:
        """دریافت چند شعر بر اساس شناسه برای نمایش علاقه‌مندی‌ها"""
        poems = []
        for poem_id in poem_ids:
            poem = self.get_poem_by_id(poem_id)
            if poem:
                poems.append(poem)
        return poems
    
    def search_poems(self, query: str) -> tuple[List[Poem], Optional[str]]:
        """
        جستجوی اشعار
        
        Returns:
            (poems, error_message)
        """
        # اعتبارسنجی
        is_valid, error = self._validator.validate_search_query(query)
        if not is_valid:
            return [], error
        
        # بررسی کش
        query_clean = normalize_persian(self._validator.sanitize_text(query))
        cache_key = f"search:{query_clean.lower()}"
        cached = self._cache.get(cache_key)
        if cached:
            self._logger.debug(f"نتیجه از کش: {query}")
            return cached, None
        
        # جستجوی جامع در نام شاعر، عنوان و متن شعر
        results = self._repo.search_poems(query_clean, limit=self._max_search_results)
        
        if not results:
            return [], f"❌ نتیجه‌ای برای '{query}' پیدا نشد"
        
        # ذخیره در کش
        self._cache.set(cache_key, results)
        self._logger.info(f"جستجو: {query} - {len(results)} نتیجه")
        
        return results, None

    def search_poem_text(self, query: str) -> tuple[List[Poem], Optional[str]]:
        """جستجو فقط در عنوان و متن شعر."""
        is_valid, error = self._validator.validate_search_query(query)
        if not is_valid:
            return [], error

        query_clean = normalize_persian(self._validator.sanitize_text(query))
        cache_key = f"search_poem_text:{query_clean.lower()}"
        cached = self._cache.get(cache_key)
        if cached:
            return cached, None

        results = self._repo.search_poem_text(query_clean, limit=self._max_search_results)
        if not results:
            return [], f"❌ شعری برای '{query}' پیدا نشد"

        self._cache.set(cache_key, results)
        self._logger.info(f"جستجوی شعر: {query} - {len(results)} نتیجه")
        return results, None

    def search_poets(self, query: str) -> tuple[List[str], Optional[str]]:
        """جستجو فقط در نام شاعران."""
        is_valid, error = self._validator.validate_search_query(query)
        if not is_valid:
            return [], error

        query_clean = normalize_persian(self._validator.sanitize_text(query))
        cache_key = f"search_poets:{query_clean.lower()}"
        cached = self._cache.get(cache_key)
        if cached:
            return cached, None

        results = self._repo.search_poets(query_clean, limit=self._max_search_results)
        if not results:
            return [], f"❌ شاعری برای '{query}' پیدا نشد"

        self._cache.set(cache_key, results)
        self._logger.info(f"جستجوی شاعر: {query} - {len(results)} نتیجه")
        return results, None
    
    def get_poets_list(self, page: int = 1, page_size: int = 30) -> List[str]:
        """لیست شاعران با صفحه‌بندی"""
        page = max(1, page)
        cache_key = f"poets:page_{page}:size_{page_size}"
        cached = self._cache.get(cache_key)
        
        if cached:
            return cached
        
        all_poets = self._repo.get_all_poets()
        start = (page - 1) * page_size
        end = start + page_size
        
        result = all_poets[start:end]
        self._cache.set(cache_key, result)
        
        return result

    def get_poets_count(self) -> int:
        """تعداد شاعران برای صفحه‌بندی UI."""
        return len(self._repo.get_all_poets())
    
    def get_poet_info(self, poet_name: str) -> Optional[PoetStats]:
        """اطلاعات یک شاعر"""
        cache_key = f"poet_stats:{poet_name.lower()}"
        cached = self._cache.get(cache_key)
        
        if cached:
            return cached
        
        stats = self._repo.get_poet_stats(poet_name)
        if stats:
            self._cache.set(cache_key, stats)
        
        return stats

    def get_books_by_poet(self, poet_name: str) -> List[str]:
        """کتاب‌های شاعر؛ اگر دیتاست کتاب نداشته باشد خالی برمی‌گردد."""
        cache_key = f"poet_books:{poet_name.lower()}"
        cached = self._cache.get(cache_key)
        if cached is not None:
            return cached

        books = self._repo.get_books_by_poet(poet_name)
        self._cache.set(cache_key, books)
        return books

    def get_poems_by_poet(self, poet_name: str) -> List[Poem]:
        """اشعار شاعر بدون فیلتر کتاب."""
        cache_key = f"poet_poems:{poet_name.lower()}"
        cached = self._cache.get(cache_key)
        if cached:
            return cached

        poems = self._repo.get_poems_by_poet_book(poet_name, "", limit=self._max_search_results)
        self._cache.set(cache_key, poems)
        return poems

    def get_poems_by_poet_book(self, poet_name: str, book: str) -> List[Poem]:
        """اشعار یک کتاب از شاعر."""
        cache_key = f"poet_book_poems:{poet_name.lower()}:{book.lower()}"
        cached = self._cache.get(cache_key)
        if cached:
            return cached

        poems = self._repo.get_poems_by_poet_book(poet_name, book, limit=self._max_search_results)
        self._cache.set(cache_key, poems)
        return poems
    
    def get_statistics(self) -> dict:
        """آمار کلی"""
        return {
            'total_poems': self._repo.get_total_count(),
            'total_poets': len(self._repo.get_all_poets()),
            'total_faals': self._faal_repo.get_total_count() if self._faal_repo else 0,
            'cache_stats': self._cache.get_stats()
        }
