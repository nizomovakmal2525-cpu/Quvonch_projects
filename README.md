# Quvonch_projects
[Video kutubxonasi va YouTube matnlari](https://nizomovakmal2525-cpu.github.io/Quvonch_projects/library/)

[2D animatsiya generatori](animation/README.md) · [Tayyor rolik](https://nizomovakmal2525-cpu.github.io/Quvonch_projects/tezlik.mp4)
[50 ta yangi What If roligi va YouTube matnlari](https://nizomovakmal2525-cpu.github.io/Quvonch_projects/Quvonch-50.html) · [CSV jadval](docs/Quvonch-50-YouTube.csv)

## Quvonch Studio

O‘zbekcha shaxsiy veb-studiya va Telegram bot. Videodan YouTube Shorts, TikTok va Instagram Reels uchun 720×1280 MP4 yarating. Platforma fayl nomini belgilaydi. Har uchalasida bir xil 9:16 format ishlatiladi. Ijtimoiy tarmoqqa joylash qo‘lda bajariladi.

### Ishga tushirish

Python 3.12, FFmpeg (libass, libx264), ffprobe va DejaVu Sans kerak. Linux yoki macOS terminalida repozitoriy ildizidan bajaring.

```bash
cd shorts
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-studio.txt
python app.py
```

Brauzerda `http://127.0.0.1:5050` manzilini oching. Faqat shaxsiy kompyuterda ishonchli videolar bilan ishlating. Serverni ochiq internetga chiqarmang. Video va natijalar `shorts/output/` ichida qoladi. Keraksiz fayllarni vaqti-vaqti bilan o‘chiring.

1. Video fayl yoki bitta YouTube havolasini kiriting. YouTube uchun internet va baʼzan yt-dlp qo‘llaydigan JavaScript muhiti kerak.
2. UTF-8 SRT yuklang yoki nutq tilini tanlang. SRT bo‘lmasa, faster-whisper birinchi safar Hugging Face’dan ko‘p tilli base modelini oladi. Oldindan yuklangan CTranslate2 model yo‘lini `.env` ichida `LOCAL_WHISPER_MODEL` orqali berish mumkin.
3. Lavhalar soni va vaqt chegarasini belgilang. Studiya savollar, raqamlar, so‘z xilma-xilligi va davomiylik bo‘yicha kesishmaydigan bo‘laklarni tanlaydi. Natija so‘ralgan sondan kam bo‘lishi mumkin. Kadr markazdan kesiladi. Subtitrlar segment vaqtiga teng taqsimlangan to‘rttagacha so‘zli guruhlarda chiqadi.
4. Tayyor videoni ko‘rib, yuklab oling. Studiya pullik AI kalitini talab qilmaydi. Asl CLI va API rejimlari [alohida hujjatda](shorts/README.md).

### Telegram

`shorts/.env` ichida `TELEGRAM_BOT_TOKEN` va shaxsiy chatning raqamli `TELEGRAM_CHAT_ID` qiymatini saqlang. Kalitni GitHub’ga yubormang. Shu virtual muhitda `python bot.py` buyrug‘ini bajaring. Bot faqat belgilangan shaxsiy chatdan YouTube havolasi yoki 20 MB gacha video qabul qiladi. Whisper yordamida tilni aniqlaydi va 30 soniyagacha bitta lavha qaytaradi.

### Sinov

`shorts` papkasida `python -m unittest -v` buyrug‘ini bajaring. Sinovlar tashqi xizmatlarsiz ishlaydi. Asl loyiha [MIT litsenziyasi](shorts/LICENSE) bilan tarqatilgan.
