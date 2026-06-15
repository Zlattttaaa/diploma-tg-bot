# ======================================================
#  Телеграм-бот «TechShop»
#  Дипломна робота
# ======================================================

import telebot
from telebot import types

import database as db
from config import API_TOKEN, ADMIN_ID
from utils import convert, format_price, order_status_label

bot = telebot.TeleBot(API_TOKEN)

CATEGORIES = [
    "Ноутбуки", "ПК", "Монітори",
    "Комплектуючі", "Периферія", "Смартфони", "Планшети"
]

# ---------- Сесія ----------
user_currency = {}
order_data    = {}


# ══════════════════════════════════════════════════════
#  СТАРТ
# ══════════════════════════════════════════════════════

@bot.message_handler(commands=["start"])
def cmd_start(msg):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=3)
    markup.add("🇺🇦 UAH ₴", "🇺🇸 USD $", "🇪🇺 EUR €")
    bot.send_message(
        msg.chat.id,
        "👋 *Ласкаво просимо до TechShop!*\n\n"
        "🖥 Ноутбуки, ПК, смартфони, планшети,\n"
        "монітори, периферія, комплектуючі.\n\n"
        "🚚 Доставка по Україні та Європі.\n\n"
        "💱 Оберіть зручну валюту:",
        parse_mode="Markdown",
        reply_markup=markup,
    )


# ══════════════════════════════════════════════════════
#  ПРО МАГАЗИН
# ══════════════════════════════════════════════════════

@bot.message_handler(commands=["info"])
@bot.message_handler(func=lambda m: m.text == "ℹ️ Про магазин")
def shop_info(msg):
    bot.send_message(
        msg.chat.id,
        "🏪 *TechShop — магазин техніки*\n\n"
        "Продаємо якісну техніку за доступними цінами.\n\n"
        "📦 *Асортимент:*\n"
        "• Ноутбуки та ПК\n"
        "• Смартфони та планшети\n"
        "• Монітори та периферія\n"
        "• Комплектуючі\n\n"
        "🚚 *Доставка:*\n"
        "• 🇺🇦 По всій Україні — Нова Пошта, Укрпошта\n"
        "• 🇪🇺 По Європі — міжнародна доставка\n\n"
        "💳 *Оплата:*\n"
        "• Карткою онлайн\n"
        "• Готівкою при отриманні\n\n"
        "📞 *Контакти:*\n"
        "• Телефон: +380507606339\n"
        "• Telegram: @zlatttta\\_aa\n\n"
        "⏰ Працюємо щодня з 9:00 до 21:00",
        parse_mode="Markdown",
    )


# ══════════════════════════════════════════════════════
#  ВАЛЮТА
# ══════════════════════════════════════════════════════

@bot.message_handler(func=lambda m: m.text in ["🇺🇦 UAH ₴", "🇺🇸 USD $", "🇪🇺 EUR €"])
def set_currency(msg):
    mapping = {"🇺🇦 UAH ₴": "UAH", "🇺🇸 USD $": "USD", "🇪🇺 EUR €": "EUR"}
    user_currency[msg.chat.id] = mapping[msg.text]
    bot.send_message(msg.chat.id, f"✅ Валюта встановлена: *{mapping[msg.text]}*", parse_mode="Markdown")
    show_main_menu(msg)


@bot.message_handler(func=lambda m: m.text == "💱 Змінити валюту")
def change_currency(msg):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=3)
    markup.add("🇺🇦 UAH ₴", "🇺🇸 USD $", "🇪🇺 EUR €")
    bot.send_message(msg.chat.id, "💱 Оберіть нову валюту:", reply_markup=markup)


# ══════════════════════════════════════════════════════
#  ГОЛОВНЕ МЕНЮ
# ══════════════════════════════════════════════════════

def show_main_menu(msg):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add("📦 Каталог",        "🛒 Кошик")
    markup.add("📋 Мої замовлення", "🆘 Підтримка")
    markup.add("ℹ️ Про магазин",    "💱 Змінити валюту")
    if msg.from_user.id == ADMIN_ID:
        markup.add("🛠 Адмін-панель")
    bot.send_message(msg.chat.id, "🏠 *Головне меню*", parse_mode="Markdown", reply_markup=markup)


@bot.message_handler(func=lambda m: m.text in ["Головне меню", "🏠 Головне меню"])
def go_home(msg):
    show_main_menu(msg)


# ══════════════════════════════════════════════════════
#  КАТАЛОГ
# ══════════════════════════════════════════════════════

@bot.message_handler(func=lambda m: m.text == "📦 Каталог")
def catalog(msg):
    cats = db.cursor.execute("SELECT DISTINCT category FROM products").fetchall()
    if not cats:
        return bot.send_message(msg.chat.id, "😔 Каталог порожній.")
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    for (c,) in cats:
        markup.add(types.KeyboardButton(c))
    markup.add("◀️ Назад")
    bot.send_message(msg.chat.id, "📂 *Оберіть категорію:*", parse_mode="Markdown", reply_markup=markup)


@bot.message_handler(func=lambda m: m.text in CATEGORIES)
def show_products(msg):
    cur  = user_currency.get(msg.chat.id, "UAH")
    rows = db.cursor.execute(
        "SELECT id, name, price, photo, description, usage FROM products WHERE category=?",
        (msg.text,)
    ).fetchall()

    if not rows:
        return bot.send_message(msg.chat.id, "😔 Товарів у цій категорії поки немає.")

    for pid, name, price, photo, description, usage in rows:
        price_text = format_price(convert(price, cur), cur)
        caption = (
            f"📌 *{name}*\n"
            f"💰 Ціна: *{price_text}*\n"
            f"📝 {description}\n"
            f"🎯 {usage}"
        )
        btn = types.InlineKeyboardMarkup()
        btn.add(types.InlineKeyboardButton("🛒 До кошика", callback_data=f"add_{pid}"))

        if photo:
            try:
                bot.send_photo(msg.chat.id, photo, caption=caption,
                               parse_mode="Markdown", reply_markup=btn)
                continue
            except Exception:
                pass
        bot.send_message(msg.chat.id, caption, parse_mode="Markdown", reply_markup=btn)

    back_markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    back_markup.add("◀️ Назад")
    bot.send_message(msg.chat.id, "⬆️ Всі товари категорії показані.", reply_markup=back_markup)


# ══════════════════════════════════════════════════════
#  КОШИК
# ══════════════════════════════════════════════════════

@bot.callback_query_handler(func=lambda c: c.data.startswith("add_"))
def cb_add_to_cart(call):
    pid = int(call.data.split("_")[1])
    row = db.cursor.execute(
        "SELECT qty FROM cart WHERE user_id=? AND prod_id=?", (call.from_user.id, pid)
    ).fetchone()
    if row:
        db.cursor.execute("UPDATE cart SET qty=qty+1 WHERE user_id=? AND prod_id=?", (call.from_user.id, pid))
    else:
        db.cursor.execute("INSERT INTO cart(user_id, prod_id, qty) VALUES(?,?,1)", (call.from_user.id, pid))
    db.conn.commit()
    bot.answer_callback_query(call.id, "✅ Додано до кошика!")


@bot.callback_query_handler(func=lambda c: c.data.startswith("cart_inc_"))
def cb_cart_inc(call):
    pid = int(call.data.split("_")[2])
    db.cursor.execute("UPDATE cart SET qty=qty+1 WHERE user_id=? AND prod_id=?", (call.from_user.id, pid))
    db.conn.commit()
    bot.answer_callback_query(call.id, "➕")
    _refresh_cart(call)


@bot.callback_query_handler(func=lambda c: c.data.startswith("cart_dec_"))
def cb_cart_dec(call):
    pid = int(call.data.split("_")[2])
    row = db.cursor.execute("SELECT qty FROM cart WHERE user_id=? AND prod_id=?", (call.from_user.id, pid)).fetchone()
    if row and row[0] > 1:
        db.cursor.execute("UPDATE cart SET qty=qty-1 WHERE user_id=? AND prod_id=?", (call.from_user.id, pid))
    else:
        db.cursor.execute("DELETE FROM cart WHERE user_id=? AND prod_id=?", (call.from_user.id, pid))
    db.conn.commit()
    bot.answer_callback_query(call.id, "➖")
    _refresh_cart(call)


@bot.callback_query_handler(func=lambda c: c.data.startswith("cart_del_"))
def cb_cart_del(call):
    pid = int(call.data.split("_")[2])
    db.cursor.execute("DELETE FROM cart WHERE user_id=? AND prod_id=?", (call.from_user.id, pid))
    db.conn.commit()
    bot.answer_callback_query(call.id, "🗑 Видалено")
    _refresh_cart(call)


@bot.callback_query_handler(func=lambda c: c.data == "cart_clear")
def cb_cart_clear(call):
    db.cursor.execute("DELETE FROM cart WHERE user_id=?", (call.from_user.id,))
    db.conn.commit()
    bot.answer_callback_query(call.id, "Кошик очищено")
    try:
        bot.edit_message_text("🛒 Кошик очищено.", call.message.chat.id, call.message.message_id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda c: c.data == "cart_checkout")
def cb_checkout_from_cart(call):
    rows = db.cursor.execute("SELECT prod_id FROM cart WHERE user_id=?", (call.from_user.id,)).fetchall()
    if not rows:
        return bot.answer_callback_query(call.id, "Кошик порожній!")
    bot.answer_callback_query(call.id)
    _ask_full_name(call.message)


@bot.callback_query_handler(func=lambda c: c.data == "noop")
def cb_noop(call):
    bot.answer_callback_query(call.id)


def _refresh_cart(call):
    cur  = user_currency.get(call.from_user.id, "UAH")
    rows = db.cursor.execute("SELECT prod_id, qty FROM cart WHERE user_id=?", (call.from_user.id,)).fetchall()
    if not rows:
        try:
            bot.edit_message_text("🛒 Ваш кошик порожній.", call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        return
    text, _ = _cart_text(rows, cur)
    markup  = _cart_inline(rows, cur)
    try:
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id,
                              parse_mode="Markdown", reply_markup=markup)
    except Exception:
        pass


def _cart_text(rows, cur):
    text  = "🛒 *Ваш кошик:*\n\n"
    total = 0.0
    for pid, qty in rows:
        p     = db.cursor.execute("SELECT name, price FROM products WHERE id=?", (pid,)).fetchone()
        price = convert(p[1], cur)
        total += price * qty
        text  += f"• *{p[0]}*\n  {format_price(price, cur)} × {qty} = *{format_price(price*qty, cur)}*\n\n"
    text += f"💳 *Разом: {format_price(total, cur)}*"
    return text, total


def _cart_inline(rows, cur):
    markup = types.InlineKeyboardMarkup(row_width=5)
    for pid, qty in rows:
        p = db.cursor.execute("SELECT name FROM products WHERE id=?", (pid,)).fetchone()
        markup.add(
            types.InlineKeyboardButton(f"📦 {p[0][:18]}", callback_data="noop"),
            types.InlineKeyboardButton("➖", callback_data=f"cart_dec_{pid}"),
            types.InlineKeyboardButton(str(qty),           callback_data="noop"),
            types.InlineKeyboardButton("➕", callback_data=f"cart_inc_{pid}"),
            types.InlineKeyboardButton("🗑", callback_data=f"cart_del_{pid}"),
        )
    markup.add(types.InlineKeyboardButton("🗑 Очистити кошик",    callback_data="cart_clear"))
    markup.add(types.InlineKeyboardButton("✅ Оформити замовлення", callback_data="cart_checkout"))
    return markup


@bot.message_handler(func=lambda m: m.text == "🛒 Кошик")
def show_cart(msg):
    cur  = user_currency.get(msg.chat.id, "UAH")
    rows = db.cursor.execute("SELECT prod_id, qty FROM cart WHERE user_id=?", (msg.chat.id,)).fetchall()
    if not rows:
        return bot.send_message(msg.chat.id,
            "🛒 Ваш кошик порожній.\n\nПерейдіть до *Каталогу*, щоб додати товари.",
            parse_mode="Markdown")
    text, _ = _cart_text(rows, cur)
    markup  = _cart_inline(rows, cur)
    bot.send_message(msg.chat.id, text, parse_mode="Markdown", reply_markup=markup)


# ══════════════════════════════════════════════════════
#  ОФОРМЛЕННЯ ЗАМОВЛЕННЯ — покроковий збір даних
# ══════════════════════════════════════════════════════

def _ask_full_name(msg):
    order_data[msg.chat.id] = {}
    bot.send_message(msg.chat.id,
        "📋 *Оформлення замовлення*\n\nКрок 1 з 5\n\n👤 Введіть ваше *ім'я та прізвище*:",
        parse_mode="Markdown")
    bot.register_next_step_handler(msg, _step_phone)

def _step_phone(msg):
    if not msg.text or len(msg.text.strip()) < 2:
        bot.send_message(msg.chat.id, "❗ Введіть ім'я та прізвище:")
        bot.register_next_step_handler(msg, _step_phone)
        return
    order_data[msg.chat.id]["full_name"] = msg.text.strip()
    bot.send_message(msg.chat.id,
        "Крок 2 з 5\n\n📞 Введіть ваш *номер телефону*:\n_Приклад: +380501234567_",
        parse_mode="Markdown")
    bot.register_next_step_handler(msg, _step_country)

def _step_country(msg):
    if not msg.text or len(msg.text.strip()) < 5:
        bot.send_message(msg.chat.id, "❗ Введіть коректний номер телефону:")
        bot.register_next_step_handler(msg, _step_country)
        return
    order_data[msg.chat.id]["phone"] = msg.text.strip()
    bot.send_message(msg.chat.id,
        "Крок 3 з 5\n\n🌍 Введіть вашу *країну*:\n_Приклад: Україна_",
        parse_mode="Markdown")
    bot.register_next_step_handler(msg, _step_city)

def _step_city(msg):
    if not msg.text or len(msg.text.strip()) < 2:
        bot.send_message(msg.chat.id, "❗ Введіть країну:")
        bot.register_next_step_handler(msg, _step_city)
        return
    order_data[msg.chat.id]["country"] = msg.text.strip()
    bot.send_message(msg.chat.id,
        "Крок 4 з 5\n\n🏙 Введіть ваше *місто*:\n_Приклад: Харків_",
        parse_mode="Markdown")
    bot.register_next_step_handler(msg, _step_address)

def _step_address(msg):
    if not msg.text or len(msg.text.strip()) < 2:
        bot.send_message(msg.chat.id, "❗ Введіть місто:")
        bot.register_next_step_handler(msg, _step_address)
        return
    order_data[msg.chat.id]["city"] = msg.text.strip()
    bot.send_message(msg.chat.id,
        "Крок 5 з 5\n\n📍 Введіть *адресу доставки*:\n_Приклад: вул. Сумська 25, кв. 10_",
        parse_mode="Markdown")
    bot.register_next_step_handler(msg, _step_payment)

def _step_payment(msg):
    if not msg.text or len(msg.text.strip()) < 3:
        bot.send_message(msg.chat.id, "❗ Введіть адресу:")
        bot.register_next_step_handler(msg, _step_payment)
        return
    order_data[msg.chat.id]["address"] = msg.text.strip()

    d    = order_data[msg.chat.id]
    cur  = user_currency.get(msg.chat.id, "UAH")
    rows = db.cursor.execute("SELECT prod_id, qty FROM cart WHERE user_id=?", (msg.chat.id,)).fetchall()
    text, total = _cart_text(rows, cur)

    summary = (
        f"📋 *Перевірте дані замовлення:*\n\n"
        f"👤 Ім'я: {d['full_name']}\n"
        f"📞 Телефон: {d['phone']}\n"
        f"🌍 Країна: {d['country']}\n"
        f"🏙 Місто: {d['city']}\n"
        f"📍 Адреса: {d['address']}\n\n"
        f"{text}\n\n"
        f"Оберіть спосіб оплати:"
    )

    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("💳 Оплата карткою",        callback_data="pay_card"),
        types.InlineKeyboardButton("💵 Оплата при отриманні",  callback_data="pay_cash"),
        types.InlineKeyboardButton("❌ Скасувати замовлення",  callback_data="pay_cancel"),
    )
    bot.send_message(msg.chat.id, summary, parse_mode="Markdown", reply_markup=markup)


@bot.callback_query_handler(func=lambda c: c.data in ["pay_card", "pay_cash", "pay_cancel"])
def cb_finish_order(call):
    if call.data == "pay_cancel":
        bot.answer_callback_query(call.id, "Замовлення скасовано")
        try:
            bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=None)
        except Exception:
            pass
        return bot.send_message(call.message.chat.id, "❌ Замовлення скасовано. Кошик збережено.")

    pay_method = "💳 Оплата карткою" if call.data == "pay_card" else "💵 Оплата при отриманні"
    uid = call.from_user.id
    cur = user_currency.get(uid, "UAH")
    d   = order_data.get(uid, {})

    rows = db.cursor.execute("SELECT prod_id, qty FROM cart WHERE user_id=?", (uid,)).fetchall()
    if not rows:
        return bot.answer_callback_query(call.id, "Кошик порожній!")

    total = 0.0
    for pid, qty in rows:
        price = db.cursor.execute("SELECT price FROM products WHERE id=?", (pid,)).fetchone()[0]
        total += convert(price, cur) * qty
        db.cursor.execute("""
            INSERT INTO orders(user_id, prod_id, qty, full_name, phone, country, city, address, payment_method, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending')
        """, (uid, pid, qty, d.get("full_name"), d.get("phone"),
              d.get("country"), d.get("city"), d.get("address"), pay_method))

    db.cursor.execute("DELETE FROM cart WHERE user_id=?", (uid,))
    db.conn.commit()

    bot.answer_callback_query(call.id, "✅ Замовлення оформлено!")
    try:
        bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=None)
    except Exception:
        pass

    bot.send_message(
        call.message.chat.id,
        f"✅ *Замовлення успішно оформлено!*\n\n"
        f"👤 {d.get('full_name')}\n"
        f"📞 {d.get('phone')}\n"
        f"🌍 {d.get('country')}, {d.get('city')}\n"
        f"📍 {d.get('address')}\n"
        f"💳 {pay_method}\n"
        f"💰 Сума: *{format_price(total, cur)}*\n\n"
        f"_Ми зв'яжемося з вами найближчим часом для підтвердження._",
        parse_mode="Markdown",
    )

    try:
        bot.send_message(
            ADMIN_ID,
            f"🔔 *Нове замовлення!*\n\n"
            f"👤 {d.get('full_name')}\n"
            f"📞 {d.get('phone')}\n"
            f"🌍 {d.get('country')}, {d.get('city')}\n"
            f"📍 {d.get('address')}\n"
            f"💳 {pay_method}\n"
            f"💰 Сума: {format_price(total, cur)}\n"
            f"👤 User ID: `{uid}`",
            parse_mode="Markdown"
        )
    except Exception:
        pass

    show_main_menu(call.message)


# ══════════════════════════════════════════════════════
#  МОЇ ЗАМОВЛЕННЯ
# ══════════════════════════════════════════════════════

@bot.message_handler(func=lambda m: m.text == "📋 Мої замовлення")
def my_orders(msg):
    rows = db.cursor.execute("""
        SELECT o.id, p.name, o.qty, o.country, o.city, o.address, o.payment_method, o.status
        FROM orders o
        JOIN products p ON o.prod_id = p.id
        WHERE o.user_id = ?
        ORDER BY o.id DESC
    """, (msg.chat.id,)).fetchall()

    if not rows:
        return bot.send_message(msg.chat.id, "📋 У вас поки немає замовлень.")

    text = "📋 *Ваші замовлення:*\n\n"
    for oid, pname, qty, country, city, addr, pay, status in rows:
        text += (
            f"🔖 *Замовлення #{oid}*\n"
            f"  📦 {pname} × {qty}\n"
            f"  🌍 {country}, {city}\n"
            f"  📍 {addr}\n"
            f"  💳 {pay}\n"
            f"  Статус: {order_status_label(status)}\n\n"
        )
    bot.send_message(msg.chat.id, text, parse_mode="Markdown")


# ══════════════════════════════════════════════════════
#  ПІДТРИМКА
# ══════════════════════════════════════════════════════

@bot.message_handler(func=lambda m: m.text == "🆘 Підтримка")
def support_menu(msg):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=1)
    markup.add("✍️ Написати в підтримку", "◀️ Назад")
    bot.send_message(
        msg.chat.id,
        "🆘 *Служба підтримки TechShop*\n\n"
        "Ми готові допомогти вам з будь-яким питанням!\n\n"
        "📞 Телефон: +380507606339\n"
        "💬 Telegram: @zlatttta\\_aa\n\n"
        "Або напишіть нам прямо тут 👇",
        parse_mode="Markdown",
        reply_markup=markup,
    )


@bot.message_handler(func=lambda m: m.text == "✍️ Написати в підтримку")
def ask_support_message(msg):
    bot.send_message(msg.chat.id, "✍️ Опишіть ваше питання або проблему:")
    bot.register_next_step_handler(msg, save_support_ticket)


def save_support_ticket(msg):
    if not msg.text or len(msg.text.strip()) < 3:
        bot.send_message(msg.chat.id, "❗ Занадто коротке повідомлення. Спробуйте ще раз:")
        bot.register_next_step_handler(msg, save_support_ticket)
        return

    username = msg.from_user.username or "без username"
    db.cursor.execute("""
        INSERT INTO support_tickets(user_id, username, message, status)
        VALUES (?, ?, ?, 'open')
    """, (msg.chat.id, username, msg.text.strip()))
    db.conn.commit()
    ticket_id = db.cursor.lastrowid

    bot.send_message(
        msg.chat.id,
        f"✅ *Ваш запит #{ticket_id} прийнято!*\n\n"
        f"Ми відповімо вам найближчим часом.\n"
        f"Середній час відповіді: до 1 години.",
        parse_mode="Markdown",
    )

    try:
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton(
            "💬 Відповісти користувачу", callback_data=f"reply_{msg.chat.id}_{ticket_id}"
        ))
        markup.add(types.InlineKeyboardButton(
            f"✅ Закрити тікет #{ticket_id}", callback_data=f"close_{ticket_id}"
        ))
        bot.send_message(
            ADMIN_ID,
            f"📩 *Новий запит у підтримку #{ticket_id}*\n\n"
            f"👤 @{username} (ID: `{msg.chat.id}`)\n\n"
            f"💬 {msg.text.strip()}",
            parse_mode="Markdown",
            reply_markup=markup,
        )
    except Exception:
        pass

    show_main_menu(msg)


# ══════════════════════════════════════════════════════
#  ВІДПОВІДЬ ПІДТРИМКИ (колбеки для адміна)
# ══════════════════════════════════════════════════════

pending_reply = {}

@bot.callback_query_handler(func=lambda c: c.data.startswith("reply_"))
def cb_admin_reply(call):
    if call.from_user.id != ADMIN_ID:
        return bot.answer_callback_query(call.id, "Немає прав")

    parts     = call.data.split("_")
    user_id   = int(parts[1])
    ticket_id = int(parts[2])

    pending_reply[call.from_user.id] = (user_id, ticket_id)
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id,
        f"✍️ Введіть відповідь для користувача (тікет #{ticket_id}):")
    bot.register_next_step_handler(call.message, send_admin_reply)


def send_admin_reply(msg):
    if msg.from_user.id != ADMIN_ID:
        return
    data = pending_reply.pop(msg.from_user.id, None)
    if not data:
        return bot.send_message(msg.chat.id, "❗ Немає активного тікета для відповіді.")

    user_id, ticket_id = data
    try:
        bot.send_message(
            user_id,
            f"💬 *Відповідь від підтримки TechShop*\n"
            f"_(по запиту #{ticket_id})_\n\n"
            f"{msg.text}",
            parse_mode="Markdown",
        )
        bot.send_message(msg.chat.id, f"✅ Відповідь надіслана користувачу (тікет #{ticket_id}).")
        db.cursor.execute("UPDATE support_tickets SET status='answered' WHERE id=?", (ticket_id,))
        db.conn.commit()
    except Exception as e:
        bot.send_message(msg.chat.id, f"❗ Не вдалося надіслати: {e}")


@bot.callback_query_handler(func=lambda c: c.data.startswith("close_"))
def cb_close_ticket(call):
    if call.from_user.id != ADMIN_ID:
        return bot.answer_callback_query(call.id, "Немає прав")

    ticket_id = int(call.data.split("_")[1])
    db.cursor.execute("UPDATE support_tickets SET status='closed' WHERE id=?", (ticket_id,))
    db.conn.commit()
    bot.answer_callback_query(call.id, f"✅ Тікет #{ticket_id} закрито")
    try:
        bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=None)
    except Exception:
        pass
    bot.send_message(call.message.chat.id, f"✅ Тікет #{ticket_id} закрито.")


# ══════════════════════════════════════════════════════
#  АДМІН-ПАНЕЛЬ
# ══════════════════════════════════════════════════════

@bot.message_handler(func=lambda m: m.text == "🛠 Адмін-панель")
def admin_panel(msg):
    if msg.from_user.id != ADMIN_ID:
        return bot.send_message(msg.chat.id, "❌ Немає прав доступу.")
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add("➕ Додати товар",        "✏️ Редагувати товар")
    markup.add("🗑 Видалити товар",      "📋 Список замовлень")
    markup.add("📩 Запити підтримки",    "🏠 Головне меню")
    bot.send_message(msg.chat.id, "🛠 *Адмін-панель*", parse_mode="Markdown", reply_markup=markup)


# ----- Запити підтримки -----

@bot.message_handler(func=lambda m: m.text == "📩 Запити підтримки")
def admin_support_tickets(msg):
    if msg.from_user.id != ADMIN_ID:
        return

    rows = db.cursor.execute("""
        SELECT id, user_id, username, message, status, created_at
        FROM support_tickets
        WHERE status != 'closed'
        ORDER BY id DESC
    """).fetchall()

    if not rows:
        return bot.send_message(msg.chat.id, "📩 Відкритих запитів немає.")

    for tid, uid, uname, message, status, created in rows:
        status_icon = "🟡 Відкрито" if status == "open" else "🟢 Відповідь надіслана"
        markup = types.InlineKeyboardMarkup(row_width=2)
        markup.add(
            types.InlineKeyboardButton("💬 Відповісти", callback_data=f"reply_{uid}_{tid}"),
            types.InlineKeyboardButton("✅ Закрити",    callback_data=f"close_{tid}"),
        )
        bot.send_message(
            msg.chat.id,
            f"📩 *Тікет #{tid}* | {status_icon}\n"
            f"👤 @{uname} (ID: `{uid}`)\n"
            f"🕐 {created}\n\n"
            f"💬 {message}",
            parse_mode="Markdown",
            reply_markup=markup,
        )


# ----- Список замовлень -----

@bot.message_handler(func=lambda m: m.text == "📋 Список замовлень")
def admin_orders(msg):
    if msg.from_user.id != ADMIN_ID:
        return

    rows = db.cursor.execute("""
        SELECT o.id, p.name, o.qty, o.status, o.user_id,
               o.full_name, o.phone, o.country, o.city, o.address, o.payment_method
        FROM orders o
        JOIN products p ON o.prod_id = p.id
        ORDER BY o.id DESC
    """).fetchall()

    if not rows:
        return bot.send_message(msg.chat.id, "📋 Замовлень поки немає.")

    for oid, pname, qty, status, uid, fname, phone, country, city, addr, pay in rows:
        markup = types.InlineKeyboardMarkup(row_width=2)
        if status == "pending":
            markup.add(
                types.InlineKeyboardButton("🚚 Відправити", callback_data=f"order_sent_{oid}_{uid}"),
                types.InlineKeyboardButton("❌ Відхилити",  callback_data=f"order_reject_{oid}_{uid}"),
            )
        bot.send_message(
            msg.chat.id,
            f"🔖 *Замовлення #{oid}* | {order_status_label(status)}\n"
            f"👤 {fname} | 📞 {phone}\n"
            f"🌍 {country}, {city}\n"
            f"📍 {addr}\n"
            f"📦 {pname} × {qty}\n"
            f"💳 {pay}\n"
            f"User ID: `{uid}`",
            parse_mode="Markdown",
            reply_markup=markup if status == "pending" else None,
        )


@bot.callback_query_handler(func=lambda c: c.data.startswith("order_"))
def cb_order_action(call):
    parts = call.data.split("_")
    if len(parts) < 4:
        return bot.answer_callback_query(call.id, "Помилка")

    action  = parts[1]
    oid     = int(parts[2])
    user_id = int(parts[3])

    if action == "sent":
        db.cursor.execute("UPDATE orders SET status='sent' WHERE id=?", (oid,))
        db.conn.commit()
        bot.answer_callback_query(call.id, "✅ Відправлено")
        bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=None)
        try:
            bot.send_message(user_id,
                f"📦 *Ваше замовлення #{oid} відправлено!*\nОчікуйте доставку. 🚚",
                parse_mode="Markdown")
        except Exception:
            pass

    elif action == "reject":
        db.cursor.execute("UPDATE orders SET status='rejected' WHERE id=?", (oid,))
        db.conn.commit()
        bot.answer_callback_query(call.id, "❌ Відхилено")
        bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=None)
        try:
            bot.send_message(user_id,
                f"😔 *Ваше замовлення #{oid} відхилено.*\n"
                f"Зв'яжіться з нами: @zlatttta\\_aa або +380507606339",
                parse_mode="Markdown")
        except Exception:
            pass


# ----- Додати товар -----

@bot.message_handler(func=lambda m: m.text == "➕ Додати товар")
def start_add_product(msg):
    if msg.from_user.id != ADMIN_ID:
        return
    bot.send_message(msg.chat.id,
        "📷 Надішліть фото товару або напишіть *Назад*:", parse_mode="Markdown")
    bot.register_next_step_handler(msg, add_step_photo)


def add_step_photo(msg):
    if msg.text and msg.text.lower() in ["назад", "◀️ назад"]:
        return admin_panel(msg)
    if not msg.photo:
        bot.send_message(msg.chat.id, "❗ Потрібно фото. Спробуйте ще або *Назад*:", parse_mode="Markdown")
        bot.register_next_step_handler(msg, add_step_photo)
        return
    photo_id = msg.photo[-1].file_id
    bot.send_message(msg.chat.id,
        "✅ Фото прийнято!\n\n"
        "Введіть дані:\n`Категорія, Назва, Ціна, Опис, Застосування`\n\n"
        "Приклад:\n`Ноутбуки, Lenovo X1, 35000, Ультрабук, Для роботи`",
        parse_mode="Markdown")
    bot.register_next_step_handler(msg, add_step_data, photo_id)


def add_step_data(msg, photo_id):
    if msg.text and msg.text.lower() in ["назад", "◀️ назад"]:
        return admin_panel(msg)
    parts = [p.strip() for p in msg.text.split(",")]
    if len(parts) != 5:
        bot.send_message(msg.chat.id, "❗ Потрібно 5 значень через кому. Спробуйте ще раз:")
        bot.register_next_step_handler(msg, add_step_data, photo_id)
        return
    cat, name, price_str, desc, usage = parts
    try:
        price = float(price_str)
    except ValueError:
        bot.send_message(msg.chat.id, "❗ Ціна має бути числом. Спробуйте ще раз:")
        bot.register_next_step_handler(msg, add_step_data, photo_id)
        return
    db.cursor.execute("""
        INSERT INTO products(category, name, price, photo, description, usage)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (cat, name, price, photo_id, desc, usage))
    db.conn.commit()
    bot.send_message(msg.chat.id, f"✅ Товар *{name}* додано!", parse_mode="Markdown")
    admin_panel(msg)


# ----- Редагувати товар -----

@bot.message_handler(func=lambda m: m.text == "✏️ Редагувати товар")
def start_edit_product(msg):
    if msg.from_user.id != ADMIN_ID:
        return
    bot.send_message(msg.chat.id, "✏️ Введіть *ID товару* або *Назад*:", parse_mode="Markdown")
    bot.register_next_step_handler(msg, edit_choose_field)


def edit_choose_field(msg):
    if msg.text and msg.text.lower() in ["назад", "◀️ назад"]:
        return admin_panel(msg)
    if not msg.text.isdigit():
        bot.send_message(msg.chat.id, "❗ Введіть числовий ID або *Назад*:", parse_mode="Markdown")
        bot.register_next_step_handler(msg, edit_choose_field)
        return
    pid = int(msg.text)
    row = db.cursor.execute(
        "SELECT name, price, description, usage FROM products WHERE id=?", (pid,)
    ).fetchone()
    if not row:
        bot.send_message(msg.chat.id, f"❗ Товар з ID {pid} не знайдено. Спробуйте ще раз:")
        bot.register_next_step_handler(msg, edit_choose_field)
        return
    name, price, desc, usage = row
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("📷 Фото",        callback_data=f"edit_photo_{pid}"),
        types.InlineKeyboardButton("📛 Назва",       callback_data=f"edit_name_{pid}"),
        types.InlineKeyboardButton("💰 Ціна",        callback_data=f"edit_price_{pid}"),
        types.InlineKeyboardButton("📝 Опис",        callback_data=f"edit_desc_{pid}"),
        types.InlineKeyboardButton("🎯 Застосування",callback_data=f"edit_usage_{pid}"),
    )
    bot.send_message(msg.chat.id,
        f"📦 *{name}* (ID: {pid})\n💰 {price} UAH\n📝 {desc}\n🎯 {usage}\n\nЩо змінити?",
        parse_mode="Markdown", reply_markup=markup)


@bot.callback_query_handler(func=lambda c: c.data.startswith("edit_"))
def cb_edit_field(call):
    parts = call.data.split("_")
    field, pid = parts[1], int(parts[2])
    prompts = {
        "photo": "📷 Надішліть нове фото:",
        "name":  "📛 Введіть нову назву:",
        "price": "💰 Введіть нову ціну:",
        "desc":  "📝 Введіть новий опис:",
        "usage": "🎯 Введіть нове застосування:",
    }
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, prompts[field])
    bot.register_next_step_handler(call.message, save_edit_field, field, pid)


def save_edit_field(msg, field, pid):
    if field == "photo":
        if not msg.photo:
            bot.send_message(msg.chat.id, "❗ Потрібно фото:")
            bot.register_next_step_handler(msg, save_edit_field, field, pid)
            return
        db.cursor.execute("UPDATE products SET photo=? WHERE id=?", (msg.photo[-1].file_id, pid))
    elif field == "price":
        try:
            db.cursor.execute("UPDATE products SET price=? WHERE id=?", (float(msg.text), pid))
        except (ValueError, TypeError):
            bot.send_message(msg.chat.id, "❗ Ціна має бути числом:")
            bot.register_next_step_handler(msg, save_edit_field, field, pid)
            return
    else:
        col = {"name": "name", "desc": "description", "usage": "usage"}[field]
        db.cursor.execute(f"UPDATE products SET {col}=? WHERE id=?", (msg.text.strip(), pid))
    db.conn.commit()
    bot.send_message(msg.chat.id, "✅ Оновлено!", parse_mode="Markdown")
    admin_panel(msg)


# ----- Видалити товар -----

@bot.message_handler(func=lambda m: m.text == "🗑 Видалити товар")
def ask_delete_product(msg):
    if msg.from_user.id != ADMIN_ID:
        return
    bot.send_message(msg.chat.id, "🗑 Введіть *ID товару* або *Назад*:", parse_mode="Markdown")
    bot.register_next_step_handler(msg, delete_product)


def delete_product(msg):
    if msg.text and msg.text.lower() in ["назад", "◀️ назад"]:
        return admin_panel(msg)
    if not msg.text.isdigit():
        bot.send_message(msg.chat.id, "❗ Введіть числовий ID або *Назад*:", parse_mode="Markdown")
        bot.register_next_step_handler(msg, delete_product)
        return
    pid = int(msg.text)
    row = db.cursor.execute("SELECT name FROM products WHERE id=?", (pid,)).fetchone()
    if not row:
        bot.send_message(msg.chat.id, f"❗ Товар {pid} не знайдено. Спробуйте ще раз:")
        bot.register_next_step_handler(msg, delete_product)
        return
    db.cursor.execute("DELETE FROM products WHERE id=?", (pid,))
    db.conn.commit()
    bot.send_message(msg.chat.id, f"🗑 Товар *{row[0]}* видалено!", parse_mode="Markdown")
    admin_panel(msg)


# ══════════════════════════════════════════════════════
#  НАЗАД
# ══════════════════════════════════════════════════════

@bot.message_handler(func=lambda m: m.text in ["◀️ Назад", "Назад"])
def go_back(msg):
    show_main_menu(msg)


# ══════════════════════════════════════════════════════
#  ЗАПУСК
# ══════════════════════════════════════════════════════

if __name__ == "__main__":
    print("🤖 Бот TechShop запущено...")
    bot.polling(none_stop=True, interval=0)