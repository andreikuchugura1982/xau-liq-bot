import os
import requests
from io import BytesIO
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

BOT_TOKEN = os.getenv("BOT_TOKEN")
SCREENSHOTONE_KEY = os.getenv("SCREENSHOTONE_KEY")  # ключ от ScreenshotOne

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет!\n\n"
        "Команды:\n"
        "/xau — свежая карта ликвидаций золота (XAU)\n"
        "/help — помощь"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Напиши /xau — и я пришлю актуальную картинку карты ликвидаций XAU"
    )

async def xau_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = await update.message.reply_text("Делаю качественный скриншот... Подожди 8–15 секунд")
    
    try:
        # Параметры скриншота
        params = {
            "access_key": SCREENSHOTONE_KEY,
            "url": "https://liqwall.com/ru/liquidation-map/xau",
            "viewport_width": 1400,
            "viewport_height": 900,
            "format": "jpg",
            "block_cookie_banners": "true",
            "block_chats": "true",
            "delay": 3,                    # ждём 3 секунды после загрузки
            "full_page": "false"
        }
        
        response = requests.get("https://api.screenshotone.com/take", params=params, timeout=40)
        response.raise_for_status()
        
        await update.message.reply_photo(
            photo=BytesIO(response.content),
            caption="Карта ликвидаций XAU\nИсточник: liqwall.com"
        )
        await msg.delete()
        
    except Exception as e:
        await msg.edit_text(f"Ошибка:\n`{str(e)[:300]}`", parse_mode="Markdown")

def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN не установлен!")
    if not SCREENSHOTONE_KEY:
        raise ValueError("SCREENSHOTONE_KEY не установлен!")
    
    app = Application.builder().token(BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("xau", xau_command))
    
    print("Бот успешно запущен")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
