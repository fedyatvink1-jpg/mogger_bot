TOKEN = "9088752880:AAG2WZh1LZ-rY-LCXCs8_MZMPCeciOnP3ck"
import json, random, os, threading
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

OWNER_ID = 8667719634

# ===== Flask чтобы Render не убивал бота =====
flask_app = Flask(__name__)

@flask_app.route('/')
def home():
    return "Bot is alive!"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    flask_app.run(host="0.0.0.0", port=port, use_reloader=False)

# ===== МОДЕРАЦИЯ =====
ROLES = {
    "user": 0,
    "helper": 1,
    "curator": 2,
    "moderator_ml": 3,
    "moderator": 4,
    "admin_ml": 5,
    "admin": 6,
    "badmin": 7,
    "coowner": 8,
    "owner": 9,
}

ROLE_NAMES = {
    "helper": "ХЕЛПЕР",
    "curator": "КУРАТОР",
    "moderator_ml": "MODERATOR.ML",
    "moderator": "МОДЕРАТОР",
    "admin_ml": "ADMIN.ML",
    "admin": "АДМИН",
    "badmin": "BADMIN (ГЛ. АДМИН)",
    "coowner": "СОВЛАДЕЛЕЦ",
    "owner": "ВЛАДЕЛЕЦ",
}

try:
    with open("roles.json", "r") as f: user_roles = json.load(f)
except: user_roles = {}

def get_role(uid):
    if uid == OWNER_ID: return "owner"
    return user_roles.get(str(uid), "user")

def get_level(uid):
    return ROLES.get(get_role(uid), 0)

def save_roles():
    with open("roles.json", "w") as f: json.dump(user_roles, f)

def is_top_admin(uid):
    return get_level(uid) >= ROLES["coowner"]

PLAYER_RANKS = {
    "sub3": ("sub3.jpg", "Sub3 💀"),
    "sub5": ("sub5.jpg", "Sub5 😬"),
    "ltn": ("ltn.jpg", "Ltn 😐"),
    "mtn": ("mtn.jpg", "Mtn 😎"),
    "htn": ("htn.jpg", "Htn 🔥"),
    "chad": ("chad.jpg", "Chad 😈"),
    "true_adam": ("true_adam.jpg", "True Adam 👑"),
}
WEIGHTS = [30, 25, 20, 12, 8, 3, 2]

try:
    with open("players.json", "r") as f: player_ranks = json.load(f)
except: player_ranks = {}

def save_players():
    with open("players.json", "w") as f: json.dump(player_ranks, f)

try:
    with open("stats.json", "r") as f: stats = json.load(f)
except: stats = {}

def save_stats():
    with open("stats.json", "w") as f: json.dump(stats, f)

def get_stats(uid):
    return stats.get(str(uid), {"cheekbones": 0, "pampers": 0})

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Привет!\n\n"
        "/pump или просто памп - качать скулы и получить ранг\n"
        "/mystats - мой профиль\n"
        "/topcheek - топ по скулам\n\n"
        "Для модерации:\n"
        "/grant badmin - выдать BAdmin (реплаем)\n"
        "/grant coowner - выдать Совладельца (реплаем)\n"
        "/revoke - забрать модерацию (реплаем)\n\n"
        "Только для Совладельца и Владельца:\n"
        "/GiveRank TrueAdam - выдать ранг (реплаем)\n"
        "/AdminPump - админский пампер (реплаем)"
    )

async def pump(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    rank = random.choices(list(PLAYER_RANKS.keys()), weights=WEIGHTS, k=1)[0]
    player_ranks[str(uid)] = rank
    save_players()
    # теперь памп реально качает скулы
    amount = random.randint(10, 50)
    s = get_stats(uid)
    s["cheekbones"] += amount
    s["pampers"] += 1
    stats[str(uid)] = s
    save_stats()

    photo, caption = PLAYER_RANKS[rank]
    text = f"Твой ранг: {caption}\n\n🦴 +{amount} к скулам!\n🦴 Скулы теперь: {s['cheekbones']}\n💅 Памперов: {s['pampers']}"
    try:
        with open(photo, "rb") as p:
            await update.message.reply_photo(photo=p, caption=text)
    except FileNotFoundError:
        # если фотки нет на GitHub - не падаем, а шлем текстом
        await update.message.reply_text(f"😈 КАЧАЕМ СКУЛЫ...\n\n{text}")

async def grant(update: Update, context: ContextTypes.DEFAULT_TYPE):
    my_level = get_level(update.effective_user.id)
    if my_level < ROLES["moderator"]:
        await update.message.reply_text("❌ Нет прав выдавать модерацию")
        return
    if not update.message.reply_to_message or not context.args:
        await update.message.reply_text(
            "Ответь на сообщение и напиши:\n"
            "/grant helper\n/grant curator\n/grant moderator_ml\n/grant moderator\n"
            "/grant admin_ml\n/grant admin\n/grant badmin\n/grant coowner"
        )
        return
    role = context.args[0].lower()
    if role not in ROLES or role in ["user", "owner"]:
        await update.message.reply_text("Такой модер-роли нет")
        return
    if ROLES[role] >= my_level:
        await update.message.reply_text("❌ Можешь выдавать только ниже себя")
        return
    target = update.message.reply_to_message.from_user
    user_roles[str(target.id)] = role
    save_roles()
    await update.message.reply_text(f"✅ @{target.username} теперь {ROLE_NAMES[role]}")

async def revoke(update: Update, context: ContextTypes.DEFAULT_TYPE):
    my_level = get_level(update.effective_user.id)
    if not update.message.reply_to_message:
        await update.message.reply_text("Ответь на сообщение чела")
        return
    target = update.message.reply_to_message.from_user
    if get_level(target.id) >= my_level:
        await update.message.reply_text("❌ Не можешь снять равного или выше")
        return
    user_roles.pop(str(target.id), None)
    save_roles()
    await update.message.reply_text(f"✅ У @{target.username} забрали модерацию")

async def myrole(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"Твоя модерация: {ROLE_NAMES.get(get_role(update.effective_user.id), 'USER')}")

async def giverank(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_top_admin(update.effective_user.id):
        await update.message.reply_text("❌ Это только для Совладельца и Владельца")
        return
    if not update.message.reply_to_message or not context.args:
        await update.message.reply_text(
            "Ответь на сообщение чела и напиши:\n"
            "/GiveRank Sub3\n/GiveRank Sub5\n/GiveRank Ltn\n/GiveRank Mtn\n/GiveRank Htn\n/GiveRank Chad\n/GiveRank TrueAdam"
        )
        return
    rank_input = context.args[0].lower().replace("trueadam", "true_adam")
    if rank_input not in PLAYER_RANKS:
        await update.message.reply_text("Нет такого ранга. Есть: Sub3, Sub5, Ltn, Mtn, Htn, Chad, TrueAdam")
        return
    target = update.message.reply_to_message.from_user
    player_ranks[str(target.id)] = rank_input
    save_players()
    photo, caption = PLAYER_RANKS[rank_input]
    text = f"👑 Владелец выдал ранг!\n\n@{target.username} теперь: {caption}"
    try:
        with open(photo, "rb") as p:
            await update.message.reply_photo(photo=p, caption=text)
    except FileNotFoundError:
        await update.message.reply_text(text)

async def adminpump(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_top_admin(update.effective_user.id):
        await update.message.reply_text("❌ Админский пампер только у Совладельца и Владельца")
        return
    if not update.message.reply_to_message:
        await update.message.reply_text("Ответь на сообщение чела и напиши /AdminPump")
        return
    target = update.message.reply_to_message.from_user
    giver = update.effective_user
    is_crit = random.random() < 0.15
    amount = 666 if is_crit else 500
    s = get_stats(target.id)
    s["cheekbones"] += amount
    s["pampers"] += 1
    stats[str(target.id)] = s
    save_stats()
    if is_crit:
        await update.message.reply_text(
            f"💅 Был выдан админский пампер!\n\n"
            f"👑 Выдал: @{giver.username}\n"
            f"🎁 Получил: @{target.username}\n\n"
            f"💥 КРИТ!!! КРИТ-ПАМПЕР!!!\n"
            f"🦴 +666 к скулам!\n"
            f"🦴 Скулы теперь: {s['cheekbones']}\n\n"
            f"🎉 ПОЗДРАВЛЯЕМ! Ты получил СЕКРЕТНЫЙ КРИТ-ПАМПЕР!\n"
            f"Это выпадает редко, ты избранный, брад! 👑\n"
            f"Твои скулы теперь режут как бритва."
        )
    else:
        await update.message.reply_text(
            f"💅 Был выдан админский пампер!\n\n"
            f"👑 Выдал: @{giver.username}\n"
            f"🎁 Получил: @{target.username}\n\n"
            f"✨ +500 к скулам!\n"
            f"🦴 Скулы теперь: {s['cheekbones']}\n\n"
            f"🎉 Поздравляем с админским пампером!\n"
            f"Ты получил секретную админскую штуку, её дают только топы."
        )

async def mystats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    s = get_stats(uid)
    staff = ROLE_NAMES.get(get_role(uid), "USER")
    player = PLAYER_RANKS.get(player_ranks.get(str(uid), ""), ("", "Нет ранга, напиши /pump"))[1]
    await update.message.reply_text(
        f"👤 @{update.effective_user.username}\n\n"
        f"🛡️ Модерация: {staff}\n"
        f"⭐ Игрок: {player}\n"
        f"🦴 Скулы: {s['cheekbones']}\n"
        f"💅 Памперов получено: {s['pampers']}"
    )

async def myprofile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await mystats(update, context)

async def topcheek(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not stats:
        await update.message.reply_text("Пока никто не памперен, скулы у всех 0 💀")
        return
    sorted_top = sorted(stats.items(), key=lambda x: x[1]["cheekbones"], reverse=True)[:10]
    text = "🏆 ТОП ПО СКУЛАМ:\n\n"
    for i, (uid, s) in enumerate(sorted_top, 1):
        text += f"{i}. ID {uid} — {s['cheekbones']} скул 💅\n"
    await update.message.reply_text(text)

if __name__ == "__main__":
    t = threading.Thread(target=run_web, daemon=False)
    t.start()

    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("pump", pump))
    app.add_handler(CommandHandler("grant", grant))
    app.add_handler(CommandHandler("revoke", revoke))
    app.add_handler(CommandHandler("myrole", myrole))
    app.add_handler(CommandHandler("GiveRank", giverank))
    app.add_handler(CommandHandler("AdminPump", adminpump))
    app.add_handler(CommandHandler("mystats", mystats))
    app.add_handler(CommandHandler("myprofile", myprofile))
    app.add_handler(CommandHandler("topcheek", topcheek))
    # ВОТ ЭТО ГЛАВНОЕ - теперь работает и просто слово "памп" без слеша
    app.add_handler(MessageHandler(filters.Regex(r'(?i)^(памп|pump|качай|качаю скулы)$'), pump))
    app.run_polling()
