<div dir="rtl" align="right">

> 🛡️ **`v1.5.26`** — نسخهٔ پایدار ITP-Migrator با نصب سریع از مخزن رسمی GitHub و لینک دسترسی عمومی
> ⚠️ پیش از هر مهاجرت یا Restore، از مقصد بکاپ کامل بگیرید. عملیات تغییردهنده تا زمان ساخت و تأیید بکاپ ایمنی مسدود می‌ماند.

<p align="center">
  <b>فارسی</b> · <a href="README.en.md">English</a> · <a href="README.ru.md">Русский</a>
</p>

</div>

<p align="center">
  <a href="https://github.com/durwinam/ITP-Migrator"><img src="https://img.shields.io/badge/GitHub-ITP--Migrator-181717?style=for-the-badge&logo=github" alt="GitHub"></a>
  <a href="https://t.me/idontproject"><img src="https://img.shields.io/badge/Telegram-idontproject-26A5E4?style=for-the-badge&logo=telegram" alt="Telegram"></a>
  <img src="https://img.shields.io/badge/Version-v1.5.26-16a34a?style=for-the-badge" alt="Version">
</p>

<div dir="rtl" align="center">

# 🛡️ ITP-Migrator

### ابزار مستقل مهاجرت و بازیابی برای IDONT-PANEL

</div>

<div dir="rtl" align="right">

---

## ✨ معرفی

**ITP-Migrator** یک ابزار مستقل برای مهاجرت اطلاعات پنل‌های پشتیبانی‌شده به IDONT-PANEL و بازیابی بکاپ‌های معتبر IDONT-PANEL است. این پروژه با رابط وب و Backend مبتنی بر FastAPI اجرا می‌شود و سرویس نصب آن از سرویس‌های Panel و Node مستقل است.

این پروژه برگرفته‌شده از **[PGClockMG](https://github.com/Mrclocks/PGClockMG)**، اثر **Mrclocks (Hamidreza Taghizadeh)** است. ساختار و بخش‌های اقتباس‌شده با حفظ انتساب اثر اصلی ارائه می‌شوند؛ توسعه و یکپارچه‌سازی اختصاصی ITP-Migrator توسط **Durwinam** انجام شده است. جزئیات حقوق و مجوز در فایل `LICENSE` آمده است.

## 📥 نصب سریع

برای نصب مستقیم روی سرور Ubuntu/Debian، دستور زیر را اجرا کنید. نصب‌کننده ابتدا از مخزن `durwinam/ITP-Migrator` فایل خود را می‌گیرد و سپس آرشیو کامل شاخهٔ `main` را با تشخیص خودکار نام پوشه استخراج می‌کند:

```bash
sudo bash -c "$(curl -fsSL 'https://raw.githubusercontent.com/durwinam/ITP-Migrator/main/install.sh?v='$(date +%s))"
```

> **نکته:** این دستور ابتدا `install.sh` را دریافت می‌کند؛ سپس خود نصب‌کننده کل آرشیو شاخهٔ `main` را دانلود کرده و از پوشهٔ کامل پروژه اجرا می‌شود. برای کارکرد دستور، سورس کامل نسخهٔ انتشار باید در شاخهٔ `main` مخزن قرار گرفته باشد.

### نصب از منوی تعاملی

```bash
sudo bash install.sh
```

### نصب یا به‌روزرسانی مستقیم

```bash
sudo bash install.sh update
```

### تعیین پورت دلخواه

```bash
sudo ITP_MIGRATOR_PORT=7010 bash install.sh update
```

### حذف فقط ITP-Migrator

```bash
sudo bash install.sh uninstall
```

---

## 🗂️ منوی نصب‌کننده

| گزینه | عملکرد |
|---|---|
| ۱ · Install / Update ITP-Migrator | نصب یا به‌روزرسانی ITP-Migrator |
| ۲ · Clean Install ITP-Migrator | نصب تمیز ITP-Migrator پس از آرشیو و تأیید داده‌های خودش |
| ۳ · Change web port | انتخاب پورت و راه‌اندازی مجدد |
| ۴ · Service status | مشاهده وضعیت سرویس |
| ۵ · View live logs | مشاهده زنده گزارش‌ها |
| ۶ · Uninstall ITP-Migrator | حذف برنامه ITP-Migrator با حفظ داده‌های پایدار |
| ۰ · Exit | خروج |

---

## 🧭 قابلیت‌ها

- ✅ مهاجرت بکاپ PasarGuard اصلی به مقصد IDONT-PANEL
- ✅ مهاجرت منابع پشتیبانی‌شدهٔ Marzban، ثنایی / 3x-ui و Hiddify
- ✅ Restore Center فقط برای بکاپ‌هایی که به‌عنوان بکاپ IDONT-PANEL شناسایی شوند
- ✅ جلوگیری از Restore مستقیم بکاپ PasarGuard اصلی؛ این بکاپ‌ها از مسیر Migration وارد می‌شوند
- ✅ تبدیل کامل بین تمام ۲۵ ترکیب مبدأ/مقصد از موتورهای پشتیبانی‌شدهٔ IDONT-PANEL: SQLite، MySQL، MariaDB، PostgreSQL و TimescaleDB؛ از جمله دیتابیس سروری به SQLite
- ✅ بررسی سلامت آرشیو و اعتبارسنجی دیتابیس پیش از اجرا
- ✅ ساخت و تأیید بکاپ ایمنی مقصد پیش از هر عملیات تغییردهنده
- ✅ توقف عملیات در صورت شکست بکاپ ایمنی یا کمبود فضای لازم
- ✅ تلاش برای Rollback خودکار در صورت شکست عملیات، با استفاده از بکاپ ایمنی تأییدشده
- ⚠️ Rollback خودکار تضمین بازیابی نیست؛ در صورت شکست آن، عملیات را متوقف کرده و بکاپ ایمنی و لاگ‌ها را برای بازیابی دستی نگه دارید
- ✅ نصب و سرویس مستقل؛ بدون حذف یا راه‌اندازی مجدد سرویس‌های Panel و Node

## 🔄 دامنهٔ مهاجرت Adapterها

| مبدأ | محدودهٔ انتقال |
|---|---|
| PasarGuard اصلی | داده‌ها و فایل‌های موجود در بکاپ، از جمله رکوردهای کاربران، مدیران، Nodeها، Inboundها، Hostها، گروه‌ها و اطلاعات همراه، مطابق ساختار آرشیو |
| Marzban | داده‌های پشتیبانی‌شده توسط Adapter با توجه به نوع دیتابیس و کیفیت بکاپ |
| ثنایی / 3x-ui | ساختارهای شناخته‌شدهٔ x-ui، سازگاری لینک‌های قدیمی و Redirect طبق گزینه‌های انتخابی |
| Hiddify | کاربران و حفظ لینک‌های قدیمی از طریق Redirect؛ انتقال کامل Inboundها، Proxyها و Adminها تضمین‌شده نیست |

**توجه درباره Nodeها:** رکوردها و تنظیمات Node در دیتابیس، در صورت وجود، منتقل می‌شوند؛ نرم‌افزار یا سرویس Node روی سرور راه دور به‌صورت خودکار نصب یا جایگزین نمی‌شود. Nodeها مستقل باقی می‌مانند.

---

## 📁 مسیرها و سرویس‌ها

| مورد | مسیر / مقدار |
|---|---|
| برنامه | `/opt/itp-migrator` |
| داده‌های پایدار | `/var/lib/itp-migrator` |
| منبع PasarGuard | `/opt/pasarguard` |
| مقصد IDONT-PANEL | `/opt/idontpanel` |
| داده‌های مقصد Pro | `/var/lib/idontpanel` |
| سرویس systemd | `itp-migrator` |
| پورت وب | تصادفی و آزاد در هر نصب/به‌روزرسانی؛ امکان تعیین دستی پورت وجود دارد |

## 🌐 دسترسی به وب‌پنل

پس از نصب موفق، نصب‌کننده آدرس دقیق را به شکل زیر نمایش می‌دهد:

```text
http://PUBLIC-IP:PORT/login
```

The installer prints only the login URL and does not expose the access token in terminal output. Enter the token from `/var/lib/itp-migrator/.access_token` on the login page; keep it private. The secret-path shortcut remains supported for compatibility, but avoid sharing or bookmarking token-bearing URLs.

- سرویس روی `0.0.0.0` گوش می‌دهد تا از شبکه قابل دسترسی باشد.
- پورت TCP انتخاب‌شده باید در فایروال سرور و Firewall/Security Group ارائه‌دهندهٔ VPS باز باشد.
- اگر تشخیص IP عمومی خودکار ممکن نبود، می‌توانید IP یا دامنهٔ عمومی را مشخص کنید:

```bash
sudo ITP_MIGRATOR_PUBLIC_HOST=YOUR_PUBLIC_IP bash install.sh update
```

- مسیر محرمانهٔ URL نقش کلید دسترسی را دارد؛ آن را مانند رمز عبور نگهداری کنید و در اختیار دیگران قرار ندهید.
- ارتباط پیش‌فرض HTTP است؛ برای استفاده از شبکهٔ عمومی، دسترسی را پشت HTTPS امن کنید یا از تونل امن استفاده کنید.

## 🛡️ ایمنی و محدودیت‌ها

- وضعیت لحظه‌ای Jobها و لاگ‌های آن‌ها فعلاً در حافظهٔ پردازش نگهداری می‌شود؛ پس از Restart سرویس، شناسهٔ Job قبلی ممکن است دیگر قابل Poll نباشد. فایل incomplete-job marker فقط هشدار عملیات ناتمام را حفظ می‌کند، نه تاریخچهٔ کامل Job. این محدودیت برای رفع کامل به ذخیره‌سازی پایدار Jobها نیاز دارد.

- PasarGuard اصلی به‌عنوان منبع، توسط نصب‌کنندهٔ ITP-Migrator حذف نمی‌شود.
- مقصد مهاجرت IDONT-PANEL است.
- بکاپ PasarGuard اصلی برای Restore مستقیم پذیرفته نمی‌شود و باید از Migration Center استفاده شود.
- تا زمانی که بکاپ ایمنی مقصد با موفقیت ساخته و تأیید نشود، عملیات تغییردهنده فعال نخواهد شد.
- محدودهٔ انتقال هر پنل تابع داده‌های موجود در بکاپ و قابلیت Adapter همان پنل است؛ اطلاعاتی که منبع ارائه نمی‌کند قابل بازیابی نیست.

## 🛠️ دستورات مدیریتی

```bash
# وضعیت سرویس
systemctl status itp-migrator

# گزارش زنده
journalctl -u itp-migrator -f

# مشاهده توکن دسترسی (محرمانه)
sudo cat /var/lib/itp-migrator/.access_token

# به‌روزرسانی از پوشهٔ Release استخراج‌شده
sudo bash install.sh update
```

---

## 🔗 پیوندها

- **مخزن ITP-Migrator:** [https://github.com/durwinam/ITP-Migrator](https://github.com/durwinam/ITP-Migrator)
- **کانال تلگرام:** [https://t.me/idontproject](https://t.me/idontproject)
- **پروژهٔ مرجع PGClockMG:** [github.com/Mrclocks/PGClockMG](https://github.com/Mrclocks/PGClockMG)

## 📄 اعتبار و مجوز

ITP-Migrator برگرفته از PGClockMG اثر Mrclocks است. حقوق و انتساب کد اصلی متعلق به صاحب اثر باقی می‌ماند. تغییرات و یکپارچه‌سازی اختصاصی ITP-Migrator با نام **Durwinam** مشخص شده‌اند. شرایط مجوز اصلی و هرگونه اجازهٔ لازم برای انتشار مشتقات در فایل `LICENSE` درج شده است.

**Copyright (c) 2026 Mrclocks — Original PGClockMG components**  
**Copyright (c) 2026 Durwinam — ITP-Migrator-specific modifications**

</div>
