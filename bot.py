import telebot
import random
import time
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

bot = telebot.TeleBot("9088752880:AAG2WZh1LZ-rY-LCXCs8_MZMPCeciOnP3ck")
OWNER_ID = 8667719634

users = {}
roles = {}
last_pump = {}
boosts = {}

LEVELS = {"user":0,"helper":1,"moderator":2,"curator":3,"junior_admin":4,"admin":5,"senior_admin":6,"coowner":7,"owner":8}
ROLE_NAMES = {"helper":"Хелпер","moderator":"Модератор","curator":"Куратор","junior_admin":"Младший админ","admin":"Админ","senior_admin":"Старший админ","coowner":"Совладелец","owner":"Владелец"}

# --- МАГАЗИН ЛУКСМАКСИНГА (только безопасное) ---
# название, цена, буст к скулам в игре, описание
SHOP = [
    ("💧 Вода", 5, 2.0, "Пьёшь воду в игре"),
    ("😴 Сон", 10, 4.0, "Выспался в игре + отдых"),
    ("🧴 Уход за кожей", 15, 6.0, "Умылся + крем в игре"),
    ("🧴 Солнцезащита", 15, 6.0, "SPF в игре"),
    ("💪 Спорт", 20, 8.0, "Тренировка в игре"),
    ("🧍 Осанка", 20, 8.0, "Спина прямая в игре"),
    ("💇 Стрижка", 25, 10.0, "Новая стрижка в игре"),
    ("🪥 Зубы", 25, 10.0, "Чистые зубы в игре"),
    ("👔 Стиль", 30, 12.0, "Одежда по стилю в игре"),
    ("✂️ Брови", 30, 12.0, "Аккуратные брови в игре"),
]

def get_user(u):
    if u.id not in users:
        users[u.id] = {"name": u.first_name, "skuly": 0.0, "hits": 0, "warns": 0}
    if u.id not in boosts:
        boosts[u.id] = {"title": ""}
    return users[u.id]

def get_role(uid):
    if uid == OWNER_ID: return "owner"
    return roles.get(uid, "user")
def get_level(uid): return LEVELS[get_role(uid)]

def get_rank(s):
    if s < 20: return "F-Тир"
    if s < 50: return "D-Тир"
    if s < 100: return "C-Тир"
    if s < 200: return "B-Тир"
    if s < 350: return "A-Тир"
    if s < 600: return "S-Тир"
    return "SS-Тир 🗿"

def main_menu():
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton("🗿 Качать", callback_data="pump"),
        InlineKeyboardButton("👤 Профиль", callback_data="profile"),
        InlineKeyboardButton("🏆 Тир-лист / Топ", callback_data="top"),
        InlineKeyboardButton("🛒 Магазин / Луксмаксинг", callback_data="shop"),
    )
    return kb

def shop_menu():
    kb = InlineKeyboardMarkup(row_width=1)
    for i, (name, price, boost, desc) in enumerate(SHOP):
        kb.add(InlineKeyboardButton(f"{name} — {price} скул (+{boost})", callback_data=f"buy_{i}"))
    kb.add(InlineKeyboardButton("⬅️ Назад", callback_data="menu"))
    return kb

def do_pump(user_obj):
    uid = user_obj.id
    u = get_user(user_obj)
    now = time.time()
    if uid in last_pump and now - last_pump[uid] < 20:
        return f"⏳ Подожди ещё {int(20 - (now - last_pump[uid]))} сек"
    last_pump[uid] = now
    u["hits"] += 1
    gain = round(random.uniform(0.38, 1.50), 2)
    is_crit = (u["hits"] % 5 == 0)
    if is_crit:
        gain = round(gain + 5, 2)
        u["skuly"] = round(u["skuly"] + gain, 2)
        return f"💥 КРИТ! +{gain} скул!\nВсего: {u['skuly']} | {get_rank(u['skuly'])}"
    u["skuly"] = round(u["skuly"] + gain, 2)
    return f"🗿 +{gain} скул\nВсего: {u['skuly']} | До крита: {5 - u['hits'] % 5} | {get_rank(u['skuly'])}"

def profile_text(user_obj):
    u = get_user(user_obj)
    role = ROLE_NAMES.get(get_role(user_obj.id), "Юзер")
    title = f"\nТитул: {boosts[user_obj.id]['title']}" if boosts[user_obj.id]["title"] else ""
    return f"👤 {u['name']}{title}\nРоль: {role}\nСкулы: {u['skuly']}\nУдаров: {u['hits']}\nВарны: {u['warns']}\nТир: {get_rank(u['skuly'])}"

def top_text():
    if not users: return "Пока пусто"
    s = sorted(users.values(), key=lambda x: x["skuly"], reverse=True)[:10]
    text = "🏆 ТИР-ЛИСТ / ТОП:\n\n"
    for i, u in enumerate(s, 1):
        text += f"{i}. {u['name']} — {u['skuly']} | {get_rank(u['skuly'])}\n"
    return text

@bot.message_handler(commands=['start','menu'])
def start(message):
    bot.send_message(message.chat.id, "🗿 MOGG ARENA\n\nВыбери:", reply_markup=main_menu())

# --- 1 РП КОМАНДА ЛУКСМАКСИНГА ---
@bot.message_handler(commands=['looksmax'])
def looksmax(message):
    u = get_user(message.from_user)
    bot.send_message(message.chat.id, f"✨ ЛУКСМАКСИНГ / МАГАЗИН\nУ тебя: {u['skuly']} скул\n\nВыбери улучшение (это РП в игре):", reply_markup=shop_menu())

@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    bot.answer_callback_query(call.id)
    if call.data == "menu":
        bot.send_message(call.message.chat.id, "🗿 MOGG ARENA", reply_markup=main_menu())
    elif call.data == "pump":
        bot.send_message(call.message.chat.id, do_pump(call.from_user), reply_markup=main_menu())
    elif call.data == "profile":
        bot.send_message(call.message.chat.id, profile_text(call.from_user), reply_markup=main_menu())
    elif call.data == "top":
        bot.send_message(call.message.chat.id, top_text(), reply_markup=main_menu())
    elif call.data == "shop":
        u = get_user(call.from_user)
        bot.send_message(call.message.chat.id, f"🛒 МАГАЗИН\nУ тебя: {u['skuly']} скул", reply_markup=shop_menu())
    elif call.data.startswith("buy_"):
        idx = int(call.data.split("_")[1])
        name, price, boost, desc = SHOP[idx]
        u = get_user(call.from_user)
        if u["skuly"] < price:
            bot.send_message(call.message.chat.id, f"Не хватает! Надо {price} скул", reply_markup=main_menu())
            return
        u["skuly"] = round(u["skuly"] - price + boost, 2)
        bot.send_message(call.message.chat.id, f"✅ Купил: {name}\n{desc}\n+{boost} скул! Теперь: {u['skuly']}", reply_markup=main_menu())

# --- МОДЕРАЦИЯ ---
@bot.message_handler(commands=['warn'])
def warn(message):
    if get_level(message.from_user.id) < 1: return
    if not message.reply_to_message: return
    t = message.reply_to_message.from_user
    if get_level(t.id) >= get_level(message.from_user.id):
        bot.send_message(message.chat.id, "Нельзя старшего!"); return
    u = get_user(t); u["warns"] += 1
    bot.send_message(message.chat.id, f"⚠️ {t.first_name} варн {u['warns']}/3")
    if u["warns"] >= 3:
        try: bot.ban_chat_member(message.chat.id, t.id)
        except: pass

@bot.message_handler(commands=['unwarn'])
def unwarn(message):
    if get_level(message.from_user.id) < 4: return
    if not message.reply_to_message: return
    get_user(message.reply_to_message.from_user)["warns"] = 0
    bot.send_message(message.chat.id, "✅ Варны сняты")

@bot.message_handler(commands=['mute'])
def mute(message):
    if get_level(message.from_user.id) < 2: return
    if not message.reply_to_message: return
    try:
        bot.restrict_chat_member(message.chat.id, message.reply_to_message.from_user.id, can_send_messages=False)
        bot.send_message(message.chat.id, "🔇 В муте")
    except: bot.send_message(message.chat.id, "Дай боту админку!")

@bot.message_handler(commands=['ban'])
def ban(message):
    if get_level(message.from_user.id) < 3: return
    if not message.reply_to_message: return
    try:
        bot.ban_chat_member(message.chat.id, message.reply_to_message.from_user.id)
        bot.send_message(message.chat.id, "💀 Забанен")
    except: bot.send_message(message.chat.id, "Дай боту админку!")

@bot.message_handler(commands=['unban'])
def unban(message):
    if get_level(message.from_user.id) < 3: return
    if not message.reply_to_message: return
    try: bot.unban_chat_member(message.chat.id, message.reply_to_message.from_user.id); bot.send_message(message.chat.id, "✅ Разбанен")
    except: pass

@bot.message_handler(commands=['setrole'])
def setrole(message):
    if get_level(message.from_user.id) < 6: return
    if not message.reply_to_message: return
    try: nr = message.text.split()[1].lower()
    except: return
    if nr not in LEVELS or nr in ["user","owner"]: return
    roles[message.reply_to_message.from_user.id] = nr
    bot.send_message(message.chat.id, f"✅ Теперь — {ROLE_NAMES[nr]}")

@bot.message_handler(commands=['give'])
def give(message):
    if get_level(message.from_user.id) < 5: return
    if not message.reply_to_message: return
    try:
        amt = float(message.text.split()[1])
        u = get_user(message.reply_to_message.from_user)
        u["skuly"] = round(u["skuly"] + amt, 2)
        bot.send_message(message.chat.id, f"👑 +{amt} скул")
    except: pass

@bot.message_handler(commands=['reset'])
def reset(message):
    if message.from_user.id != OWNER_ID: return
    users.clear(); last_pump.clear()
    bot.send_message(message.chat.id, "👑 Сезон сброшен!")

bot.polling(non_stop=True)