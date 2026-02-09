import os
import asyncio
import logging
from datetime import datetime
from flask import Flask
from threading import Thread
from telegram import Bot
from telegram.ext import ApplicationBuilder

# 1. Setup Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# 2. Configuration from Environment Variables
# Get these from BotFather and your own Telegram ID
TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")
MESSAGE = "🚀 Don't procrastinate and don't be lazy! You have a lot to achieve in 2026!"

# 3. Simple Flask Server for Render Deployment
# Render requires a web service to bind to a port to stay active.
app = Flask('')

@app.route('/')
def home():
    return "Bot is running and staying awake!"

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

# 4. The Motivation Logic
async def send_motivation(bot: Bot):
    """Function to send the message every 5 minutes."""
    while True:
        try:
            await bot.send_message(chat_id=CHAT_ID, text=MESSAGE)
            logger.info(f"Message sent at {datetime.now()}")
        except Exception as e:
            logger.error(f"Error sending message: {e}")
        
        # Wait for 5 minutes (300 seconds)
        await asyncio.sleep(300)

async def main():
    if not TOKEN or not CHAT_ID:
        logger.error("Missing TELEGRAM_TOKEN or TELEGRAM_CHAT_ID environment variables!")
        return

    # Initialize the Application
    application = ApplicationBuilder().token(TOKEN).build()
    
    # Start the Flask server in a separate thread
    flask_thread = Thread(target=run_flask)
    flask_thread.daemon = True
    flask_thread.start()

    # Start the motivational loop
    async with application:
        await application.initialize()
        await send_motivation(application.bot)

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped.")
