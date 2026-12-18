# Quvonch • «Agar…» 2D generatori

[Rolikni ko‘rish](https://nizomovakmal2525-cpu.github.io/Quvonch_projects/tezlik.mp4) · [Google Colab’da tahrirlash](https://colab.research.google.com/github/nizomovakmal2525-cpu/Quvonch_projects/blob/main/animation/studio.ipynb)

Ssenariy bo‘yicha ishlaydi. Video yoki API kaliti kerak emas. Har sahna davomiyligi ovozga qarab hisoblanadi. eSpeak NG o‘zbekcha sintez qiladi, Cairo har bir kadrni chizadi, FFmpeg musiqa va ovozni H.264/AAC MP4 bilan birlashtiradi. Namunadagi shahar, qahramon, musiqa va effektlar kodda yaratilgan.

### Linux, Python 3.12

FFmpeg (libx264), libcairo2 va DejaVu Sans kerak. Repozitoriy ildizidan ishga tushiring.

```bash
cd animation
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python make.py speed.json natija.mp4
```

Boshqa epizod uchun speed.json nusxasini tahrirlang. Har bir qator shakli `["run", "BIRINCHI QADAM", "Bir zumda ko‘cha oxiriga yetdingiz."]`. Natija fayliga yangi nom tanlang.

| Tur | Tasvir |
|---|---|
| city, run, race, walk | Tun, yugurish, avtobus bilan poyga, yurish |
| ball, freeze, brake, stop | Koptok, hayrat, tormozlash, to‘xtash |
| meter, track, distance, energy | 100 km/soat, 100 m, 0,5 s masofa va energiya |
| end | Xayrlashish va tanlov |

Ssenariy va sahna turini muallif tanlaydi. Diagramma qiymatlari va yakuniy tanlov matni `art.py` ichida belgilangan. Yangi harakatlar uchun KINDS va action funksiyasini kengaytiring. O‘zbekcha sintez tajribaviy. O‘z ovozingiz uchun sahna tartibida 01.wav, 02.wav va hokazo yozuvlarni bir papkaga joylab, `python make.py speed.json ovozli.mp4 --recordings yozuvlar` buyrug‘ini bajaring. Bu rejimda so‘z vaqtlari matn uzunligi bo‘yicha taxmin qilinadi.

### 2-epizod · Oyda sakrasangiz

[MP4](https://nizomovakmal2525-cpu.github.io/Quvonch_projects/oy.mp4) · [Ssenariy](moon.json)

Qayta yaratish uchun `animation` ichida `python make.py moon.json oy.mp4` buyrug‘ini bajaring. Hisobda boshlang‘ich vertikal tezlik ikkala joyda ham 3,13 m/s. Sakrash balandligi v²/(2g), bir xil sathga qaytish vaqti 2v/g. Yer uchun g = 9,81 m/s², Oy uchun 1,62 m/s². Taymer sahnasi haqiqiy vaqtni ko‘rsatadi, boshqa sahnalar nutq davomiyligiga moslashtirilgan.

### 3-epizod · Faqat 10 soniya

[MP4](https://nizomovakmal2525-cpu.github.io/Quvonch_projects/vaqt.mp4) · [Ssenariy](vaqt.json)

Qayta yaratish uchun `animation` ichida `python make.py vaqt.json vaqt.mp4` buyrug‘ini bajaring. Vaqt muzlagan o‘n soniya hikoyada sekinlashtirib ko‘rsatiladi.

### 4–8-epizodlar

Yer aylanishi, Quyosh nuri, okean tubi, chaqmoq va chumolilar haqida beshta hikoya. Sahna chizmalari `stories.py` faylida. Qayta yaratish uchun yangi natija nomlari bilan ishga tushiring.

```bash
for name in yer quyosh okean chaqmoq chumoli; do
  python make.py "$name.json" "$name.mp4"
done
```

### Vibi.pro orqali ElevenLabs ovozi

Kalitni Codex muhitidagi shaxsiy `VIBI_API_KEY` siriga yoki repozitoriy ildizidagi mahalliy `.env` fayliga yozing. Namuna `.env.example` da. Kalitni GitHub, Pages, chat yoki notebook kodiga joylamang. `animation` ichida quyidagilarni bajaring.

```bash
python -m pip install -r requirements.txt
python vibi.py
python make.py moon.json oy-vibi.mp4 --vibi
```

Birinchi Python skripti hisobga ulanishni tekshiradi. Oxirgi buyruq har bir sahna matnini Vibi.pro ga yuboradi va kredit ishlatadi. Standart ovoz Rachel, model eleven_v3. Model tilni o‘zi aniqlaydi. Avval qisqa matn bilan talaffuzni tekshiring. Subtitr vaqtlari taxminiy. Ovoz va vazifa raqamlari mahalliy `.vibi-cache/` ichida saqlanadi. Noma’lum holatda so‘rov avtomatik takrorlanmaydi. Vibi tarixini tekshiring. Vazifa yaratilgan bo‘lsa, uning identifikatorini xabarda ko‘rsatilgan bo‘sh .id fayliga kiriting. Yaratilmagan bo‘lsa, tegishli bo‘sh faylni olib tashlang. Boshqa ish muhitida kesh bo‘lmasa, qayta yaratish kredit sarflaydi.

`--vibi` berilmasa odatdagi mahalliy ovoz ishlaydi. GitHub Pages kalitga murojaat qilmaydi.

### Ten Seconds · English

[Video](https://nizomovakmal2525-cpu.github.io/Quvonch_projects/time-en.mp4) · [Storyboard](time-en.json)

The English cut uses Bella from ElevenLabs v3 via Vibi. The manual Ten seconds workflow prepares numbered WAV tracks. Existing matching tasks from the latest 120 history items are reused. New requests consume credits. The tracks are stored in the time-en artifact and on a dedicated Git branch named after the run.

To render without new TTS charges, run the following in the animation directory with the extracted recordings.

```bash
python make.py time-en.json video-en.mp4 --recordings /path/to/voice-en
```

For recorded English speech, word highlights use estimated speech durations adjusted to nearby quiet intervals.

### English series

[Watch all eight episodes](https://nizomovakmal2525-cpu.github.io/Quvonch_projects/#english)

The manual English series workflow uses the same Bella voice. Its default list covers speed, moon, yer, quyosh, okean, chaqmoq and chumoli. To narrate just one episode, enter `["moon"]` in the episodes input. New speech uses Vibi credits.

To reuse an existing run, extract its recordings from the corresponding Git branch. Run these commands from the repository root, replacing RUN_ID with the run number shown in the Actions URL.

```bash
git fetch origin series-en-RUN_ID
git archive FETCH_HEAD recordings | tar -x
cd animation
python make.py moon-en.json moon-preview.mp4 --recordings ../recordings/audio-moon
```

If a transfer fails, use **Recover finished English recordings** with the original voice run ID. This copies finished artifacts without calling Vibi. Fetch `recordings-RECOVERY_RUN_ID` in place of `series-en-RUN_ID` for this case.

The published English tracks are available on `recordings-50100871661` for speed and `recordings-50100104353` for the other six episodes.

### Second English collection

The [new collection](https://nizomovakmal2525-cpu.github.io/Quvonch_projects/library/) covers black holes, rings, Martian sunsets, echoes, eclipses, meteors and gravity. The [first collection](https://nizomovakmal2525-cpu.github.io/Quvonch_projects/library/) contains the original eight English shorts.

For an offline render, extract the tracks for `blackhole`, `rings`, `mars`, `echo`, `eclipse` and `gravity` from `recordings-50102747108`. Use `series-en-50102860947` for the complete `meteor` narration. Each episode uses six numbered WAV files. Substitute the episode name for `moon` in the command above.

### Third English collection

[Download seven 50–59 second shorts](https://nizomovakmal2525-cpu.github.io/Quvonch_projects/library/). The episode names are `aurora`, `rainbow`, `orbit`, `tides`, `venus`, `tunnel` and `snow`. Reuse the tracks from `series-en-50104344179` as shown above. To reproduce the timing from the animation directory, run

```bash
python fit_episode.py ../recordings/audio-aurora /tmp/fit-aurora
python make.py aurora-en.json aurora-preview.mp4 --recordings /tmp/fit-aurora
ffprobe -v error -show_entries format=duration aurora-preview.mp4
```

The fitting step changes narration tempo only when the estimated total falls outside 51.5–57.8 seconds. This leaves room for frame rounding. Check the final MP4 duration before archiving.

### Fourth English collection

[Download seven shorts about everyday physics and Earth science](https://nizomovakmal2525-cpu.github.io/Quvonch_projects/library/). The episode names are `popcorn`, `iceberg`, `windows`, `siren`, `volcano`, `compass` and `bubble`. Fetch `series-en-50108708643` to reuse the recorded tracks. Follow the timing and render steps for the third collection, replacing `aurora` with the desired episode name.

### What If collections 05 through 12

[Downloads and YouTube text](https://nizomovakmal2525-cpu.github.io/Quvonch_projects/library/). The eight packs contain 50 original shorts in order. The last pack has one episode. Each archive contains the video and matching text per episode plus a YouTube CSV.

Use Python with the animation requirements, FFmpeg, DejaVu Sans and Noto Color Emoji installed. The animation uses the Noto Color Emoji font for illustrated symbols and Cairo for backgrounds, diagrams, actors and captions. Run these commands from the repository root on Linux to reuse the recorded tracks without contacting Vibi.

```bash
mkdir -p /tmp/atlas/out
for ref in 50280019999-5 50280159393-6 50280295648-7 50280685259-8 50280867445-9 50281079583-10 50281190480-11 50281190480-12
do
  git fetch origin "atlas-$ref" && git archive FETCH_HEAD tracks | tar -x -C /tmp/atlas
done
cd animation
for id in $(seq -w 1 50)
do
  PYTHONPATH=. python atlas/movie.py "$id" || exit 1
done
python atlas/pack.py 5 6 7 8 9 10 11 12 index
```

Each script row in atlas contains the episode number, English and Uzbek prompts, five topic labels, five symbols and five narration passages separated by pipes. The renderer adjusts speech tempo to fit, estimates highlight timing from the recording and ends with the question in questions.txt. The separate What If voice packs workflow consumes Vibi credits for new recordings.

## Video kutubxonasi

Yangi roliklarni `.studio/` ichiga saqlang. Bu papka Git uchun yopiq. Har bir MP4 yonida `.youtube.json` bo‘lsin.
Ssenariydagi `youtube` obyektiga Title, Description, Tags, Language, Uzbek title maydonlarini yozing.
ZIP uchun `.studio/Quvonch-NN-What-If.zip` ichida MP4 va YouTube.csv bo‘lsin. Yangi to‘plamga yangi raqam bering.
`python animation/library.py` FFmpeg bilan muqova tayyorlaydi va yangi fayllarni ochiq kalit bilan shifrlaydi.
`make.py` va `atlas/pack.py` buni avtomatik bajaradi. Yangi shifrlangan fayllarni `docs/vault/` bilan birga yuboring.
Birinchi marta sozlangan `docs/account.json` faylini almashtirmang. Unda videolarni ochish uchun zarur bo‘lgan shifrlangan kalit bor.

### Bella narration and protected archives

The voice workflow accepts a JSON list of pack numbers. Pass `only=check` to request a private usage receipt without creating audio. Before starting new recordings, ensure that the private RSA key in your local, ignored `.studio/narration.key` corresponds to `animation/atlas/audio.pem`. On a new machine without that key, generate a new RSA-3072 pair and commit only the public PEM before requesting new audio. Retain existing private keys for old transfers.

Download `tracks/*.sealed` from the run's atlas branch. Decrypt the first 384 bytes with RSA OAEP SHA256. The result is the AES-256-GCM key. Use the next 12 bytes as the nonce and the original MP3 filename as authenticated data. Keep plaintext files outside the repository or under `.studio/`.

Starting with pack 16 the QZIP1 format stores the ZIP header, metadata and directory interleaved with references to encrypted videos. The browser reassembles the original download without storing a second copy of every video on Pages.

### Kutubxona kategoriyalari

`python animation/library.py` katalogni yangilaganda avval video metama’lumotlaridagi `Category` maydonini tekshiradi. Bu maydon bo‘sh bo‘lsa, `animation/topics.json` dagi faylga biriktirilgan kategoriyani oladi. Fayl kaliti katalogdagi `src` qiymatining SHA-256 xeshidan olingan dastlabki 16 ta belgidir.

Yangi videolar uchun nom va teglar kalit so‘zlar bilan solishtiriladi. Moslik topilmasa, video “Boshqa mavzular”ga tushadi. Kategoriyani qo‘lda tanlash uchun CSV yoki JSON ma’lumotlariga `Category` maydonini qo‘shing va katalogni yangilang.
