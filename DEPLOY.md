# راهنمای استقرار

## اجرای سریع با Docker

```bash
cp .env.example .env
docker compose up -d --build
```

## متغیرهای ضروری

- `BALE_TOKEN`: توکن ربات بله
- `CSV_PATHS`: مسیر فایل‌های دیتاست شعر، جداشده با کاما
- `FAAL_SQL_PATH`: مسیر dump فال حافظ
- `REQUIRED_CHANNEL_USERNAME`: کانال اجباری برای عضویت

## عملیات روزانه

```bash
docker compose logs -f shereno-bot
docker compose restart shereno-bot
docker compose down
```

## توسعه محلی

```bash
python -m venv .venv
source .venv/bin/activate
make install-dev
make test
python run.py
```
