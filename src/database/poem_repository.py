"""
لایه دسترسی به داده
SRP: فقط مسئول CRUD عملیات
ISP: Interface Segregation
"""
from abc import ABC, abstractmethod
from pathlib import Path
import re
from typing import List, Optional, Sequence
import pandas as pd
from ..utils.logger import Logger
from ..utils.persian_text import normalize_persian
from .models import Poem, PoetStats


class IPoemRepository(ABC):
    """Interface برای Repository - ISP"""
    
    @abstractmethod
    def get_random_poem(self) -> Optional[Poem]:
        pass

    @abstractmethod
    def get_poem_by_id(self, poem_id: int) -> Optional[Poem]:
        pass
    
    @abstractmethod
    def search_by_poet(self, poet_name: str, limit: int) -> List[Poem]:
        pass

    @abstractmethod
    def search_poems(self, query: str, limit: int) -> List[Poem]:
        pass

    @abstractmethod
    def search_poem_text(self, query: str, limit: int) -> List[Poem]:
        pass

    @abstractmethod
    def search_poets(self, query: str, limit: int) -> List[str]:
        pass

    @abstractmethod
    def get_books_by_poet(self, poet_name: str) -> List[str]:
        pass

    @abstractmethod
    def get_poems_by_poet_book(self, poet_name: str, book: str, limit: int) -> List[Poem]:
        pass
    
    @abstractmethod
    def get_all_poets(self) -> List[str]:
        pass
    
    @abstractmethod
    def get_poet_stats(self, poet_name: str) -> Optional[PoetStats]:
        pass
    
    @abstractmethod
    def get_total_count(self) -> int:
        pass


class PoemRepository(IPoemRepository):
    """پیاده‌سازی Repository با Pandas و پشتیبانی از چند CSV"""
    
    def __init__(self, csv_path: str | Sequence[str]):
        self.logger = Logger()
        self._df: Optional[pd.DataFrame] = None
        self._csv_paths = self._normalize_paths(csv_path)
        self._load_data()

    @staticmethod
    def _normalize_paths(csv_path: str | Sequence[str]) -> list[str]:
        if isinstance(csv_path, (list, tuple, set)):
            return [str(path) for path in csv_path if str(path).strip()]
        return [path.strip() for path in str(csv_path).split(",") if path.strip()]
    
    def _load_data(self) -> None:
        """بارگذاری و یکسان‌سازی داده‌ها از CSVهای مختلف."""
        try:
            frames = [self._read_csv(path) for path in self._csv_paths]
            frames = [frame for frame in frames if not frame.empty]
            if not frames:
                raise ValueError("هیچ شعر قابل بارگذاری در فایل‌های CSV پیدا نشد")

            self._df = pd.concat(frames, ignore_index=True)
            self._df = self._df.fillna('')
            self._df = self._df.drop_duplicates(subset=['Poet', 'Poem'], keep='first')
            self._df = self._df.reset_index(drop=True)
            self._df['id'] = range(len(self._df))
            self._df['_PoetNormalized'] = self._df['Poet'].astype(str).map(normalize_persian)
            self._df['_TitleNormalized'] = self._df['Title'].astype(str).map(normalize_persian)
            self._df['_PoemNormalized'] = self._df['Poem'].astype(str).map(normalize_persian)
            self.logger.info(f"✅ {len(self._df)} شعر از {len(frames)} فایل CSV بارگذاری شد")
        except Exception as e:
            self.logger.error(f"❌ خطا در بارگذاری CSV: {e}", exc_info=True)
            raise

    def _read_csv(self, csv_path: str) -> pd.DataFrame:
        """خواندن هر CSV و تبدیل آن به شمای واحد Poem/Poet/Title/Book."""
        path = Path(csv_path)
        if not path.exists():
            raise FileNotFoundError(f"فایل CSV یافت نشد: {csv_path}")

        df = pd.read_csv(path).fillna('')
        if {'Poem', 'Poet', 'Title', 'Book'}.issubset(df.columns):
            unified = df[['Poem', 'Poet', 'Title', 'Book']].copy()
        elif {'poet', 'text', 'poem', 'cat'}.issubset(df.columns):
            unified = pd.DataFrame(
                {
                    'Poem': df['text'].astype(str),
                    'Poet': df['poet'].astype(str),
                    'Title': df['poem'].astype(str),
                    'Book': df['cat'].astype(str),
                }
            )
        elif {'poet', 'text'}.issubset(df.columns):
            unified = pd.DataFrame(
                {
                    'Poem': df['text'].astype(str),
                    'Poet': df['poet'].astype(str),
                    'Title': df['text'].astype(str).map(self._make_title_from_text),
                    'Book': df['file'].astype(str) if 'file' in df.columns else path.name,
                }
            )
        else:
            raise ValueError(
                f"فرمت CSV پشتیبانی نمی‌شود: {csv_path}. "
                "ستون‌های مورد انتظار: Poem/Poet/Title/Book یا poet/text/file یا poem/poet/cat/text"
            )

        unified = unified.fillna('').astype(str)
        unified['Book'] = unified['Book'].map(self._clean_book)
        unified = unified[
            unified['Poem'].str.strip().ne('') & unified['Poet'].str.strip().ne('')
        ]
        return unified

    @staticmethod
    def _clean_book(book: str) -> str:
        """Hide placeholder source names like unknown_12.txt from users."""
        cleaned = str(book).strip()
        if re.fullmatch(r"unknown(?:_\d+)?(?:\.txt)?", cleaned, flags=re.IGNORECASE):
            return ""
        return cleaned

    @staticmethod
    def _make_title_from_text(text: str, max_words: int = 8) -> str:
        """برای poems.csv که عنوان ندارد، ابتدای شعر به‌عنوان عنوان نمایشی استفاده می‌شود."""
        first_line = next((line.strip() for line in str(text).splitlines() if line.strip()), '')
        words = first_line.split()
        title = " ".join(words[:max_words])
        if len(words) > max_words:
            title += "…"
        return title or "بدون عنوان"
    
    def _row_to_poem(self, row: pd.Series) -> Poem:
        """تبدیل ردیف DataFrame به Poem - DRY"""
        return Poem(
            id=int(row.get('id', 0)),
            poem_text=str(row.get('Poem', '')),
            poet=str(row.get('Poet', '')),
            title=str(row.get('Title', '')),
            book=str(row.get('Book', ''))
        )
    
    def get_random_poem(self) -> Optional[Poem]:
        """دریافت شعر تصادفی"""
        try:
            row = self._df.sample(1).iloc[0]
            return self._row_to_poem(row)
        except Exception as e:
            self.logger.error(f"خطا در دریافت شعر تصادفی: {e}")
            return None

    def get_poem_by_id(self, poem_id: int) -> Optional[Poem]:
        """دریافت شعر با شناسه داخلی"""
        try:
            results = self._df[self._df['id'] == poem_id]
            if results.empty:
                return None
            return self._row_to_poem(results.iloc[0])
        except Exception as e:
            self.logger.error(f"خطا در دریافت شعر با شناسه {poem_id}: {e}")
            return None
    
    def search_by_poet(self, poet_name: str, limit: int = 50) -> List[Poem]:
        """جستجو بر اساس نام شاعر"""
        try:
            results = self._df[
                self._df['_PoetNormalized'].str.contains(normalize_persian(poet_name), case=False, na=False, regex=False)
            ].head(limit)
            
            return [self._row_to_poem(row) for _, row in results.iterrows()]
        except Exception as e:
            self.logger.error(f"خطا در جستجو: {e}")
            return []

    def search_poems(self, query: str, limit: int = 50) -> List[Poem]:
        """جستجو در شاعر، عنوان و متن شعر با اولویت شاعر و عنوان."""
        try:
            normalized_query = normalize_persian(query)
            exact_poet = self._df['_PoetNormalized'].eq(normalized_query)
            partial_poet = self._df['_PoetNormalized'].str.contains(
                normalized_query, case=False, na=False, regex=False
            )
            title = self._df['_TitleNormalized'].str.contains(
                normalized_query, case=False, na=False, regex=False
            )
            poem_text = self._df['_PoemNormalized'].str.contains(
                normalized_query, case=False, na=False, regex=False
            )

            # ترتیب نتایج: شاعر دقیق، شاعر مشابه، عنوان، سپس متن شعر.
            results = pd.concat(
                [
                    self._df[exact_poet],
                    self._df[partial_poet & ~exact_poet],
                    self._df[title & ~partial_poet],
                    self._df[poem_text & ~partial_poet & ~title],
                ]
            ).drop_duplicates(subset=['id']).head(limit)

            return [self._row_to_poem(row) for _, row in results.iterrows()]
        except Exception as e:
            self.logger.error(f"خطا در جستجوی جامع: {e}")
            return []

    def search_poem_text(self, query: str, limit: int = 50) -> List[Poem]:
        """جستجو فقط در عنوان و متن شعر؛ نام شاعر وارد امتیازدهی نمی‌شود."""
        try:
            normalized_query = normalize_persian(query)
            title = self._df['_TitleNormalized'].str.contains(
                normalized_query, case=False, na=False, regex=False
            )
            poem_text = self._df['_PoemNormalized'].str.contains(
                normalized_query, case=False, na=False, regex=False
            )

            results = pd.concat(
                [
                    self._df[title],
                    self._df[poem_text & ~title],
                ]
            ).drop_duplicates(subset=['id']).head(limit)

            return [self._row_to_poem(row) for _, row in results.iterrows()]
        except Exception as e:
            self.logger.error(f"خطا در جستجوی متن شعر: {e}")
            return []

    def search_poets(self, query: str, limit: int = 50) -> List[str]:
        """جستجو فقط در نام شاعران."""
        try:
            normalized_query = normalize_persian(query)
            poets = self._df[
                self._df['_PoetNormalized'].str.contains(
                    normalized_query, case=False, na=False, regex=False
                )
            ]['Poet'].drop_duplicates().head(limit).tolist()
            return [poet for poet in poets if poet]
        except Exception as e:
            self.logger.error(f"خطا در جستجوی شاعر: {e}")
            return []

    def _poet_mask(self, poet_name: str):
        normalized_poet = normalize_persian(poet_name)
        return self._df['_PoetNormalized'].eq(normalized_poet)

    def get_books_by_poet(self, poet_name: str) -> List[str]:
        """کتاب‌های مشخص‌شده برای یک شاعر."""
        try:
            poet_poems = self._df[self._poet_mask(poet_name)]
            if poet_poems.empty:
                poet_poems = self._df[
                    self._df['_PoetNormalized'].str.contains(
                        normalize_persian(poet_name), case=False, na=False, regex=False
                    )
                ]
            books = poet_poems['Book'].dropna().astype(str).str.strip().drop_duplicates().tolist()
            return [book for book in books if book]
        except Exception as e:
            self.logger.error(f"خطا در دریافت کتاب‌های شاعر: {e}")
            return []

    def get_poems_by_poet_book(self, poet_name: str, book: str, limit: int = 1000) -> List[Poem]:
        """اشعار یک شاعر، با امکان فیلتر کتاب."""
        try:
            poet_poems = self._df[self._poet_mask(poet_name)]
            if poet_poems.empty:
                poet_poems = self._df[
                    self._df['_PoetNormalized'].str.contains(
                        normalize_persian(poet_name), case=False, na=False, regex=False
                    )
                ]
            if book:
                poet_poems = poet_poems[
                    poet_poems['Book'].astype(str).map(normalize_persian).eq(normalize_persian(book))
                ]
            return [self._row_to_poem(row) for _, row in poet_poems.head(limit).iterrows()]
        except Exception as e:
            self.logger.error(f"خطا در دریافت اشعار شاعر/کتاب: {e}")
            return []
    
    def search_by_title(self, title: str, limit: int = 50) -> List[Poem]:
        """جستجو بر اساس عنوان"""
        try:
            results = self._df[
                self._df['_TitleNormalized'].str.contains(normalize_persian(title), case=False, na=False, regex=False)
            ].head(limit)
            
            return [self._row_to_poem(row) for _, row in results.iterrows()]
        except Exception as e:
            self.logger.error(f"خطا در جستجو: {e}")
            return []
    
    def get_all_poets(self) -> List[str]:
        """دریافت لیست تمام شاعران"""
        try:
            poets = sorted(self._df['Poet'].unique())
            return [p for p in poets if p]
        except Exception as e:
            self.logger.error(f"خطا در دریافت شاعران: {e}")
            return []
    
    def get_poet_stats(self, poet_name: str) -> Optional[PoetStats]:
        """آمار یک شاعر"""
        try:
            poet_poems = self._df[
                self._df['_PoetNormalized'].str.contains(normalize_persian(poet_name), case=False, na=False, regex=False)
            ]
            
            if poet_poems.empty:
                return None
            
            return PoetStats(
                name=poet_poems.iloc[0]['Poet'],
                poem_count=len(poet_poems),
                books=[book for book in poet_poems['Book'].unique().tolist() if book]
            )
        except Exception as e:
            self.logger.error(f"خطا در دریافت آمار: {e}")
            return None
    
    def get_total_count(self) -> int:
        """تعداد کل اشعار"""
        return len(self._df) if self._df is not None else 0
