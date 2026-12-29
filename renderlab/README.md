# Quvonch Render Studio 4.9.9.5 Ultra RTX

Windows 10/11 da ZIP faylni to‘liq chiqaring. Python 3.11+, GitHub CLI, NVIDIA drayveri va Blender 4.3+ kerak. GitHub CLI orqali Quvonch_projects repozitoriysiga yozish va Actions ishga tushirish huquqi bilan kiring.

D disk uchun Quvonch-Render-D.zip arxivini D:\QuvonchRender\Agent papkasiga chiqaring. Arxiv ichidan ishga tushirmang. D diskda ishga tushganda virtual muhit va FFmpeg venv ichida, vaqtinchalik fayllar Temp, kesh Cache, Blender sozlamalari Blender, yangi navbat va render fayllari Renders ichida saqlanadi. Bular D:\QuvonchRender ichidagi papkalardir. Avvalgi C disk navbati va fayllari o‘zgarmaydi. O‘rnatilgan Python, Blender va GitHub CLI o‘z joyida qoladi.

1. Start.cmd ni oching. Birinchi safar Python virtual muhiti va cryptography kutubxonasi va kerak bo‘lsa FFmpeg o‘rnatiladi.
2. Shu kompyuterda Chrome yoki Edge orqali Studio kutubxonasiga egasi sifatida kiring. Render Studio bo‘limiga terminaldagi vaqtinchalik kodni kiriting. Brauzer so‘rasa mahalliy tarmoqqa ulanishga ruxsat bering.
3. RTX sinovi uchun Local GPU ni tanlang. Rang tanlab navbatga qo‘shing. Kompyuter va terminalni ochiq qoldiring. Yakuniy video kutubxonaga avtomatik qo‘shiladi. YouTube navbatiga tushmaydi.
4. Boshqa diskda standart paketdan foydalanganda ish fayllari %USERPROFILE%\\QuvonchRender ichida saqlanadi. Joy bo‘shatish uchun faqat tayyor topshiriqning UUID papkasini olib tashlang. Navbat queue.json faylida. Uzilgan ish uchun agentni qayta ochib davom ettiring.
5. Roblox Studio plaginlari papkasiga QuvonchGravity.lua faylini ko‘chiring. Studio’ni qayta oching. Bo‘sh Baseplate loyihasida Plugins menyusidagi Gravity Lab tugmasini bosing. Takroriy bosish sahnani yopadi. Bu 30 soniyalik ovozsiz mahalliy 3D ko‘rik. MP4 eksport Blender orqali ishlaydi.

Hozir bitta inglizcha Gravity Lab ssenariysi bor. Uch rang varianti Bella audio va Gemini kamera rejasini qayta ishlatadi. GPU rejimi OptiX yoki CUDA talab qiladi. Yangi mahalliy renderlar uchun kamida 3500 MiB bo‘sh VRAM kerak. Xotira bo‘shagach Davom etish tugmasini bosing. Avto rejimda yetarli GPU bo‘lmasa GitHub Actions CPU ishlatiladi. Cloud topshirig‘i yuborilgach kompyuterni o‘chirish mumkin. Actions navbatini tekshiring. Takroriy CPU renderlar GitHub Actions vaqtini sarflaydi.

Kod faqat shu sessiya uchun. Uni chatga yubormang. Agent faqat 127.0.0.1:4899 orqali ishlaydi. Agentni yopish uchun Ctrl+C. Mahalliy Blender fayllari, promptlar yoki tashqi skriptlar tarmoqdan qabul qilinmaydi.

## Turbo va Balanced uchun qo‘lda sinov

Eski agentdagi ishlar tugagach Ctrl+C bilan yoping. D paketini alohida D:\QuvonchRender\Turbo ichiga chiqaring va Start.cmd ni oching. Render Studio’da yangi kod bilan ulaning. Local GPU va Yalpizni tanlab «30 kadrni sinash»ni bosing. Sinov har olti sahnadan beshtadan bir xil kadrni har bir usulda chizadi. Davomiylik bir nechta sinovdan iborat. Natija benchmark.json faylida, Cycles qurilmasi benchmark.log faylida saqlanadi. Sinov videoni jo‘natmaydi. Agent ochiq tursin.

- Ultra asl Cycles va x264 sozlamalarini saqlaydi.
- Balanced 30 kadrning barcha RGB piksellari mos kelsa va kamida 3% vaqt tejalsa optimallashtirilgan Cycles usulini tanlaydi.
- Turbo usullarga adaptiv Cycles va EEVEE ham kiradi. Har bir kadr uchun SSIM kamida 0.999 va o‘rtacha kamida 0.9995 bo‘lishi, vaqt esa kamida 3% qisqarishi kerak. NVENC faqat x264 dan tezroq va har bir sinov kadrida SSIM kam bo‘lmasa tanlanadi. NVENC ishlamasa x264 qayta ishlatiladi.

Yangi rang, Blender, agent yoki qurilma uchun qayta sinov o‘tkazing. Mos natija bo‘lmasa standart usul ishlaydi. 30 kadr sinovi to‘liq videoning vaqtini va qolgan kadrlar sifatini kafolatlamaydi. To‘liq video uchun rejimni tanlab alohida «Render navbatiga qo‘shish»ni bosing.

## Turbo Pro

1. Avvalgi agentni ish tugagach Ctrl+C bilan yoping. D arxivini D:\QuvonchRender\TurboPro papkasiga to‘liq chiqaring. Start.cmd ni oching. Renders papkasi saqlanadi.
2. Local GPU, rang va Turbo Pro ni tanlang. «Avtomatik sinov va renderga qo‘shish»ni bosing. Har yangi topshiriqda 6 sahnadan olingan 30 kadr uch xil Cycles usulida tekshiriladi. Keyin render avtomatik boshlanadi. Mavjud plan.json bilan uzilgan render davom ettirilsa, sinov takrorlanmaydi.
3. Pro faqat sinovda asl RGB bilan aynan mos, kamida 3% tezroq Cycles usulini tanlaydi. Mos usul bo‘lmasa asl Cycles ishlaydi. Pro x264 sozlamalarini saqlaydi. 30 ta asl kadr mos sinovdan olinganda ularning nazorat yig‘indisi tekshiriladi. Shunda 690 kadr qayta chiziladi. Sinovning o‘ziga sarflangan vaqt alohida.
4. Sahnalar uchun oldingi mos Ultra renderi yoki sinovdagi asl kadrlarning median vaqti mezon bo‘ladi. Ketma-ket ikkita 15 kadrli guruhda median nisbiy vaqt 15% dan ko‘proq oshsa, agent tayyor kadrlarni saqlab Ultra’ga o‘tadi. Oxirgi 31 kadrda va Ultra rejimida faqat ogohlantirish yoziladi.
5. Har ish papkasida frames.csv (0 dan boshlangan indeks, soniya, usul). reuse qatorlarida sinovdagi vaqt qayd etiladi. Qolgan fayllar orasida gpu.jsonl (3 soniyalik o‘lchovlar), report.json va render.log mavjud. Drayver ko‘rsatmagan sensorlar bo‘sh qoladi. Render vaqti Blender ishga tushishi va pauzani ham qamraydi. Qayta boshlangan ishning oxirgi urinishi alohida ko‘rsatiladi.
6. Telegram bildirishnomasi Studio’da yoqilgan bo‘lsa, import va sifat nazoratidan keyin xulosa keladi. Xom jurnallar kompyuterda qoladi.

## Tayyor MP4 faylini qayta yuborish

GitHub’ga yuklashda xato chiqsa, avvalgi Renders papkasini saqlang. Start.cmd orqali agentga qayta ulaning. Eski topshiriqdagi «MP4 ni qayta yuborish»ni bosing. Agent mavjud orbit.mp4 va hisobotni ishlatadi. GitHub faylni ilgari qabul qilgan bo‘lsa, importga o‘tadi.

## Ultra RTX (4.9.9.5)

Avvalgi topshiriq tugagach agentni Ctrl+C bilan yoping. ZIP faylini D:\QuvonchRender\UltraRTX papkasiga to‘liq chiqaring. Renders papkasini saqlang. Start.cmd ni oching va yangi kod bilan Render Studio’ga ulaning. Local GPU, rang va Ultra RTX ni tanlang. «Ultra RTX renderini boshlash» tugmasini bosing.

Ultra sahnasi va 6 ta Cycles sample saqlanadi. Blender 1080 × 1920 o‘lchamdagi 720 kadrni bir animatsiyada chizadi. Mos avvalgi Ultra vaqtlari mavjud bo‘lsa, uzoq sekinlashuvda qolgan kadrlar asl usulda tugatiladi. Oddiy Ultra tanlovi ham mavjud.

FFmpeg dastlabki 30 tayyor kadrda H.264 NVENC va x264 ni solishtiradi. Tezlik yuqori va har bir sinov kadrining SSIM natijasi kamida x264 darajasida bo‘lsa NVENC tanlanadi. Qolgan hollarda x264 ishlaydi. Bu qolgan 690 kadrning aynan bir xil chiqishini kafolatlamaydi. Sinovdan keyin MP4 render bilan bir vaqtda yoziladi. Oqim uzilsa yoki kadrlar soni mos kelmasa to‘liq JPEG ketma-ketligi x264 orqali qayta kodlanadi.

Hisobotdagi jami vaqt Blender boshlanganidan mahalliy MP4 tugaguncha hisoblanadi. «Renderdan keyin» satri oxirgi kutish vaqtini bildiradi. GitHub’ga yuborish va kutubxona uchun ovoz hamda subtitrlarni qo‘shish alohida jarayonlar.
