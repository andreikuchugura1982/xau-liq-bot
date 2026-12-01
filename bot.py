import os
import requests
from io import BytesIO
from PIL import Image
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

BOT_TOKEN = os.getenv("BOT_TOKEN")
SCREENSHOTONE_KEY = os.getenv("SCREENSHOTONE_KEY")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет!\n\n"
        "Команды:\n"
        "/xau — карта уровней ликвидаций XAU\n"
        "/help — помощь"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Напиши /xau — пришлю только блок со столбиками ликвидаций"
    )

async def xau_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = await update.message.reply_text("Делаю скриншот и вырезаю нужный блок... Подожди 15–25 секунд")
    
    try:
        params = {
            "access_key": SCREENSHOTONE_KEY,
            "url": "https://liqwall.com/ru/liquidation-map/xau",
            "viewport_width": 1400,
            "viewport_height": 1200,
            "format": "jpg",
            "block_cookie_banners": "true",
            "block_chats": "true",
            "delay": 6,
            "full_page": "true",
        }
        
        response = requests.get("https://api.screenshotone.com/take", params=params, timeout=50)
        response.raise_for_status()
        
        # Открываем картинку
        img = Image.open(BytesIO(response.content))
        width, height = img.size
        
        # Примерные координаты блока со столбиками
        # (эти значения можно потом подкрутить)
        left = 40
        top = int(height * 0.38)      # примерно с 38% высоты страницы
        right = width - 40
        bottom = int(height * 0.62)   # до 62% высоты
        
        # Вырезаем нужную область
        cropped = img.crop((left, top, right, bottom))
        
        # Сохраняем в память
        output = BytesIO()
        cropped.save(output, format="JPEG", quality=90)
        output.seek(0)
        
        await update.message.reply_photo(
            photo=output,
            caption="Уровни ликвидаций XAU сейчас\nИсточник: liqwall.com"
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
