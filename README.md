# Quvonch_projects
[Video kutubxonasi va YouTube matnlari](https://nizomovakmal2525-cpu.github.io/Quvonch_projects/library/)

[2D animatsiya generatori](animation/README.md)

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

### Qurilmalar orasida belgilarni saqlash

Kirish uchun har qurilmada bir xil login va paroldan foydalaning. Eski belgilar avval ishlatilgan brauzerdan birinchi kirishda birlashtiriladi. «Chiqish» joriy brauzer sessiyasini yopadi. Umumiy kompyuterda shaxsiy oynadan foydalaning. Parol sahifada shifrlangan kalitni ochadi. GitHub Pages server autentifikatsiyasini taqdim qilmaydi. Avval ochiq joylangan nusxalar Git tarixida saqlanadi.

Belgilar avval brauzerga yoziladi. Tizimga kirganda Nostr serverlariga (relay.damus.io, nos.lol, relay.primal.net) shifrlangan nusxalar yuboriladi. Serverlar ulanish manzili, vaqt, xabar hajmi va tasodifiy identifikatorlarni ko‘radi. Saqlash muddati kafolatlanmaydi. Yashil rang kamida bitta server qabul qilganini bildiradi. Sariq bo‘lsa, ulanishni tekshiring. Tarmoqqa qaytganda kutubxonani qayta ochish ham mumkin.

`docs/library/schnorr.js` is a locally bundled ESM export of `schnorr` from `@noble/curves/secp256k1` 1.9.7 using esbuild 0.25.12 (--bundle --format=esm --minify). See noble-LICENSE.txt.

### Studio uslublarini sinash

4.8.5 Urban Sketch · Pen & Wash va undan keyingi yangi uslublar uchun har safar ikkita 30 soniyalik Shorts (9:16) tayyorlanadi. Inglizcha Bella ovozi bilan tayyorlangan namunalar faqat kutubxonaga saqlanadi. Uzun sinov videosi faqat alohida so‘rov bilan yaratiladi. Oddiy buyurtmalarda davomiylikni foydalanuvchi tanlaydi.

Urban Sketch namunalarini yaratish uchun GitHub Actions ichida `Studio video production` jarayonining `urban-samples` rejimi ishlatiladi. Tayyor namunalar qayta yaratilmaydi.
