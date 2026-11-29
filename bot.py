import os, random, json, asyncio
asyncio.set_event_loop(asyncio.new_event_loop())
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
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

    if os.path.exists("welcome.jpg"):
        await update.message.reply_photo(photo=open("welcome.jpg","rb"), caption=text)
    else:
        await update.message.reply_text(text)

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

app.run_polling()
