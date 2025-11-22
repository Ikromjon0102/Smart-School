# 🏫 Smart School - Face ID Attendance System

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Django](https://img.shields.io/badge/Django-5.0-green)
![Hikvision](https://img.shields.io/badge/Hardware-Hikvision%20ISAPI-red)
![Bootstrap](https://img.shields.io/badge/Frontend-Bootstrap%205-purple)
![Status](https://img.shields.io/badge/Status-Production%20Ready-success)

**Smart School** — bu maktablar va o'quv markazlari uchun **Hikvision** yuzni tanish terminallari asosida ishlaydigan zamonaviy davomat tizimi. Tizim o'quvchilarning kelib-ketishini avtomatik qayd etadi, tahlil qiladi va ota-onalarga Telegram orqali xabar yuboradi.

---

## 📸 Skrinshotlar

_Loyiha interfeysidan namunalar (Screenshots papkasiga rasmlarni joylang):_

|                Dashboard                |                Davomat Jadvali                 |
| :-------------------------------------: | :--------------------------------------------: |
| ![Dashboard](config/screenshots/dashboard.png) | ![Attendance List](config/screenshots/attendance.png) |

|          Terminallar Sozlamasi          |                   Talaba Profili                    |
| :-------------------------------------: | :-------------------------------------------------: |
| ![Terminals](config/screenshots/terminals.png) | ![Student Profile](config/screenshots/student_profile.png) |

---

## 🚀 Asosiy Imkoniyatlar

### 🔹 1. To'liq Avtomatlashtirish

- **Real-time Sync:** Tizim har 2 daqiqada barcha terminallardan loglarni avtomatik yig'ib oladi (`APScheduler`).
- **Multi-Terminal:** Bir vaqtning o'zida bir nechta (Kirish, Chiqish, Oshxona) terminallar bilan parallel ishlaydi.
- **Firmware Agnostic:** Har xil proshivkadagi (Eski va Yangi) Hikvision qurilmalarini avtomatik taniydi va protokollarni o'zi tanlaydi.

### 🔹 2. Aqlli Logistika

- **First-In / Last-Out:** O'quvchi kun davomida bir necha marta kirib-chiqsa ham, tizim aniq "Birinchi Kelgan vaqti" va "Oxirgi Ketgan vaqti"ni hisoblaydi.
- **Auto-Compress:** Yuklangan rasmlar avtomatik siqiladi (Hikvision talabiga moslab 200KB dan kamaytiriladi va JPG formatga o'tkaziladi).

### 🔹 3. Xabarnoma va Hisobotlar

- **Telegram Bot:** Ota-onalarga farzandi maktabga kirganda va chiqqanda avtomatik xabar boradi (Qaysi terminaldan o'tgani va vaqti bilan).
- **Excel Export:** Oylik va kunlik hisobotlarni bir tugma bilan Excel (.xlsx) formatda yuklab olish (sarlavhalar va dizayn bilan).
- **Dashboard:** Sinflar reytingi (faollik foizi), davomat grafiklari va o'quvchi tarixi.

---

## 🛠 Texnologiyalar

- **Backend:** Django 5 (Python)
- **Hardware Integration:** `requests` (ISAPI Protocol, Digest Auth)
- **Automation:** `APScheduler` (Background Tasks)
- **Frontend:** Bootstrap 5, Chart.js, FontAwesome
- **Excel:** `openpyxl`
- **Bot:** `pyTelegramBotAPI`

---

## ⚙️ O'rnatish va Ishga tushirish

Loyihani kompyuteringizga o'rnatish uchun quyidagi qadamlarni bajaring:

### 1. Loyihani yuklab olish

```bash
git clone [https://github.com/username/smart-school.git](https://github.com/username/smart-school.git)
cd smart-school
```

### 2. Virtual muhitni sozlash

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Kutubxonalarni o'rnatish

```bash
pip install -r requirements.txt
```

### 4. Ma'lumotlar bazasini yaratish

```bash
python manage.py migrate
python manage.py createsuperuser # Admin (Superuser) yaratish
```

### 5. Ishga tushirish

```bash
python manage.py runserver
```

### 6. Admin paneli

```
http://localhost:8000/admin
```

---

## Hikvision Terminal Sozlamalari

Tizim to'g'ri ishlashi uchun terminalingizda quyidagi sozlamalar qilingan bo'lishi kerak:

1. **Network:** Terminal va Server bitta tarmoqda bo'lishi shart (yoki Static IP orqali port forwarding qilingan bo'lishi kerak).

2. **ISAPI / CGI:** Funksiya yoqilgan bo'lishi kerak.

3. **Authentication:** Digest/Basic (Dastur Digest Auth ishlatadi).

4. **Time Settings**: Terminal vaqti va Server vaqti bir xil bo'lishi (NTP yoqilgani ma'qul).

---

## 🤖 Telegram Botni Ulash

1. Telegramda `@BotFather` orqali yangi bot yarating.

2. Tokenni `utils/telegram_utils.py` fayliga yozing.

3. Botni ishga tushirish uchun alohida terminalda:

```bash
python manage.py run_bot
```

4. Ota-onalar uchun "Ulanish Kod" (Connect Code) admin paneldagi Ota-ona profilida generatsiya qilinadi.

---

## 📄 Muallif

[Ikromjon] - Full Stack Developer & System Integrator

Telegram: @Ergashev_Ikromjon

Email: ikromjon0102@gmail.com

---

💡 Eslatma: Ushbu loyiha real maktablarda sinovdan o'tgan va tijoriy maqsadlarda foydalanish uchun tayyor (SaaS Ready).
