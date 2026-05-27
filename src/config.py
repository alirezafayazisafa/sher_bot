import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

class Config:
    """تنظیمات برنامه"""
    
    BALE_TOKEN = os.getenv('BALE_TOKEN')
    TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')
    BASE_DIR = Path(__file__).parent.parent
    DEFAULT_CSV_PATHS = [
        str(BASE_DIR / 'data' / 'shereno.csv'),
        str(BASE_DIR / 'data' / 'poems.csv'),
        str(BASE_DIR / 'data' / 'train.csv'),
    ]
    FAAL_SQL_PATH = os.getenv('FAAL_SQL_PATH', str(BASE_DIR / 'data' / 'faals (1).sql'))
    _csv_paths_env = os.getenv('CSV_PATHS')
    _primary_csv_path = os.getenv('CSV_PATH', DEFAULT_CSV_PATHS[0])
    CSV_PATHS = [
        path.strip()
        for path in (_csv_paths_env or ','.join(dict.fromkeys([_primary_csv_path, *DEFAULT_CSV_PATHS[1:]]))).split(',')
        if path.strip()
    ]
    CSV_PATH = CSV_PATHS[0] if CSV_PATHS else ''
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    CACHE_TTL = int(os.getenv('CACHE_TTL', 3600))
    MAX_POEM_LENGTH = int(os.getenv('MAX_POEM_LENGTH', 700))
    MAX_SEARCH_RESULTS = int(os.getenv('MAX_SEARCH_RESULTS', 1000))
    REQUIRED_CHANNEL_USERNAME = os.getenv('REQUIRED_CHANNEL_USERNAME', '@berkeh_negar')
    REQUIRED_CHANNEL_URL = os.getenv('REQUIRED_CHANNEL_URL', 'http://ble.ir/berkeh_negar')
    REQUIRED_CHANNEL_LABEL = os.getenv('REQUIRED_CHANNEL_LABEL', 'عضویت در کانال')
    TELEGRAM_REQUIRED_CHANNEL_USERNAME = os.getenv(
        'TELEGRAM_REQUIRED_CHANNEL_USERNAME',
        REQUIRED_CHANNEL_USERNAME,
    )
    TELEGRAM_REQUIRED_CHANNEL_URL = os.getenv(
        'TELEGRAM_REQUIRED_CHANNEL_URL',
        REQUIRED_CHANNEL_URL,
    )
    ADMIN_USER_IDS = [
        user_id.strip()
        for user_id in os.getenv('ADMIN_USER_IDS', '').split(',')
        if user_id.strip()
    ]
    
    @classmethod
    def validate(cls):
        cls.validate_bale()
        return True

    @classmethod
    def validate_common(cls):
        if not cls.CSV_PATHS:
            raise ValueError("❌ هیچ مسیر CSV تنظیم نشده است")
        for csv_path in cls.CSV_PATHS:
            if not Path(csv_path).exists():
                raise FileNotFoundError(f"❌ فایل CSV یافت نشد: {csv_path}")
        if not Path(cls.FAAL_SQL_PATH).exists():
            raise FileNotFoundError(f"❌ فایل فال حافظ یافت نشد: {cls.FAAL_SQL_PATH}")
        if cls.CACHE_TTL <= 0:
            raise ValueError("❌ CACHE_TTL باید عددی بزرگ‌تر از صفر باشد")
        if cls.MAX_POEM_LENGTH <= 0:
            raise ValueError("❌ MAX_POEM_LENGTH باید عددی بزرگ‌تر از صفر باشد")
        if cls.MAX_SEARCH_RESULTS <= 0:
            raise ValueError("❌ MAX_SEARCH_RESULTS باید عددی بزرگ‌تر از صفر باشد")
        if cls.REQUIRED_CHANNEL_USERNAME and not cls.REQUIRED_CHANNEL_URL:
            raise ValueError("❌ REQUIRED_CHANNEL_URL برای عضویت اجباری تنظیم نشده است")
        return True

    @classmethod
    def validate_bale(cls):
        cls.validate_common()
        if not cls.BALE_TOKEN:
            raise ValueError("❌ BALE_TOKEN تنظیم نشده است")
        return True

    @classmethod
    def validate_telegram(cls):
        cls.validate_common()
        if not cls.TELEGRAM_TOKEN:
            raise ValueError("❌ TELEGRAM_TOKEN تنظیم نشده است")
        if cls.TELEGRAM_REQUIRED_CHANNEL_USERNAME and not cls.TELEGRAM_REQUIRED_CHANNEL_URL:
            raise ValueError("❌ TELEGRAM_REQUIRED_CHANNEL_URL برای عضویت اجباری تلگرام تنظیم نشده است")
        return True
