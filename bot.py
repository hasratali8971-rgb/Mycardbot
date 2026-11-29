import os, random, json, asyncio
asyncio.set_event_loop(asyncio.new_event_loop())
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = "9061190657:AAEXgZc89XTpQnMnX3LjrYauFLClrAdcZxE"
GROUP_ID = -1004339278784
OWNER_ID = 6348656758
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is alive!")
    def log_message(self, format, *args):
        return

def keep_alive():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

keep_alive()
def get_cards():
    cards = []
    if not os.path.exists("photos"):
        os.makedirs("photos")
    for f in os.listdir("photos"):
        if f.endswith(".jpg") or f.endswith(".png"):
            try:
                name, rarity = f.rsplit(".",1)[0].rsplit("_",1)
                cards.append({"file": f, "name": name.strip(), "rarity": rarity.strip()})
            except:
                pass
    return cards

global_drop = None
user_cards = {}
if os.path.exists("data.json"):
    user_cards = json.load(open("data.json"))

def save():
    json.dump(user_cards, open("data.json","w"))
# ===== NEW COMMANDS =====
import time

# Coins ke liye alag file
coins = {}
if os.path.exists("coins.json"):
    try:
        coins = json.load(open("coins.json"))
    except:
        coins = {}

def save_coins():
    json.dump(coins, open("coins.json", "w"))

def get_coins(uid):
    return coins.get(str(uid), {}).get("coins", 0)

def add_coins(uid, amount):
    uid = str(uid)
    if uid not in coins:
        coins[uid] = {"coins": 0, "last_daily": 0}
    coins[uid]["coins"] = coins[uid].get("coins", 0) + amount
    save_coins()

async def profile(update: Update, context):
    user = update.effective_user
    uid = str(user.id)
    my_cards = user_cards.get(uid, [])
    if isinstance(my_cards, dict):
        my_cards = my_cards.get("cards", [])
    await update.message.reply_text(f"👤 PROFILE\n\nName: {user.first_name}\nID: {user.id}\n🃏 Cards: {len(my_cards)}\n🪙 Coins: {get_coins(uid)}\n\n/deck - apne cards dekho")

async def balance(update: Update, context):
    uid = update.effective_user.id
    await update.message.reply_text(f"🪙 BALANCE\n\nTere paas {get_coins(uid)} coins hai.\n/daily likh ke roz 100 coins le.")

async def daily(update: Update, context):
    uid = str(update.effective_user.id)
    now = int(time.time())
    if uid not in coins:
        coins[uid] = {"coins": 0, "last_daily": 0}
    last = coins[uid].get("last_daily", 0)
    if now - last < 86400:
        hrs = int((86400 - (now - last)) / 3600)
        await update.message.reply_text(f"⏳ Daily pehle hi le liya hai!\n{hrs} ghante baad fir try kar.")
        return
    coins[uid]["coins"] = coins[uid].get("coins", 0) + 100
    coins[uid]["last_daily"] = now
    save_coins()
    await update.message.reply_text("🎁 DAILY REWARD!\n\n+100 coins mil gaye!\nKal fir aana.")

async def leaderboard(update: Update, context):
    if not user_cards:
        await update.message.reply_text("Abhi kisi ke paas card nahi hai.")
        return
    sorted_users = sorted(user_cards.items(), key=lambda x: len(x[1]) if isinstance(x[1], list) else 0, reverse=True)[:10]
    text = "🏆 LEADERBOARD - Top Collectors\n\n"
    for i, (uid, cards) in enumerate(sorted_users, 1):
        count = len(cards) if isinstance(cards, list) else 0
        text += f"{i}. User {uid} - {count} cards\n"
    await update.message.reply_text(text)

async def search(update: Update, context):
    if not context.args:
        await update.message.reply_text("Use: /search <naam>\nExample: /search Goku")
        return
    query = " ".join(context.args).lower()
    cards = get_cards()
    found = [c for c in cards if query in c.get("name", "").lower()]
    if not found:
        await update.message.reply_text(f"'{query}' naam ka card nahi mila.")
        return
    text = "🔍 SEARCH RESULT:\n\n"
    for c in found:
        text += f"• {c.get('name')} - {c.get('rarity')}\n"
    await update.message.reply_text(text)

async def help_cmd(update: Update, context):
    await update.message.reply_text("✨ COMMANDS:\n\n/drop - Naya Card\n/claim - Card Claim Karo\n/deck - Apna Collection\n/cardlist - Saare Cards\n/profile - Apni Profile\n/balance - Coins Dekho\n/daily - Daily Reward\n/leaderboard - Top Users\n/search <naam> - Card Search\n/gift - Card Gift Karo\n/trade - Card Trade Karo")

async def gift(update: Update, context):
    await update.message.reply_text("🎁 GIFT\n\nKisi ko gift dene ke liye uske message pe reply karke likho:\n/gift\n\nYe feature jaldi hi full on hoga, abhi /deck se apne cards dekho.")

async def trade(update: Update, context):
    await update.message.reply_text("🔄 TRADE\n\nTrade karne ke liye:\n1. Group me apna card batao\n2. Dusra banda haan bole to dono /gift karo\n\nJaldi hi auto-trade system aa jayega!")
# ========== WELCOME MSG ==========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = update.effective_user.first_name
    text = f"""🎴 WELCOME TO MY CARD BOT 🎴

Hey ~ {name} ! 👋

Hindi: My Card ki duniya me tera swagat hai!
English: Welcome to the world of My Card!

Hindi: Yahan tu apne favourite anime characters ke rare cards collect kar sakta hai.
English: Here you can collect rare cards of your favourite anime characters.

━━━━━━━━━━━━━━━━━━━
✨ COMMANDS:

🎴 /drop - Naya Card Drop Karo / Type /drop to get a new card
⚡ /claim - Card Ko Claim Karo / Type /claim to claim the card
💼 /deck - Apna Collection Dekho / To see your collection
📋 /cardlist - Saare Cards Dekho / To see all cards

━━━━━━━━━━━━━━━━━━━
⭐ RARITY:
Divine - Sabse Rare & Powerful
Elite - Rare & Strong
Rare - Common but Cool

━━━━━━━━━━━━━━━━━━━
⏰ AUTO DROP:
Hindi: Har din group me ek card apne aap drop hoga!
English: Every day one card will auto-drop in group!

━━━━━━━━━━━━━━━━━━━
👑 OWNER:- @Saifsheikh68
💬 SUPPORT:- @Saifsheikh68

Ab der kis baat ki? /drop likh aur apna pehla card claim kar! 🎉"""
    keyboard = [
            [InlineKeyboardButton("➕ Add Group", url="https://t.me/My_card_ai_555_bot?startgroup=true")],
            [InlineKeyboardButton("👥 Join Group", url="https://t.me/aliillahi9")],
            [InlineKeyboardButton("❓ Help", callback_data="help")],
            [InlineKeyboardButton("🌐 Open App", web_app=WebAppInfo(url="https://hasratali.github.io/my-webapp/"))]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    if os.path.exists("welcome.jpg"):
            await update.message.reply_photo(photo=open("welcome.jpg", "rb"), caption=text, reply_markup=reply_markup)
    else:
            await update.message.reply_text(text, reply_markup=reply_markup)

# ========== DROP ==========
async def drop_card(chat_id, context, title="🎴 NEW DROP!"):
    global global_drop
    cards = get_cards()
    if not cards:
        return
    card = random.choice(cards)
    global_drop = {"chat_id": chat_id, "name": card["name"], "rarity": card["rarity"], "claimed": False}
    btn = [[InlineKeyboardButton("🎴 CLAIM", callback_data="claim")]]
    await context.bot.send_photo(chat_id=chat_id, photo=open(f"photos/{card['file']}", "rb"),
        caption=f"{title}\n\n👤 Name: {card['name']}\n⭐ Rarity: {card['rarity']}\n\nJaldi CLAIM dabao!",
        reply_markup=InlineKeyboardMarkup(btn))

async def drop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        await update.message.reply_text("❌ Manual /drop BAND hai! Sirf AUTOMATIC drop hoga.")
        return
    await drop_card(update.effective_chat.id, context, "🎴 OWNER DROP!")

async def claim(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global global_drop
    q = update.callback_query
    await q.answer()
    if not global_drop or global_drop["claimed"]:
        await q.answer("Already claimed!", show_alert=True)
        return
    uid = str(q.from_user.id)
    name = q.from_user.first_name
    user_cards.setdefault(uid, []).append(global_drop)
    save()
    global_drop["claimed"] = True
    await q.edit_message_caption(caption=f"✅ Claimed by {name}!\n🎴 {global_drop['name']} | ⭐ {global_drop['rarity']}")

async def cardlist(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cards = get_cards()
    txt = f"📋 Total Cards: {len(cards)}\n\n"
    for c in cards:
        txt += f"- {c['name']} | {c['rarity']}\n"
    await update.message.reply_text(txt)

# ========== PROFESSIONAL PHOTO WALA DECK - UNIQUE ==========
async def mycards(update: Update, context: ContextTypes.DEFAULT_TYPE):
    from PIL import Image, ImageDraw, ImageFont
    uid = str(update.effective_user.id)
    name = update.effective_user.first_name
    my = user_cards.get(uid, [])

    if not my:
        await update.message.reply_text("💼 Tera Deck khaali hai!\n\nPehle /drop karke CLAIM dabao, fir tera Deck banega!")
        return

    divine = sum(1 for c in my if c['rarity'].lower() == 'divine')
    elite = sum(1 for c in my if c['rarity'].lower() == 'elite')
    rare = len(my) - divine - elite

    if len(my) >= 20:
        rank = "👑 MYTHIC KING"
    elif len(my) >= 10:
        rank = "🔥 LEGEND"
    elif len(my) >= 5:
        rank = "⚡ PRO HUNTER"
    else:
        rank = "🌱 NEW HUNTER"

    W, H = 1080, 1350
    img = Image.new("RGB", (W, H), (10, 10, 25))
    draw = ImageDraw.Draw(img)
    draw.rectangle([15, 15, W-15, H-15], outline=(255, 215, 0), width=6)
    draw.rectangle([30, 30, W-30, H-30], outline=(150, 0, 255), width=2)

    try:
        font_big = ImageFont.truetype("/system/fonts/DroidSans-Bold.ttf", 70)
        font_med = ImageFont.truetype("/system/fonts/DroidSans-Bold.ttf", 45)
        font_small = ImageFont.truetype("/system/fonts/DroidSans.ttf", 38)
    except:
        font_big = ImageFont.load_default()
        font_med = font_big
        font_small = font_big

    draw.text((60, 60), "🎴 MY CARD", fill=(255, 215, 0), font=font_big)
    draw.text((60, 160), f"👑 {name.upper()}'S DECK", fill=(255,255,255), font=font_med)
    draw.text((60, 230), rank, fill=(0, 255, 200), font=font_med)
    draw.text((60, 300), f"Total: {len(my)} | Divine: {divine} | Elite: {elite} | Rare: {rare}", fill=(200,200,200), font=font_small)

    y = 400
    all_cards = {c['name']: c for c in get_cards()}
    shown = 0
    for c in my[:3]:
        if c['name'] in all_cards:
            try:
                card_img = Image.open(f"photos/{all_cards[c['name']]['file']}").convert("RGB")
                card_img = card_img.resize((280, 280))
                img.paste(card_img, (60 + shown*320, y))
                draw.text((60 + shown*320, y+290), f"{c['name']}", fill=(255,255,255), font=font_small)
                draw.text((60 + shown*320, y+330), f"{c['rarity']}", fill=(255,215,0), font=font_small)
                shown += 1
            except:
                pass

    y2 = 820
    draw.text((60, y2), "📋 FULL COLLECTION:", fill=(255,215,0), font=font_med)
    y2 += 70
    for c in my:
        emoji = "👑" if c['rarity'].lower()=="divine" else "⚡" if c['rarity'].lower()=="elite" else "⭐"
        draw.text((60, y2), f"{emoji} {c['name']}  -  {c['rarity']}", fill=(255,255,255), font=font_small)
        y2 += 50
        if y2 > H-80:
            break

    img.save("deck_temp.jpg")

    caption = f"""💼 {name}'s PROFESSIONAL DECK 💼

👑 Rank: {rank}
🎴 Total: {len(my)} Cards
👑 Divine: {divine} | ⚡ Elite: {elite} | ⭐ Rare: {rare}

━━━━━━━━━━━━
🏆 Keep collecting to become MYTHIC KING!
"""

    await update.message.reply_photo(photo=open("deck_temp.jpg","rb"), caption=caption)

# ========== AUTO DROP ==========
async def auto_drop_loop(app):
    while True:
        await asyncio.sleep(86400)
        try:
            await drop_card(GROUP_ID, app.bot, "🎴 AUTO DROP!")
        except Exception as e:
            print(e)

async def post_init(app):
    asyncio.create_task(auto_drop_loop(app))

app = (
    ApplicationBuilder()
    .token(TOKEN)
    .post_init(post_init)
    .build()
)
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("drop", drop))
app.add_handler(CommandHandler("cardlist", cardlist))
app.add_handler(CommandHandler("mycards", mycards))
app.add_handler(CommandHandler("deck", mycards))
app.add_handler(CallbackQueryHandler(claim, pattern="claim"))

app.add_handler(CommandHandler("profile", profile))
app.add_handler(CommandHandler("balance", balance))
app.add_handler(CommandHandler("daily", daily))
app.add_handler(CommandHandler("leaderboard", leaderboard))
app.add_handler(CommandHandler("search", search))
app.add_handler(CommandHandler("help", help_cmd))
app.add_handler(CommandHandler("gift", gift))
app.add_handler(CommandHandler("trade", trade))

app.run_polling()
