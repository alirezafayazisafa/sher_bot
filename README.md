# ربات اشعار بله Shereno

ربات حرفه‌ای بله برای جستجو، نمایش و مدیریت شعر فارسی با معماری لایه‌ای، تست، Docker و Git آماده توسعه.

## قابلیت‌ها

- شعر تصادفی، جستجوی شعر و جستجوی شاعر
- فهرست شاعران، کتاب‌های شاعر و صفحه‌بندی نتایج
- فال حافظ از dump محلی SQL
- علاقه‌مندی‌ها، آمار دیتابیس و پیام همگانی ادمین
- کش TTL برای پاسخ‌های پرتکرار

## معماری

- `src/database`: مدل‌ها و Repositoryهای داده
- `src/services`: منطق کسب‌وکار و Cache
- `src/handlers`: هندلرهای پیام و callback
- `src/ui`: پیام‌ها، کیبوردها و callback data
- `src/utils`: لاگ، اعتبارسنجی و ابزارهای متن فارسی

## راه‌اندازی محلی

```bash
python -m venv .venv
source .venv/bin/activate
make install-dev
cp .env.example .env
python run.py
```

## اجرای Docker

```bash
cp .env.example .env
docker compose up -d --build
docker compose logs -f shereno-bot
```

## کیفیت کد

```bash
make test
make lint
make format
```

## متغیرهای محیطی

| نام | توضیح |
| --- | --- |
| `BALE_TOKEN` | توکن ربات بله |
| `CSV_PATHS` | مسیر CSVها با جداکننده کاما |
| `FAAL_SQL_PATH` | مسیر فایل SQL فال حافظ |
| `CACHE_TTL` | زمان اعتبار کش بر حسب ثانیه |
| `MAX_SEARCH_RESULTS` | سقف نتایج جستجو |
| `REQUIRED_CHANNEL_USERNAME` | کانال اجباری برای استفاده |
| `ADMIN_USER_IDS` | شناسه ادمین‌ها برای broadcast |

## Git Workflow پیشنهادی

```bash
git status
git add .
git commit -m "chore: bootstrap production-ready bot project"
```
