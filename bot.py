import os
import asyncio
from io import BytesIO
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from playwright.async_api import async_playwright

BOT_TOKEN = os.getenv("8891459373:AAGLrJo0-s4UVFUpgDKopB1KStOFIpHh-w8")  # токен берём из переменных окружения

async def get_xau_screenshot() -> bytes:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(
            viewport={"width": 1200, "height": 750},
            device_scale_factor=1.5
        )
        
        await page.goto(
            "https://liqwall.com/embed/liquidation-map?coin=XAU",
            wait_until="networkidle",
            timeout=45000
        )
        await page.wait_for_timeout(3500)
        
        screenshot = await page.screenshot(type="jpeg", quality=88)
        await browser.close()
        return screenshot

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
    msg = await update.message.reply_text("Делаю свежий скриншот... Подожди 6–10 секунд")
    
    try:
        photo_bytes = await get_xau_screenshot()
        await update.message.reply_photo(
            photo=BytesIO(photo_bytes),
            caption="Карта ликвидаций XAU (Hyperliquid)\nИсточник: liqwall.com"
        )
        await msg.delete()
    except Exception as e:
        await msg.edit_text(f"Ошибка:\n`{str(e)[:300]}`", parse_mode="Markdown")

def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN не установлен!")
    
    app = Application.builder().token(BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("xau", xau_command))
    
    print("Бот запущен...")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()