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

### Skill Kombo 4.9

4.9.1 — Video yaratish → Ssenariy. Gemini mavzuga qarab tanlaydi yoki muallif ilmiy tajriba, sirli voqea, qahramonli hikoyani belgilaydi. QV News ilmiy reja bilan ishlaydi. Tayyor matnni tizim qayta yozmaydi. Autopilot ilmiy tuzilma va o‘zining avvalgi tekshiruvini ishlatadi.

Yangi AI buyurtmalarida ssenariy hajmi va takrorlar tekshiriladi. Gemini kirish, mantiq, tasvir, yakun va faktlarni baholaydi. Zarurat bo‘lsa, bir marta qayta yozadi. Bu tekshiruv manbalar orqali faktlarni tasdiqlamaydi. Tasdiqlash yoqilgan bo‘lsa, Navbat → Ko‘rish va tahrirlash orqali matn, tasvir rejasi va sahna nomini o‘zgartiring. Vaqtlar so‘z soniga asoslangan taxmin. Yakuniy vaqt ovozga bog‘liq. GitHub Actions ichidagi `story-check` rejimi faqat ssenariyni tekshiradi.

4.9.2 va 4.9.3 — So‘z va kadr paneli, vaqtga mos dinamik subtitrlar va SRT eksporti.

4.9.4 — Video yaratish → Kamera va rejissyorlik. Avtomatik rejim kirish va yakunni kuchaytiradi, Sokin harakatni kamaytiradi, Kinematik kengroq harakat beradi. Asl kamera qo‘shimcha harakatni o‘chiradi. Yakuniy ovoz va tayanch so‘z kamera sur’atini belgilaydi. Akvarel, moybo‘yoq va shahar eskizida tasvir qatlamlari alohida harakatlanadi. Yangiliklar, kitob va katakli maketlarda asl kompozitsiya saqlanadi. Kutubxona → Kamera panelida sahnani bosib ko‘ring. GitHub Actions orqali camera-sample bir dona 30 soniyali kutubxona namunasi yaratadi.

4.9.5 — Video yaratish → Personajlar va hissiyotlar. Rasmli kitob (op09), Astra va klassik uslubdagi yuzli qahramonlarda Avtomatik, Mayin, Ifodali yoki Asl mimika rejimini tanlang. Tasdiqlash yoqilsa, har bir sahna uchun sakkiz hissiyotdan birini belgilash mumkin. Gemini hissiyotni sahnaga qarab tanlaydi. Hissiyot berilmasa, matnga asoslangan qoidalar ishlaydi. Yuzsiz obyekt va boshqa uslublar o‘z chizmasini saqlaydi. Kutubxonadagi Hissiyotlar paneli kerakli so‘zdan sal oldinga olib boradi. GitHub Actions acting-sample rejimi bitta 30 soniyalik shaxsiy sinov videosiga ajratilgan.

4.9.6 — Video yaratish → Effektlar → Ovoz effektlari. Mayin, Muvozanatli va Kinematik rejimlarda 15 turdagi sintezlangan tovushdan mosini tanlaydi. Tasdiqlash oynasida sahna uchun effekt yoki sukunat belgilang. Bitta sahna bir necha kadrga bo‘linsa, tanlov har biriga qo‘llanadi. Sukunat faqat effektni o‘chiradi. Asl rejim avvalgi uslub ovozini saqlaydi. Stereo rejimlarda Bella gapirganda effektlar va musiqa pasayadi. Ovoz balandligi −16 LUFS ga mo‘ljallanadi, cho‘qqilar uchun zaxira qoldiriladi. Kutubxona → Ovoz effektlari panelida tayanch so‘zga o‘ting va AAC o‘lchovlarini ko‘ring. GitHub Actions sound-sample rejimi bir dona 30 soniyali kutubxona namunasi yaratadi.

4.9.7 — Kadr nazorati. Har bir yangi MP4 asl kadrlar tartibida dekodlanadi. Rang va harakat o‘lchovi uchun tasvir 216×384, 384×216 yoki 288×288 gacha kichraytiriladi. FFprobe vaqt belgilarini tekshiradi. Asosiy tasvirda bir xil rang, chaqnash, 0,85 soniyadan uzoq harakatsizlik va dinamik subtitr maydonida urg‘u rangi yo‘qolishi belgilanadi. Bu texnik tekshiruv matn ma’nosini yoki sahna chiroyini baholamaydi.

Avto navbatdagi videoda kuchli chaqnash, kamida 0,65 s bo‘sh tasvir, 2 s qotish, 1 s urg‘u rangi yo‘qligi yoki yarim kadrdan katta vaqt siljishi topilsa, video tasdiq kutadi. Video yaratish → Navbat orqali egasi tekshirib ruxsat beradi. Dekodlash xatosi, noto‘g‘ri davomiylik yoki uzoq qora ekran kabi qat’iy tekshiruvdan o‘tmagan buyurtmalar xato sifatida qoladi. Kutubxona → Kadr nazoratida sahna yoki ogohlantirish ustiga bosing. −1 va +1 tugmalari asl video kadrini siljitadi. Mehmon nusxasi 18 fps. Avvalgi fayllar qayta ishlanmaydi.

Keyingi ishlar tartibi

- 4.9.8 Alohida sahnani qayta yaratish
- 4.9.9 2D qo‘g‘irchoq animatsiyasi
- 4.9.10 Original blokli 3D animatsiya
- 4.9.11 Aralash 2D va 3D animatsiya

3D sinovlarida alohida mahalliy render variantini baholash rejalashtirilgan. Muallifda Roblox Studio va RTX 3050 6 GB bor. GitHub Actions kompyuterga bevosita ulanmaydi. Mahalliy render ixtiyoriy bo‘lishi va kompyuter o‘chiq paytda bulutdagi jadvalni to‘xtatmasligi kerak. Bosqichlar yakunida barcha bo‘limlar uchun umumiy navigatsiya va mobil interfeys ko‘rib chiqiladi.

### 4.9.2 · So‘z va kadr

Yangi videolar uchun ssenariy so‘zlari yakuniy ovozga moslanadi. Inglizcha nutq PocketSphinx orqali tahlil qilinadi. Lug‘atda yo‘q so‘zlar qo‘shni vaqtlar orasiga joylanadi. Boshqa tillar yoki tahlil muvaffaqiyatsiz bo‘lsa, dastur so‘z uzunligi va ovozdagi tanaffuslardan vaqtni taxmin qiladi. Hisobotda bu holatlar ajratilgan.

Ssenariyni tasdiqlashdan oldin sahna uchun tayanch so‘zni tanlash mumkin. Animatsiya sur’ati so‘zlarga ergashadi, sahna ichidagi asosiy harakat tanlangan so‘zga bog‘lanadi. Uzluksiz fon harakatlari o‘z vaqtida ishlaydi. Har bir so‘z alohida yangi obyekt yaratmaydi. Video oynasida «So‘z va kadr»ni ochib, kerakli so‘zni bosish orqali o‘sha paytdan eshitish mumkin. Kadr raqamlari noldan boshlanadi. Yaxlitlash ko‘rsatkichi nutqni aniqlash xatosini o‘lchamaydi.

GitHub Actions ichida `sync-samples` faqat kutubxona uchun ikkita 30 soniyalik namuna yaratadi. Dastur MP4 fayllarini qayta o‘qib, belgilangan kadrlarda tasvir va subtitr sohalari o‘zgarishini alohida sanaydi. Ushbu o‘lchovlar mazmuniy moslikni kafolatlamaydi.
