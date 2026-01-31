import os
import logging
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters
import google.generativeai as genai
from src.browser import BrowserManager

# Load environment variables
load_dotenv()

# Configure Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Configuration
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not TELEGRAM_TOKEN or not GOOGLE_API_KEY:
    logger.error("TELEGRAM_TOKEN or GOOGLE_API_KEY is missing in .env")
    exit(1)

genai.configure(api_key=GOOGLE_API_KEY)

# Global Browser Instance
browser_manager = BrowserManager()

# --- Gemini Setup ---

def visit_website_tool_definition():
    return {
        "function_declarations": [
            {
                "name": "visit_website",
                "description": "Visits a website using a real browser and returns the title and content summary. Use this when the user asks to browse, visit, or check a URL.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url": {
                            "type": "string",
                            "description": "The URL of the website to visit."
                        }
                    },
                    "required": ["url"]
                }
            }
        ]
    }

# Initialize Model with Tools
model = genai.GenerativeModel(
    model_name='gemini-pro',
    tools=[visit_website_tool_definition()]
)

chat_sessions = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hello! I am Clawdbot (Gemini-powered). I can browse the web for you. Just ask me to visit a site.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_text = update.message.text

    if user_id not in chat_sessions:
        # We disable automatic function calling so we can handle the async browser call manually
        chat_sessions[user_id] = model.start_chat(enable_automatic_function_calling=False)

    chat = chat_sessions[user_id]

    try:
        response = await chat.send_message_async(user_text)

        # Check if Gemini wants to call a function
        # The response object structure might vary, but typically:
        part = response.parts[0]

        if part.function_call:
            fc = part.function_call
            if fc.name == "visit_website":
                url = fc.args["url"]
                await update.message.reply_text(f"Browsing {url}...")

                # Execute the tool
                try:
                    result = await browser_manager.visit_page(url)
                    content = await browser_manager.get_content()
                    summary = content[:2000] + "..." if len(content) > 2000 else content
                    tool_output = f"{result}\nPage Content Summary: {summary}"
                except Exception as e:
                    tool_output = f"Error: {str(e)}"

                # Send result back to Gemini
                # We need to construct the function response properly
                function_response_part = genai.protos.Part(
                    function_response=genai.protos.FunctionResponse(
                        name="visit_website",
                        response={"result": tool_output}
                    )
                )

                final_response = await chat.send_message_async(
                    genai.protos.Content(parts=[function_response_part])
                )

                await update.message.reply_text(final_response.text)

                # Optionally send screenshot
                screenshot = await browser_manager.take_screenshot()
                if screenshot:
                    await update.message.reply_photo(screenshot)
            else:
                # Handle unknown function calls
                 await update.message.reply_text(f"Gemini tried to call unknown function: {fc.name}")

        else:
            await update.message.reply_text(response.text)

    except Exception as e:
        logger.error(f"Error handling message: {e}")
        await update.message.reply_text("I encountered an error processing your request.")

if __name__ == '__main__':
    try:
        application = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

        async def post_init(app):
            await browser_manager.start()

        async def post_shutdown(app):
            await browser_manager.close()

        application.post_init = post_init
        application.post_shutdown = post_shutdown

        application.add_handler(CommandHandler("start", start))
        application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))

        logger.info("Polling...")
        application.run_polling()
    except Exception as e:
        logger.error(f"Fatal error: {e}")
