import asyncio
import os

from telegram.ext import Application, MessageHandler, filters

from studio import generate, new_job


async def handle(update, context):
    message = update.effective_message
    if message.chat.type != "private" or str(message.chat.id) != os.environ["TELEGRAM_CHAT_ID"]:
        return
    if message.text == "/start":
        await message.reply_text("YouTube havolasi yoki 20 MB gacha video yuboring.")
        return
    folder = new_job()
    try:
        url = message.text or ""
        if message.video:
            video = await message.video.get_file()
            await video.download_to_drive(folder / f"{folder.name}.mp4")
        await message.reply_text("Lavha tayyorlanmoqda…")
        files = await asyncio.to_thread(generate, folder, url, language="auto")
        await message.reply_video(video=files[0], supports_streaming=True)
    except Exception:
        await message.reply_text("Video, model va Telegram fayl chegaralarini tekshiring.")


if __name__ == "__main__":
    if not os.getenv("TELEGRAM_CHAT_ID") or not os.getenv("TELEGRAM_BOT_TOKEN"):
        raise SystemExit("TELEGRAM_CHAT_ID va TELEGRAM_BOT_TOKEN ni .env fayliga yozing.")
    app = Application.builder().token(os.environ["TELEGRAM_BOT_TOKEN"]).build()
    app.add_handler(MessageHandler(filters.VIDEO | filters.TEXT, handle))
    app.run_polling()
