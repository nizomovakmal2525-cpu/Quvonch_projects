# Quvonch Render Studio 4.9.9

Windows 10/11 da ZIP faylni to‘liq chiqaring. Python 3.11+, GitHub CLI, NVIDIA drayveri va Blender 4.3+ kerak. GitHub CLI orqali Quvonch_projects repozitoriysiga yozish va Actions ishga tushirish huquqi bilan kiring.

D disk uchun Quvonch-Render-D.zip arxivini D:\QuvonchRender\Agent papkasiga chiqaring. Arxiv ichidan ishga tushirmang. D diskda ishga tushganda virtual muhit va FFmpeg venv ichida, vaqtinchalik fayllar Temp, kesh Cache, Blender sozlamalari Blender, yangi navbat va render fayllari Renders ichida saqlanadi. Bular D:\QuvonchRender ichidagi papkalardir. Avvalgi C disk navbati va fayllari o‘zgarmaydi. O‘rnatilgan Python, Blender va GitHub CLI o‘z joyida qoladi.

1. Start.cmd ni oching. Birinchi safar Python virtual muhiti va cryptography kutubxonasi va kerak bo‘lsa FFmpeg o‘rnatiladi.
2. Shu kompyuterda Chrome yoki Edge orqali Studio kutubxonasiga egasi sifatida kiring. Render Studio bo‘limiga terminaldagi vaqtinchalik kodni kiriting. Brauzer so‘rasa mahalliy tarmoqqa ulanishga ruxsat bering.
3. RTX sinovi uchun Local GPU ni tanlang. Rang tanlab navbatga qo‘shing. Kompyuter va terminalni ochiq qoldiring. Yakuniy video kutubxonaga avtomatik qo‘shiladi. YouTube navbatiga tushmaydi.
4. Boshqa diskda standart paketdan foydalanganda ish fayllari %USERPROFILE%\\QuvonchRender ichida saqlanadi. Joy bo‘shatish uchun faqat tayyor topshiriqning UUID papkasini olib tashlang. Navbat queue.json faylida. Uzilgan ish uchun agentni qayta ochib davom ettiring.
5. Roblox Studio plaginlari papkasiga QuvonchGravity.lua faylini ko‘chiring. Studio’ni qayta oching. Bo‘sh Baseplate loyihasida Plugins menyusidagi Gravity Lab tugmasini bosing. Takroriy bosish sahnani yopadi. Bu 30 soniyalik ovozsiz mahalliy 3D ko‘rik. MP4 eksport Blender orqali ishlaydi.

Hozir bitta inglizcha Gravity Lab ssenariysi bor. Uch rang varianti Bella audio va Gemini kamera rejasini qayta ishlatadi. GPU rejimi OptiX yoki CUDA talab qiladi. Kamida 3500 MiB bo‘sh bo‘lsa 1080p, 1400–3499 MiB uchun 720p. Avto rejimda yetarli GPU bo‘lmasa GitHub Actions CPU ishlatiladi. Cloud topshirig‘i yuborilgach kompyuterni o‘chirish mumkin. Actions navbatini tekshiring. Takroriy CPU renderlar GitHub Actions vaqtini sarflaydi.

Kod faqat shu sessiya uchun. Uni chatga yubormang. Agent faqat 127.0.0.1:4899 orqali ishlaydi. Agentni yopish uchun Ctrl+C. Mahalliy Blender fayllari, promptlar yoki tashqi skriptlar tarmoqdan qabul qilinmaydi.
