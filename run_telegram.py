import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.config import Config
from src.telegram_bot import TelegramSheranoBot
from src.utils.logger import Logger


def main():
    logger = Logger.get_logger()

    try:
        Config.validate_telegram()
        logger.info("✅ تنظیمات تلگرام با موفقیت بارگذاری شد")

        bot = TelegramSheranoBot(config=Config)
        bot.run()

    except ValueError as e:
        logger.error(f"❌ خطا در تنظیمات تلگرام: {e}")
        sys.exit(1)
    except FileNotFoundError as e:
        logger.error(f"❌ خطا در فایل‌ها: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ خطای غیرمنتظره تلگرام: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
