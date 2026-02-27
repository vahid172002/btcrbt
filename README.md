# Telegram Crypto Sudden Price Alert Bot

ربات تلگرام برای مانیتور کردن ۱۰ ارز دیجیتال با بیشترین مارکت‌کپ (از CoinGecko) و ارسال هشدار در صورت تغییر ناگهانی قیمت داخل کانال تلگرام.

## قابلیت‌ها

- بررسی دوره‌ای قیمت ۱۰ ارز اول بر اساس مارکت کپ.
- تشخیص تغییر ناگهانی قیمت نسبت به چرخه قبلی (مثلاً ۳٪ یا بیشتر).
- ارسال نوتیفیکیشن در کانال تلگرام با جزئیات قیمت قبلی/جدید و درصد تغییر.
- تنظیمات کامل از طریق متغیرهای محیطی.

## پیش‌نیاز

- Python 3.10+
- یک Bot Token از `@BotFather`
- اضافه کردن ربات به کانال و دادن دسترسی ارسال پیام

## نصب

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## تنظیمات

فایل `.env.example` را کپی کنید:

```bash
cp .env.example .env
```

و مقادیر را تنظیم کنید:

- `TELEGRAM_BOT_TOKEN`: توکن ربات
- `TELEGRAM_CHAT_ID`: آیدی کانال (مثل `@channel_name`)
- `VS_CURRENCY`: ارز مرجع (پیش‌فرض `usd`)
- `CHECK_INTERVAL_SECONDS`: فاصله بررسی‌ها
- `SUDDEN_CHANGE_THRESHOLD_PERCENT`: آستانه درصد تغییر ناگهانی
- `REQUEST_TIMEOUT_SECONDS`: timeout درخواست‌ها
- `LOG_LEVEL`: سطح لاگ

> برای استفاده مستقیم از `.env` می‌توانید متغیرها را export کنید یا با ابزارهایی مثل `direnv` / `dotenv` بارگذاری کنید.

## اجرا

```bash
export TELEGRAM_BOT_TOKEN="..."
export TELEGRAM_CHAT_ID="@your_channel"
python price_alert_bot.py
```

## نکته مهم

این ربات تغییر ناگهانی را نسبت به آخرین نمونه‌برداری اندازه می‌گیرد (نه الزاماً نسبت به ۲۴ ساعت گذشته). اگر نرخ نوسان شدید باشد، ممکن است هشدارهای متوالی دریافت کنید.
