# Quvonch Local Bridge 4.9.9.9

Test bo‘limidan Quvonch-Local-Bridge.exe ni D diskka saqlang. Ishlayotgan
render tugagach eski agentni yoping. Shu EXE’ni qayta ishlatish mumkin.
Agent ochilganda saqlangan navbatdagi ishlar davom etishi mumkin.
Masofaviy buyruqlar har ishga tushishda o‘chiq. Agentni Render Studio’da
ulang. Telegram kerak bo‘lsa belgilab, Bridge’ni yoqing. Telegram tanlovini
almashtirish uchun Bridge’ni o‘chirib qayta yoqing.

Ulanish kodini chatga yoki GitHub’ga yozmang. GitHub Actions’da faqat
Bridge seansining 16 belgili ID qiymati ishlatiladi. U va buyruqlar
workflow sarlavhasida ko‘rinadi. Seans ID o‘zi buyruq berishga yetmaydi.
Agent faqat repo egasining main tarmog‘idagi render-bridge.yml orqali
birinchi urinishda muvaffaqiyatli tugagan so‘rovlarini 10 daqiqagacha
qabul qiladi. Har yangi seansda ID almashadi.

## Cloud orqali

Agent GitHub’ni taxminan 25 soniyada tekshiradi. Render Studio’dagi
masofaviy holat shifrlanadi va taxminan 90 soniyada yangilanadi.
Oxirgi holat uchun youtube-state tarmog‘idagi films-v2/web-status.bin
va docs/library/web-pro.js ichidagi remote funksiyasiga qarang.
bridge.session, bridge.poll, bridge.last, bridge.message, gpu va items
maydonlarini tekshiring. Eski holatdan foydalanmang. Shu chatda foydalanuvchi
aniq buyurgan ish uchungina GitHub CLI orqali yuboring.

    gh workflow run render-bridge.yml --ref main -f session=SESSION_ID -f operation=OP -f target=TARGET -f engine=ENGINE

| OP | TARGET | ENGINE |
| --- | --- | --- |
| ping | 1 | cycles |
| engines | 1 | cycles |
| film | 1, 2, 3, 4 yoki 5 dan bittasi | cycles yoki eevee |
| pause, resume | items ichidagi vazifaning to‘liq UUID qiymati | cycles |

ping faqat GitHub yo‘lini tekshiradi. engines Veneraning 361–390 kadrlarini
ikkala dvigatelda tekshiradi. Film tartibi Venera, Quyosh tutilishi,
Egizaklar, Okean, Kosmik stansiya. Pause va resume uchun engine maydoni
ishlatilmaydi, joriy ish dvigateli saqlanadi. tested, sent, error faqat
agentning Telegram bildirishnomalari uchun. GitHub Secrets ichida
TELEGRAM_BOT_TOKEN va TELEGRAM_CHAT_ID ishlatiladi.

Actions muvaffaqiyati so‘rov tasdiqlanganini bildiradi. Agent qabul
qilganini bridge.last va message orqali, render tugaganini items orqali
alohida tekshiring. Renderlar ketma-ket bajariladi. Film tugaganda
mavjud saturn-import yo‘li Studio kutubxonasiga yuboradi. Bridge
YouTube’ga nashr buyruqlarini bermaydi. Bridge’ni o‘chirish navbatdagi
ishni bekor qilmaydi. Kerak bo‘lsa avval mahalliy pauzadan foydalaning.
