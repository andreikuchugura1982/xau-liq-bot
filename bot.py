import os
import requests
from io import BytesIO
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

BOT_TOKEN = os.getenv("BOT_TOKEN")

SCREENSHOT_URL = "https://image.thum.io/get/width/1200/crop/750/noanimate/https://liqwall.com/embed/liquidation-map?coin=XAU"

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
    msg = await update.message.reply_text("Делаю скриншот карты... Подожди несколько секунд")
    
    try:
        response = requests.get(SCREENSHOT_URL, timeout=30)
        response.raise_for_status()
        
        await update.message.reply_photo(
            photo=BytesIO(response.content),
            caption="Карта ликвидаций XAU (Hyperliquid)\nИсточник: liqwall.com"
        )
        await msg.delete()
        
    except Exception as e:
        await msg.edit_text(f"Ошибка при получении картинки:\n`{str(e)[:250]}`", parse_mode="Markdown")

def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN не установлен!")
    
    app = Application.builder().token(BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("xau", xau_command))
    
    print("Бот успешно запущен")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
