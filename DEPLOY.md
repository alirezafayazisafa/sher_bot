# راهنمای استقرار Docker

این پروژه آماده اجرای Docker است. کانتینر با `restart: unless-stopped` اجرا می‌شود؛ یعنی بعد از کرش برنامه یا ری‌استارت سرور دوباره بالا می‌آید، مگر اینکه خودتان متوقفش کنید.

> نکته امنیتی: رمز سرور، توکن بات و فایل `.env` را در چت یا Git نفرستید. این مقادیر را فقط مستقیم روی سرور وارد کنید.

## 1) آماده‌سازی سرور Ubuntu

روی سرور با SSH وارد شوید:

```bash
ssh USER@SERVER_IP
```

اگر Docker نصب نیست:

```bash
sudo apt update
sudo apt install -y ca-certificates curl gnupg git
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo systemctl enable --now docker
```

برای اجرای Docker بدون `sudo`:

```bash
sudo usermod -aG docker $USER
exit
```

بعد دوباره SSH بزنید.

## 2) انتقال پروژه به سرور

روش پیشنهادی با Git:

```bash
git clone YOUR_REPO_URL bale-bot-shereno
cd bale-bot-shereno
```

اگر ریپو خصوصی است یا هنوز push نشده، می‌توانید از سیستم خودتان آپلود کنید:

```bash
rsync -av --exclude .git --exclude .env ./ USER@SERVER_IP:~/bale-bot-shereno/
ssh USER@SERVER_IP
cd ~/bale-bot-shereno
```

## 3) ساخت فایل تنظیمات

فایل‌های دیتاست را جداگانه روی سرور داخل پوشه `data/` قرار دهید. این فایل‌ها به خاطر حجم و ماهیت runtime داخل Git نگهداری نمی‌شوند:

```text
data/shereno.csv
data/poems.csv
data/train.csv
data/faals (1).sql
```

روی سرور:

```bash
cp .env.example .env
nano .env
```

حداقل این‌ها را تنظیم کنید:

```env
BALE_TOKEN=توکن_بات_بله
TELEGRAM_TOKEN=توکن_بات_تلگرام_از_BotFather
CSV_PATHS=data/shereno.csv,data/poems.csv,data/train.csv
FAAL_SQL_PATH=data/faals (1).sql
LOG_LEVEL=INFO
REQUIRED_CHANNEL_USERNAME=@your_channel
REQUIRED_CHANNEL_URL=https://ble.ir/your_channel
TELEGRAM_REQUIRED_CHANNEL_USERNAME=@your_telegram_channel
TELEGRAM_REQUIRED_CHANNEL_URL=https://t.me/your_telegram_channel
ADMIN_USER_IDS=123456789
```

اگر نمی‌خواهید عضویت اجباری کانال فعال باشد، مقدار کانال‌ها را خالی بگذارید:

```env
REQUIRED_CHANNEL_USERNAME=
REQUIRED_CHANNEL_URL=
TELEGRAM_REQUIRED_CHANNEL_USERNAME=
TELEGRAM_REQUIRED_CHANNEL_URL=
```

## 4) اجرای بات

```bash
docker compose up -d --build
docker compose ps
docker compose logs -f shereno-bale-bot
docker compose logs -f shereno-telegram-bot
```

اگر وضعیت هر دو کانتینر `Up` یا `healthy` بود، بات‌های بله و تلگرام اجرا شده‌اند.

## 5) همیشه بالا ماندن

در `docker-compose.yml` این تنظیم فعال است:

```yaml
restart: unless-stopped
```

برای اطمینان از بالا آمدن Docker بعد از ری‌استارت سرور:

```bash
sudo systemctl is-enabled docker
sudo systemctl status docker
```

تست ری‌استارت:

```bash
sudo reboot
```

بعد از برگشت سرور:

```bash
cd ~/bale-bot-shereno
docker compose ps
```

## 6) دستورات روزمره

دیدن لاگ:

```bash
docker compose logs -f shereno-bale-bot
docker compose logs -f shereno-telegram-bot
```

ری‌استارت:

```bash
docker compose restart shereno-bale-bot
docker compose restart shereno-telegram-bot
```

آپدیت بعد از تغییر کد:

```bash
git pull
docker compose up -d --build
```

توقف:

```bash
docker compose down
```

اجرای تست داخل کانتینر:

```bash
docker compose run --rm shereno-bale-bot python -m pytest
```

## 7) عیب‌یابی سریع

- `BALE_TOKEN تنظیم نشده است`: فایل `.env` را کامل کنید.
- `TELEGRAM_TOKEN تنظیم نشده است`: توکن را از BotFather بگیرید و در `.env` بگذارید.
- `فایل CSV یافت نشد`: مسیرهای `CSV_PATHS` باید داخل پوشه `data` وجود داشته باشند.
- `فایل فال حافظ یافت نشد`: مقدار `FAAL_SQL_PATH` را با نام واقعی فایل داخل `data` یکی کنید.
- خطای عضویت کانال: ربات باید در کانال ادمین باشد و username کانال در `.env` درست باشد.
- پر شدن لاگ Docker: در Compose محدودیت لاگ `10m` و `3` فایل تنظیم شده است.
