from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

CATEGORY_LABELS = {
    "setup": "\U0001f5c2 Setuplar",
    "plugin": "\U0001f50c Pluginlar",
    "mod": "\U0001f4e6 Modlar",
}

CATEGORY_VALUES = {v: k for k, v in CATEGORY_LABELS.items()}


def main_menu(is_admin=False):
    kb = [
        [KeyboardButton(text=CATEGORY_LABELS["setup"]), KeyboardButton(text=CATEGORY_LABELS["plugin"])],
        [KeyboardButton(text=CATEGORY_LABELS["mod"]), KeyboardButton(text="\u2764\ufe0f Yoqdirganlar")],
    ]
    if is_admin:
        kb.append([KeyboardButton(text="\u2699\ufe0f Admin panel")])
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)


def admin_menu():
    kb = [
        [KeyboardButton(text="\u2795 Yangi qo'shish")],
        [KeyboardButton(text="\u270f\ufe0f Tahrirlash"), KeyboardButton(text="\U0001f4b0 Narxni o'zgartirish")],
        [KeyboardButton(text="\u274c O'chirish")],
        [KeyboardButton(text="\U0001f519 Orqaga")],
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)


def back_button():
    kb = [[KeyboardButton(text="\U0001f519 Orqaga")]]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)


def photo_collect_keyboard():
    kb = [
        [KeyboardButton(text="\u2705 Tayyor")],
        [KeyboardButton(text="\U0001f519 Orqaga")],
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)


def price_type_keyboard():
    kb = [
        [KeyboardButton(text="\U0001f193 Tekin"), KeyboardButton(text="\U0001f4b0 Pullik")],
        [KeyboardButton(text="\U0001f519 Orqaga")],
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)


def confirm_keyboard():
    kb = [
        [KeyboardButton(text="\u2705 Tasdiqlash"), KeyboardButton(text="\u274c Bekor qilish")],
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)


def category_choice_admin():
    kb = [
        [KeyboardButton(text=CATEGORY_LABELS["setup"]), KeyboardButton(text=CATEGORY_LABELS["plugin"])],
        [KeyboardButton(text=CATEGORY_LABELS["mod"]), KeyboardButton(text="\U0001f519 Orqaga")],
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)


def item_navigation_keyboard(
    item_id, total, index, is_free, has_liked, has_bought, is_paid=False,
    nav_prefix="cat", photo_count=1, photo_index=0
):
    btns = []

    nav = []
    if total > 1:
        nav.append(InlineKeyboardButton(text="\u25c0\ufe0f", callback_data=f"nav_{nav_prefix}_prev_{item_id}_{index}"))
    heart = "\u2764\ufe0f" if has_liked else "\U0001f90d"
    nav.append(InlineKeyboardButton(text=heart, callback_data=f"like_{item_id}"))
    if total > 1:
        nav.append(InlineKeyboardButton(text="\u25b6\ufe0f", callback_data=f"nav_{nav_prefix}_next_{item_id}_{index}"))
    btns.append(nav)

    if photo_count > 1:
        photo_row = []
        if photo_index > 0:
            photo_row.append(InlineKeyboardButton(text="\u2b05\ufe0f Rasm", callback_data=f"photo_prev_{item_id}_{photo_index}"))
        photo_row.append(InlineKeyboardButton(text=f"\U0001f5bc {photo_index+1}/{photo_count}", callback_data="noop"))
        if photo_index < photo_count - 1:
            photo_row.append(InlineKeyboardButton(text="Rasm \u27a1\ufe0f", callback_data=f"photo_next_{item_id}_{photo_index}"))
        btns.append(photo_row)

    if is_free or has_bought:
        btns.append([InlineKeyboardButton(text="\U0001f4e5 Yuklab olish", callback_data=f"download_{item_id}")])
    elif is_paid and not has_bought:
        btns.append([InlineKeyboardButton(text="\U0001f4b0 Sotib olish", callback_data=f"buy_{item_id}")])

    return InlineKeyboardMarkup(inline_keyboard=btns)


def admin_item_edit_keyboard(item_id, index):
    btns = [
        [InlineKeyboardButton(text="\U0001f4dd Nomni o'zgartirish", callback_data=f"edit_name_{item_id}")],
        [InlineKeyboardButton(text="\U0001f4dd Tavsifni o'zgartirish", callback_data=f"edit_desc_{item_id}")],
        [InlineKeyboardButton(text="\U0001f5bc Rasmni o'zgartirish", callback_data=f"edit_photo_{item_id}")],
        [InlineKeyboardButton(text="\U0001f4b0 Narxni o'zgartirish", callback_data=f"edit_price_{item_id}")],
        [InlineKeyboardButton(text="\U0001f4ce Faylni o'zgartirish", callback_data=f"edit_file_{item_id}")],
        [InlineKeyboardButton(text="\u25c0\ufe0f Orqaga", callback_data=f"edit_back_{item_id}_{index}")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=btns)
