from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters

from config import TOKEN, ADMIN_ID
import database
import random
from PIL import Image, ImageDraw
from datetime import datetime
import os

TOKEN = "8751979943:AAGBJUWw5QtrLEs5Dmt4eB7_T3DA2TvMXn4"

ADMIN_ID = 7853887140  # your Telegram user ID

UPI_ID = "7908684711@fam"

import sqlite3

conn = sqlite3.connect("bot.db", check_same_thread=False)
cursor = conn.cursor()

# Users table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    name TEXT,
    username TEXT,
    phone TEXT,
    balance INTEGER DEFAULT 0,
    is_banned INTEGER DEFAULT 0
)
""")

# Stock table
cursor.execute("""
CREATE TABLE IF NOT EXISTS stock (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT,
    data TEXT
)
""")

conn.commit()

# ---------------- INVOICE SYSTEM ----------------
def create_invoice(user_name, user_id, product, amount, data):
    width, height = 900, 600

    # 🌑 Black background
    img = Image.new("RGB", (width, height), color=(12, 12, 12))
    draw = ImageDraw.Draw(img)

    # 🎨 Colors
    gold = (212, 175, 55)
    soft_gold = (180, 150, 40)
    white = (230, 230, 230)

    # 🆔 Order ID
    order_id = random.randint(1800, 1900)

    # 📅 Date
    now = datetime.now().strftime("%d-%m-%Y %H:%M")

    # 🟨 Outer border
    draw.rectangle([(15, 15), (885, 585)], outline=gold)

    # ✨ Inner box
    draw.rectangle([(30, 80), (870, 560)], outline=soft_gold)

    # 🏷 Title
    draw.text((330, 30), "ARPAN MODX 8 LEVEL STORE BOT", fill=gold)

    # 📦 Details
    draw.text((80, 180), f"Name     : {user_name}", fill=white)
    draw.text((80, 230), f"User ID  : {user_id}", fill=white)
    draw.text((80, 280), f"Product  : {product}", fill=white)
    draw.text((80, 330), f"Amount   : ₹{amount}", fill=white)
    draw.text((80, 380), f"Data     : {data}", fill=(160,160,160))
    draw.text((80, 430), f"Date     : {now}", fill=white)

    # ✅ Status
    draw.text((80, 500), "Status : SUCCESS", fill=gold)

    # 💎 Footer
    draw.text((500, 550), "Premium Service 💎", fill=soft_gold)

    # Save invoice
    file_path = f"invoice_{user_id}.png"
    img.save(file_path)

    return file_path
    
# ---------------- ADMIN CHECK ----------------
def is_admin(user_id):
    return user_id == ADMIN_ID

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    contact_button = KeyboardButton("📱 Share Number", request_contact=True)
    keyboard = [[contact_button]]
    await update.message.reply_text(
        "🔐 Please verify your number",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )

# Contact handler
async def contact_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    contact = update.message.contact
    # Store in DB
    database.cursor.execute(
        "INSERT OR IGNORE INTO users (user_id, name, username, phone) VALUES (?, ?, ?, ?)",
        (user.id, user.first_name, user.username, contact.phone_number)
    )
    database.conn.commit()
    
    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=f"🆕 New User\nName: {user.first_name}\n@{user.username}\nID: {user.id}\nPhone: {contact.phone_number}"
    )

    await update.message.reply_photo(
        photo="https://via.placeholder.com/500x300.png?text=WELCOME",
        caption="🎉 Welcome to Premium Store Bot 💎"
    )

    await show_main_menu(update)

# ---------------- MAIN MENU ----------------
async def show_main_menu(update):
    keyboard = [
        ["8 LEVEL ID", "ADD FUNDS"],
        ["BALANCE", "OWNER DETAILS"],
        ["HOW IT WORKS", "PROFILE"]
    ]

    await update.message.reply_text(
        "🏠 Main Menu",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )

# ---------------- MENU HANDLER ----------------
async def menu_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    user = update.effective_user

    # Check verification
    database.cursor.execute("SELECT phone, is_banned FROM users WHERE user_id=?", (user.id,))
    data = database.cursor.fetchone()

    if not data:
        await update.message.reply_text("❌ Please verify first using /start")
        return

    if data[1] == 1:
        await update.message.reply_text("🚫 You are banned")
        return

    # 8 LEVEL ID
    if text == "8 LEVEL ID":
        keyboard = [
            ["FACEBOOK ID", "TWITTER ID"],
            ["GOOGLE ID", "GUEST ID"],
            ["⬅️ BACK"]
        ]
        await update.message.reply_text(
            "🛒 Choose ID\nFacebook/Twitter/Google = ₹25\nGuest = ₹20",
            reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        )

    # ADD FUNDS
    elif text == "ADD FUNDS":
        await update.message.reply_photo(
            photo="https://api.qrserver.com/v1/create-qr-code/?size=500x500&margin=30&color=1a1a1a&bgcolor=f5f5f5&data=upi://pay?pa=7908684711@fam&pn=ARPAN&cu=INR",
            caption=(
                "💎 ADD FUNDS\n\n"
                "👤 Name: ARPAN MODX\n"
                "🏦 UPI: 7908684711@fam\n\n"
                "📌 Scan & Pay\n"
                "📤 Send Screenshot + Amount\n\n"
                "⚡ Instant | Secure"
            )
        )
        context.user_data["payment"] = True
          # PURCHASE
    
    # BALANCE
    elif text == "BALANCE":
        database.cursor.execute("SELECT balance FROM users WHERE user_id=?", (user.id,))
        bal = database.cursor.fetchone()[0]
        await update.message.reply_text(f"💰 Balance: ₹{bal}")

    # PROFILE
    elif text == "PROFILE":
        database.cursor.execute("SELECT balance, phone FROM users WHERE user_id=?", (user.id,))
        bal, phone = database.cursor.fetchone()
        await update.message.reply_text(
            f"👤 {user.first_name}\nID: {user.id}\nPhone: {phone}\nBalance: ₹{bal}"
        )

    # OWNER DETAILS
   elif text == "OWNER DETAILS":
    keyboard = [
        [InlineKeyboardButton("📢 Join Channel", url="https://t.me/+qWBcAAqb33Q3MmE1")],
        [InlineKeyboardButton("⬅️ BACK", callback_data="BACK")]
    ]
    await update.message.reply_text(
        "👑 Owner Details\n\nName: Your Name\nContact: @ARPANMODX",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

    # HOW IT WORKS
    elif text == "HOW IT WORKS":
        await update.message.reply_text(
            "ℹ️ How It Works:\n\n"
            "1. Add funds using UPI 💰\n"
            "2. Wait for admin approval ✅\n"
            "3. Buy IDs from store 🛒\n"
            "4. Get instant delivery ⚡\n\n"
            "Simple & Fast 🚀"
        )

# PURCHASE
# PURCHASE
    elif text in ["FACEBOOK ID", "TWITTER ID", "GOOGLE ID", "GUEST ID"]:
        price = 20 if text == "GUEST ID" else 25
        # rest of code indented 4 more spaces here

    # 🔎 Check balance
    database.cursor.execute("SELECT balance FROM users WHERE user_id=?", (user.id,))
    bal = database.cursor.fetchone()[0]

    if bal < price:
        await update.message.reply_text("❌ Insufficient balance")
        return

    # 📦 Get stock
    database.cursor.execute("SELECT id, data FROM stock WHERE type=? LIMIT 1", (text,))
    item = database.cursor.fetchone()

    if not item:
        await update.message.reply_text("❌ Out of stock")
        return

    stock_id, data = item

    # 💰 Deduct balance + delete stock
    database.cursor.execute(
        "UPDATE users SET balance = balance - ? WHERE user_id=?",
        (price, user.id)
    )
    database.cursor.execute("DELETE FROM stock WHERE id=?", (stock_id,))
    database.conn.commit()

    # 🧾 Invoice
    invoice_caption = (
        "🧾 ARPAN MODX 8 LEVEL ID STORE BOT\n\n"
        f"👤 User: {user.first_name}\n"
        f"🆔 ID: {user.id}\n"
        f"📦 Product: {text}\n"
        f"💰 Amount: ₹{price}\n"
        f"🔑 Data: {data}\n\n"
        "✅ Status: SUCCESS"
    )

    # ✅ CORRECT FUNCTION CALL
    file_path = create_invoice(
        user.first_name,
        user.id,
        text,
        price,
        data
    )

    # Send to user
    with open(file_path, "rb") as photo:
        await update.message.reply_photo(
            photo=photo,
            caption=invoice_caption
        )

    # Send to admin
    with open(file_path, "rb") as photo:
        await context.bot.send_photo(
            chat_id=ADMIN_ID,
            photo=photo,
            caption="🛒 NEW PURCHASE\n\n" + invoice_caption
        )

    # Delete file after send
    os.remove(file_path)

# ---------------- PAYMENT ----------------
async def payment_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if "payment" not in context.user_data:
        return

    # Step 1: Screenshot
    if update.message.photo:
        context.user_data["ss"] = update.message.photo[-1].file_id
        await update.message.reply_text("✅ Screenshot received.\nNow send amount.")
        return

    # Step 2: Amount
    if update.message.text:
        if "ss" not in context.user_data:
            await update.message.reply_text("❌ Send screenshot first")
            return

        amount = update.message.text

        await context.bot.send_photo(
            chat_id=ADMIN_ID,
            photo=context.user_data["ss"],
            caption=(
                f"💰 PAYMENT REQUEST\n\n"
                f"👤 Name: {user.first_name}\n"
                f"🆔 ID: {user.id}\n"
                f"💵 Amount: ₹{amount}"
            ),
            reply_markup=ReplyKeyboardMarkup(
                [
                    [f"APPROVE {user.id} {amount}"],
                    [f"REJECT {user.id}"]
                ],
                resize_keyboard=True
            )
        )

        await update.message.reply_text("⏳ Sent to admin")
        context.user_data.clear()


# ---------------- INVOICE FUNCTION ----------------
def create_invoice(user_id, amount):
    width, height = 900, 550
    img = Image.new("RGB", (width, height), color=(10, 10, 10))  # deep black
    draw = ImageDraw.Draw(img)

    # 🎨 Gold color
    gold = (212, 175, 55)
    white = (240, 240, 240)

    # 🆔 Order ID (1800–1900)
    order_id = random.randint(1800, 1900)

    # 📅 Date
    now = datetime.now().strftime("%d-%m-%Y %H:%M")

    # 🟨 Border (premium look)
    draw.rectangle([(20, 20), (880, 530)], outline=gold, width=3)

    # 🏷 Title
    draw.text((300, 40), "ARPAN MODX 8 LEVEL ID STORE BOT", fill=gold)

    # 📦 Details
    draw.text((80, 150), f"Order ID : #{order_id}", fill=gold)
    draw.text((80, 210), f"User ID  : {user_id}", fill=white)
    draw.text((80, 260), f"Amount   : ₹{amount}", fill=white)
    draw.text((80, 310), f"Date     : {now}", fill=white)

    # ✅ Status
    draw.text((80, 400), "Status : SUCCESS", fill=gold)

    # 💎 Footer
    draw.text((80, 470), "Thank you for your purchase 💎", fill=gold)

    file_path = f"invoice_{user_id}.png"
    img.save(file_path)

    return file_path
# ---------------- ADMIN ACTIONS ----------------
async def admin_actions(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if not is_admin(user.id):
        return

    text = update.message.text

    # ✅ APPROVE
    if text.startswith("APPROVE"):
        try:
            _, user_id, amount = text.split()
            user_id = int(user_id)
            amount = int(amount)

            # Add balance
            database.cursor.execute(
                "UPDATE users SET balance = balance + ? WHERE user_id=?",
                (amount, user_id)
            )
            database.conn.commit()

            # Create invoice
            file_path = create_invoice(user_id, amount)

            # Send invoice
            with open(file_path, "rb") as photo:
                await context.bot.send_photo(
                    chat_id=user_id,
                    photo=photo,
                    caption="💎 Payment Successful"
                )

            os.remove(file_path)

            await update.message.reply_text("✅ Approved")

        except:
            await update.message.reply_text("❌ Error")

    # ❌ REJECT
    elif text.startswith("REJECT"):
        try:
            _, user_id = text.split()
            user_id = int(user_id)

            await context.bot.send_message(
                chat_id=user_id,
                text="❌ Payment rejected"
            )

            await update.message.reply_text("❌ Rejected")

        except:
            await update.message.reply_text("❌ Error")

# ---------------- ADMIN ----------------
async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return

    keyboard = [
        ["ADD STOCK", "ADD BALANCE"],
        ["BAN USER", "UNBAN USER"],
        ["BROADCAST"]
    ]

    await update.message.reply_text("Admin Panel", reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))

async def admin_actions(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if not is_admin(user.id):
        return

    text = update.message.text

    if text.startswith("FACEBOOK ID"):
        _, data = text.split(" ", 1)
        database.cursor.execute("INSERT INTO stock (type, data) VALUES (?, ?)", ("FACEBOOK ID", data))
        database.conn.commit()
        await update.message.reply_text("Stock added")
        
async def admin_actions(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if not is_admin(user.id):
        return

    text = update.message.text

    # =========================
    # ✅ APPROVE PAYMENT
    # =========================
    if text.startswith("APPROVE"):
        try:
            _, user_id, amount = text.split()
            user_id = int(user_id)
            amount = int(amount)

            database.cursor.execute(
                "UPDATE users SET balance = balance + ? WHERE user_id=?",
                (amount, user_id)
            )
            database.conn.commit()

            await context.bot.send_photo(
                chat_id=user_id,
                photo="https://via.placeholder.com/500x300.png?text=PAYMENT+SUCCESS",
                caption=(
                    "🧾 PAYMENT INVOICE\n\n"
                    f"👤 User ID: {user_id}\n"
                    f"💰 Amount: ₹{amount}\n\n"
                    "✅ Status: SUCCESS"
                )
            )

            await update.message.reply_text("✅ Payment Approved")

        except:
            await update.message.reply_text("❌ Error approving")

    # =========================
    # ❌ REJECT PAYMENT
    # =========================
    elif text.startswith("REJECT"):
        try:
            _, user_id = text.split()
            user_id = int(user_id)

            await context.bot.send_message(
                chat_id=user_id,
                text="❌ Your payment was rejected. Contact admin."
            )

            await update.message.reply_text("❌ Payment Rejected")

        except:
            await update.message.reply_text("❌ Error rejecting")

    # =========================
    # 📦 ADD STOCK (ALL TYPES)
    # =========================
    elif text.startswith(("FACEBOOK ID", "TWITTER ID", "GOOGLE ID", "GUEST ID")):
        try:
            parts = text.split(" ", 2)

            stock_type = parts[0] + " " + parts[1]   # FACEBOOK ID
            data = parts[2]                          # user:pass

            database.cursor.execute(
                "INSERT INTO stock (type, data) VALUES (?, ?)",
                (stock_type, data)
            )
            database.conn.commit()

            await update.message.reply_text(f"✅ {stock_type} Stock Added")

        except:
            await update.message.reply_text(
                "❌ Format error\nExample:\nFACEBOOK ID user:pass"
            )

    # =========================
    # 🚫 BAN USER
    # =========================
    elif text.startswith("BAN"):
        try:
            _, user_id = text.split()
            database.cursor.execute(
                "UPDATE users SET is_banned=1 WHERE user_id=?",
                (int(user_id),)
            )
            database.conn.commit()

            await update.message.reply_text("🚫 User Banned")

        except:
            await update.message.reply_text("❌ Error banning")

    # =========================
    # ✅ UNBAN USER
    # =========================
    elif text.startswith("UNBAN"):
        try:
            _, user_id = text.split()
            database.cursor.execute(
                "UPDATE users SET is_banned=0 WHERE user_id=?",
                (int(user_id),)
            )
            database.conn.commit()

            await update.message.reply_text("✅ User Unbanned")

        except:
            await update.message.reply_text("❌ Error unbanning")

    # =========================
    # 📢 BROADCAST
    # =========================
    elif text.startswith("BROADCAST"):
        try:
            msg = text.replace("BROADCAST ", "")

            database.cursor.execute("SELECT user_id FROM users")
            users = database.cursor.fetchall()

            for u in users:
                try:
                    await context.bot.send_message(chat_id=u[0], text=msg)
                except:
                    pass

            await update.message.reply_text("📢 Broadcast Sent")

        except:
            await update.message.reply_text("❌ Broadcast error")
# ---------------- MAIN ----------------
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.CONTACT, contact_handler))

    app.add_handler(CommandHandler("admin", admin_panel))

    app.add_handler(MessageHandler(filters.PHOTO | filters.TEXT, payment_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, menu_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, admin_actions))

    print("Bot running...")
    app.run_polling()

if __name__ == "__main__":
    main()