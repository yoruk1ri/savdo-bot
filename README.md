# Savdo Bot — Minecraft Sborka Do'koni

Telegram boti orqali Minecraft **sborka / plugin / mod** larini to'qshash, narx belgilash,
to'lovni chek orqali tasdiqlash va faylni yuklab olish tizimi.

Python 3.10+ va [aiogram 3](https://docs.aiogram.dev/) asosida yozilgan, ma'lumotlar bazasi
sifatida **SQLite** ishlatiladi.

---

## Xususiyatlar

### Foydalanuvchi uchun

| Xususiyat | Tushuntirish |
|---|---|
| Kategoriyalar | Setuplar, Pluginlar, Modlar bo'yicha saralash |
| Ko'p rasm | Har bir mahsulot uchun bir nechta rasm, orasida almashtirish |
| Yoqdirish | Mahsulotni yoqtirish va keyinroq "Yoqdirganlar" ro'yxatidan topish |
| Sotib olish | Pullik mahsulotni chek rasmi orqali to'lash |
| Yuklab olish | Teksin yoki to'langan mahsulotni fayl sifatida olish |
| Majburiy obuna | Botdan foydalanishdan oldin kanal(lar)ga obuna bo'lish sharti |

### Admin uchun

| Xususiyat | Tushuntirish |
|---|---|
| Yangi qo'shish | Kategoriya, rasm(lar), nom, tavsif, narx va fayl kiritish |
| Tahrirlash | Nom, tavsif, rasm, narx yoki faylni alohida-alohida yangilash |
| Narxni o'zgartirish | Teksin / Pullik rejimida narxni tez o'zgartirish |
| O'chirish | Ixtiyoriy tasdiqlash bilan mahsulotni o'chirish |
| To'lovlarni boshqarish | Cheklarni tasdiqlash yoki rad etish, natijada foydalanuvchiga fayl yuborish |

---

## Texnologiyalar

- **Python 3.10+**
- **aiogram 3.10.0** — asinxron Telegram bot frameworki
- **SQLite3** — standart kutubxona, alohida o'rnatish shart emas
- **.env** — maxfiy sozlamalarni koddan tashqarida saqlash

---

## O'rnatish (qadamlar)

### 1. Repo ni yuklab olish

```bash
git clone https://github.com/YORUKE/SAVDO-BOT.git
cd SAVDO-BOT
```

### 2. Virtual muhit yaratish

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Kutubxonalarni o'rnatish

```bash
pip install -r requirements.txt
```

### 4. Sozlamalarni kiritish

`.env.example` faylni `.env` ga nusxalang:

**Windows (PowerShell):**

```powershell
Copy-Item .env.example .env
notepad .env
```

**Linux / macOS:**

```bash
cp .env.example .env
nano .env
```

`--` ichiga qiymatlarni yozing:

```env
BOT_TOKEN=123456789:AAxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
ADMIN_ID=123456789
REQUIRED_CHANNELS=@Yorukiriuz
```

| O'zgaruvchi | Tavsifi |
|---|---|
| `BOT_TOKEN` | [@BotFather](https://t.me/BotFather) dan olgan token |
| `ADMIN_ID` | Sizning Telegram raqamingiz (raqam ko'rinishida, `+` va bo'sh joysiz) |
| `REQUIRED_CHANNELS` | Majburiy obuna kanallari, vergul bilan ajratilgan. Bo'sh qoldirilsa tekshirilmaydi |

> `.env` fayli `.gitignore` da turadi — u hech qachon GitHub ga yukilmaydi.

### 5. Botni ishga tushirish

```bash
python main.py
```

Muvaffaqiyatli bo'lsa konsolda `Bot ishga tushdi...` chiqadi.

---

## BotFather orqali bot yaratish

Agar hali bot yaratmagan bo'lsangiz:

1. [@BotFather](https://t.me/BotFather) ni oching
2. `/newbot` buyrug'ini yuboring
3. Botga nom va username bering
4. Olingan token ni `.env` dagi `BOT_TOKEN` ga yozing
5. Botga **obuna** bo'ling va kanalga **admin** huquqini bering, aks holda obuna tekshiruvi ishlamaydi

---

## Loyiha tuzilmasi

```
SAVDO-BOT/
├── main.py                    # Bot ishga tushirish, router va middleware ulanishi
├── config.py                  # .env dan sozlamalarni o'qish
├── config.example.py          # Sozlamalar namunasi
├── database.py                # SQLite bilan ishlash (CRUD, to'lovlar)
├── keyboards.py               # Barcha klaviatura (reply va inline)
├── states.py                  # FSM holatlari
├── requirements.txt           # Bog'liqliklar
├── .env                       # Maxfiy sozlamalar (GitHub ga yukilmaydi)
├── .env.example               # .env namunasi
└── handlers/
    ├── __init__.py
    ├── user.py                # Foydalanuvchi buyruqlari
    ├── admin.py               # Admin paneli
    └── subscription.py        # Majburiy obuna tekshiruvi
```

---

## Ma'lumotlar bazasi

`database.py` fayli bot birinchi ishga tushganda quyidagi jadvallarni avtomatik yaratadi:

| Jadval | Vazifasi |
|---|---|
| `items` | Mahsulotlar (kategoriya, nom, tavsif, rasm, fayl, narx) |
| `likes` | Kim qaysi mahsulotni yoqtirgan |
| `purchases` | Kim qaysi mahsulotni sotib olgan |
| `payments` | Yuborilgan to'lov cheklari va ularning holati |

---

## Buyruqlar va tugmalar

### `/start`

Botni ishga tushiradi va asosiy menyuni ko'rsatadi.

### Asosiy menyu

| Tugma | Vazifasi |
|---|---|
| 🗂 Setuplar | Setuplar kategoriyasi |
| 🔌 Pluginlar | Pluginlar kategoriyasi |
| 📦 Modlar | Modlar kategoriyasi |
| ❤️ Yoqdirganlar | Yoqtirgan mahsulotlar ro'yxati |
| ⚙️ Admin panel | Faqat admin uchun |

### Mahsulot tugmalari

| Tugma | Vazifasi |
|---|---|
| ◀️ / ▶️ | Oldingi / keyingi mahsulot |
| 🤍 / ❤️ | Yoqtirish / yoqtirmaslik |
| 🖼 1/3 | Rasmlar orasida almashtirish |
| 📥 Yuklab olish | Faylni yuklab olish (tekin yoki to'langan) |
| 💰 Sotib olish | To'lovni boshlash |

---

## To'lov oqimi

1. Foydalanuvchi **💰 Sotib olish** tugmasini bosadi
2. Bot to'lov summasini aytadi va chek rasmini so'raydi
3. Foydalanuvchi chek rasmini yuboradi
4. Chek adminga yuboriladi (tasdiqlash / rad etish tugmalari bilan)
5. Admin tasdiqlasa — mahsulot **sotib olingan** deb belgilanadi va foydalanuvchiga xabar beriladi
6. Endi **📥 Yuklab olish** tugmasi faollashadi

---

## Majburiy obuna

`REQUIRED_CHANNELS` da ko'rsatilgan kanallarga obuna bo'lmagan foydalanuvchilar bot
imkoniyatlaridan foydalana olmaydi. Tekshiruv `SubscriptionMiddleware` orqali amalga
oshiriladi. Ro'yxat bo'sh bo'lsa tekshiruv umuman o'chadi.

---

## Xavfsizlik

- `.env` fayli `.gitignore` da — token hech qachon repo ga tushmaydi
- `config.py` faqat muhit o'zgaruvchilarini o'qiydi, ichida maxfiy qiymat yo'q
- Ma'lumotlar bazasi (`savdo.db`) ham `.gitignore` da
- **Token o'g'irlangan deb hisoblang** — [@BotFather](https://t.me/BotFather) da `/revoke` bilan
  bekor qiling va yangisini oling

---

## Lisenziya

MIT — batafsil uchun [LICENSE](LICENSE) faylini ko'ring.
