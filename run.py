import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.config import Config
from src.bot import SheranoBot
from src.utils.logger import Logger


def main():
    logger = Logger.get_logger()
    
    try:
        Config.validate()  # ✅ اصلاح شد: اول validate
        logger.info("✅ تنظیمات با موفقیت بارگذاری شد")
        
        config = Config  # ✅ اصلاح شد: خود کلاس را پاس بده
        bot = SheranoBot(config=config)
        logger.info("🚀 بات در حال اجرا...")
        bot.run()
        
    except ValueError as e:
        logger.error(f"❌ خطا در تنظیمات: {e}")
        sys.exit(1)
    except FileNotFoundError as e:
        logger.error(f"❌ خطا در فایل‌ها: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ خطای غیرمنتظره: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
