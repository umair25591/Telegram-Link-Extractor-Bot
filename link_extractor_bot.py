import re
import io
import os
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

load_dotenv()
BOT_TOKEN = os.environ.get('SAVER_BOT_TOKEN')
user_links = {}

print("Using token:", BOT_TOKEN)

def extract_links(text):
    if text is None:
        return []
    url_pattern = r'https?://[^\s<>"]+|www\.[^\s<>"]+'
    return re.findall(url_pattern, text)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Assalam-o-Alaikum! Main aapka Link Saver Bot hoon.\n\n"
        "Aap mujhe koi bhi message forward karein, main us mein se links nikaal kar save kar lunga.\n\n"
        "Jab aap saare links jama kar lein, to file banane ke liye /createfile command istemal karein."
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    message_text = update.message.text
    
    links = extract_links(message_text)
    
    if links:
        if user_id not in user_links:
            user_links[user_id] = []
        
        user_links[user_id].extend(links)
        
        await update.message.reply_text(f"✅ {len(links)} link(s) save ho gaye hain.")

async def create_file_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    
    if user_id in user_links and user_links[user_id]:
        keyboard = [
            [InlineKeyboardButton("Haan, bana do 👍", callback_data='create_confirm')],
            [InlineKeyboardButton("Nahi, cancel karo 👎", callback_data='create_cancel')],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text("Kya main in sab links ki .txt file bana dun?", reply_markup=reply_markup)
    else:
        await update.message.reply_text("❌ Aapne abhi tak koi link save nahin kiya.")

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    
    if query.data == 'create_confirm':
        if user_id in user_links and user_links[user_id]:
            file_content = "\n".join(user_links[user_id])
            file_data = io.BytesIO(file_content.encode('utf-8'))
            
            file_data.name = 'links.txt'
            
            await context.bot.send_document(chat_id=user_id, document=file_data, caption="Yeh rahe aapke links.")
            
            await query.edit_message_text(text="✅ File ban gayi hai. Aapke purane links ab reset ho gaye hain.")
            
            del user_links[user_id]
        else:
            await query.edit_message_text(text="❌ Lagta hai links pehle hi clear ho chuke hain.")

    elif query.data == 'create_cancel':
        if user_id in user_links:
            del user_links[user_id]
        await query.edit_message_text(text="❌ Operation cancel kar diya gaya hai. Aapke links reset ho gaye hain.")


if __name__ == '__main__':
    print("Bot start ho raha hai...")
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler('start', start_command))
    app.add_handler(CommandHandler('createfile', create_file_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(CallbackQueryHandler(button_callback))

    print("Bot ab online hai. Press Ctrl+C to stop.")
    app.run_polling()