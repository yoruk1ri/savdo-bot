from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InputMediaPhoto, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from config import ADMIN_ID
from database import (
    get_items_by_category, get_item, get_liked_items,
    toggle_like, is_liked, get_likes_count, format_price,
    has_purchased, add_purchase, parse_photos, get_first_photo, get_photo_count,
    add_payment,
)
from keyboards import (
    main_menu, item_navigation_keyboard, CATEGORY_LABELS, CATEGORY_VALUES,
)
from states import PaymentState

router = Router()


def build_caption(item, is_free, user_id=None):
    likes = get_likes_count(item["id"])
    price_text = format_price(item["price"])
    cat_label = CATEGORY_LABELS.get(item["category"], item["category"])
    desc = item["description"] or "tavsif yozilmagan"
    photos = parse_photos(item["photo_id"])
    photo_info = f"\U0001f5bc {len(photos)} ta rasm" if len(photos) > 1 else ""
    return (
        f"#{item['id']} | {cat_label}\n"
        f"\U0001f4db {item['name']}\n"
        f"\U0001f4dd {desc}\n"
        f"\U0001f4b0 {price_text}\n"
        f"\u2764\ufe0f {likes}"
        + (f"\n{photo_info}" if photo_info else "")
    )


@router.message(Command("start"))
async def cmd_start(message: Message):
    user_id = message.from_user.id
    admin = user_id == ADMIN_ID
    name = message.from_user.first_name
    await message.answer(
        f"Assalomu alaykum, {name}!\n"
        f"Minecraft sborka/plugin/mod do\u2018koniga xush kelibsiz!",
        reply_markup=main_menu(is_admin=admin),
    )


@router.message(F.text.in_([v for v in CATEGORY_VALUES.keys()]))
async def show_category_items(message: Message):
    text = message.text
    cat = CATEGORY_VALUES[text]
    items = get_items_by_category(cat)
    if not items:
        await message.answer(f"{text} bo\u2018limida hali hech narsa yo\u2018q.")
        return

    await send_item(message, items, 0, message.from_user.id, "cat")


async def send_item(message, items, index, user_id, nav_prefix="cat", photo_index=0):
    item = items[index]
    liked = is_liked(user_id, item["id"])
    bought = has_purchased(user_id, item["id"])
    is_free = item["price"] == 0
    is_paid = not is_free
    caption = build_caption(item, is_free, user_id)
    photos = parse_photos(item["photo_id"])
    photo_count = len(photos)
    if photo_index >= photo_count:
        photo_index = 0
    photo_id = photos[photo_index] if photos else item["photo_id"]

    await message.answer_photo(
        photo=photo_id,
        caption=caption,
        reply_markup=item_navigation_keyboard(
            item_id=item["id"],
            total=len(items),
            index=index,
            is_free=is_free,
            has_liked=liked,
            has_bought=bought,
            is_paid=is_paid,
            nav_prefix=nav_prefix,
            photo_count=photo_count,
            photo_index=photo_index,
        ),
    )


async def edit_item_message(msg_or_cb, items, index, user_id, nav_prefix="cat", photo_index=0):
    item = items[index]
    liked = is_liked(user_id, item["id"])
    bought = has_purchased(user_id, item["id"])
    is_free = item["price"] == 0
    is_paid = not is_free
    caption = build_caption(item, is_free, user_id)
    photos = parse_photos(item["photo_id"])
    photo_count = len(photos)
    if photo_index >= photo_count:
        photo_index = 0
    photo_id = photos[photo_index] if photos else item["photo_id"]

    await msg_or_cb.message.edit_media(
        InputMediaPhoto(media=photo_id, caption=caption),
        reply_markup=item_navigation_keyboard(
            item_id=item["id"],
            total=len(items),
            index=index,
            is_free=is_free,
            has_liked=liked,
            has_bought=bought,
            is_paid=is_paid,
            nav_prefix=nav_prefix,
            photo_count=photo_count,
            photo_index=photo_index,
        ),
    )


@router.message(F.text == "\u2764\ufe0f Yoqdirganlar")
async def show_liked_items(message: Message):
    user_id = message.from_user.id
    items = get_liked_items(user_id)
    if not items:
        await message.answer("Siz hali hech narsani yoqtirmagansiz.")
        return

    await send_item(message, items, 0, user_id, "like")


@router.callback_query(F.data.startswith("nav_cat_"))
async def navigate_category_items(callback: CallbackQuery):
    parts = callback.data.split("_")
    action = parts[2]
    item_id = int(parts[3])
    cur_index = int(parts[4])
    user_id = callback.from_user.id

    item = get_item(item_id)
    if not item:
        await callback.answer("Sborka topilmadi.")
        return

    cat = item["category"]
    items = get_items_by_category(cat)
    total = len(items)

    if action == "prev":
        new_index = (cur_index - 1) % total
    elif action == "next":
        new_index = (cur_index + 1) % total
    else:
        await callback.answer()
        return

    await edit_item_message(callback, items, new_index, user_id, "cat")
    await callback.answer()


@router.callback_query(F.data.startswith("nav_like_"))
async def navigate_liked_items(callback: CallbackQuery):
    parts = callback.data.split("_")
    action = parts[2]
    item_id = int(parts[3])
    cur_index = int(parts[4])
    user_id = callback.from_user.id

    items = get_liked_items(user_id)
    total = len(items)
    if total == 0:
        await callback.answer("Yoqdirganlar ro\u2018yxati bo\u2018sh.")
        return

    if action == "prev":
        new_index = (cur_index - 1) % total
    elif action == "next":
        new_index = (cur_index + 1) % total
    else:
        await callback.answer()
        return

    await edit_item_message(callback, items, new_index, user_id, "like")
    await callback.answer()


@router.callback_query(F.data.startswith("photo_"))
async def navigate_photos(callback: CallbackQuery):
    parts = callback.data.split("_")
    action = parts[1]
    item_id = int(parts[2])
    cur_photo_index = int(parts[3])

    item = get_item(item_id)
    if not item:
        await callback.answer("Sborka topilmadi.")
        return

    photos = parse_photos(item["photo_id"])
    photo_count = len(photos)
    if photo_count <= 1:
        await callback.answer()
        return

    if action == "prev":
        new_photo_index = (cur_photo_index - 1) % photo_count
    elif action == "next":
        new_photo_index = (cur_photo_index + 1) % photo_count
    else:
        await callback.answer()
        return

    user_id = callback.from_user.id
    liked = is_liked(user_id, item_id)
    bought = has_purchased(user_id, item_id)
    is_free = item["price"] == 0
    is_paid = not is_free
    caption = build_caption(item, is_free, user_id)

    # Determine the current item index and total
    cat = item["category"]
    items = get_items_by_category(cat)
    total = len(items)
    cur_item_index = 0
    for i, it in enumerate(items):
        if it["id"] == item_id:
            cur_item_index = i
            break

    await callback.message.edit_media(
        InputMediaPhoto(media=photos[new_photo_index], caption=caption),
        reply_markup=item_navigation_keyboard(
            item_id=item_id,
            total=total,
            index=cur_item_index,
            is_free=is_free,
            has_liked=liked,
            has_bought=bought,
            is_paid=is_paid,
            nav_prefix="cat",
            photo_count=photo_count,
            photo_index=new_photo_index,
        ),
    )
    await callback.answer(f"Rasm {new_photo_index+1}/{photo_count}")


@router.callback_query(F.data.startswith("like_"))
async def like_item(callback: CallbackQuery):
    item_id = int(callback.data.split("_")[1])
    user_id = callback.from_user.id
    liked = toggle_like(user_id, item_id)
    item = get_item(item_id)
    if not item:
        await callback.answer("Sborka topilmadi.")
        return

    cat = item["category"]
    items = get_items_by_category(cat)
    total = len(items)

    current_index = 0
    for i, it in enumerate(items):
        if it["id"] == item_id:
            current_index = i
            break

    bought = has_purchased(user_id, item_id)
    is_free = item["price"] == 0
    is_paid = not is_free
    caption = build_caption(item, is_free, user_id)
    photos = parse_photos(item["photo_id"])

    await callback.message.edit_caption(
        caption=caption,
        reply_markup=item_navigation_keyboard(
            item_id=item_id,
            total=total,
            index=current_index,
            is_free=is_free,
            has_liked=liked,
            has_bought=bought,
            is_paid=is_paid,
            nav_prefix="cat",
            photo_count=len(photos),
            photo_index=0,
        ),
    )
    await callback.answer("\u2764\ufe0f Yoqtirildi!" if liked else "\U0001f90d Olib tashlandi!")


@router.callback_query(F.data.startswith("buy_"))
async def buy_item(callback: CallbackQuery, state: FSMContext):
    item_id = int(callback.data.split("_")[1])
    user_id = callback.from_user.id
    item = get_item(item_id)
    if not item:
        await callback.answer("Sborka topilmadi.")
        return

    if has_purchased(user_id, item_id):
        await callback.answer("Siz bu sborkani allaqachon sotib olgansiz!")
        return

    await state.set_state(PaymentState.waiting_receipt)
    await state.update_data(pay_item_id=item_id)

    await callback.message.answer(
        f"\U0001f4e5 #{item['id']} - {item['name']}\n"
        f"\U0001f4b0 Narxi: {item['price']:,} so\u02bcm\n\n"
        f"To\u2018lovni amalga oshiring va chek rasmini yuboring.\n"
        f"Admin tomonidan tasdiqlanganidan so\u2018ng sborkani yuklab olishingiz mumkin.",
    )
    await callback.answer()


@router.message(PaymentState.waiting_receipt, F.photo)
async def payment_receipt(message: Message, state: FSMContext):
    data = await state.get_data()
    item_id = data["pay_item_id"]
    user_id = message.from_user.id
    item = get_item(item_id)

    receipt_photo_id = message.photo[-1].file_id
    payment_id = add_payment(user_id, item_id, receipt_photo_id)

    await message.answer(
        f"\u2705 Chek qabul qilindi! Admin tasdiqlashini kuting.\n"
        f"Tasdiqlangandan so\u2018ng sizga xabar beramiz.",
        reply_markup=main_menu(is_admin=(user_id == ADMIN_ID)),
    )
    await state.clear()

    try:
        username = message.from_user.username or message.from_user.first_name
        await message.bot.send_photo(
            ADMIN_ID,
            photo=receipt_photo_id,
            caption=
                f"\U0001f4b3 Yangi to\u2018lov cheki\n"
                f"Foydalanuvchi: @{username} (ID: {user_id})\n"
                f"Sborka: #{item['id']} - {item['name']}\n"
                f"Narxi: {format_price(item['price'])}\n\n"
                f"Tasdiqlash uchun pastdagi tugmalarni bosing:",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[[
                    InlineKeyboardButton(
                        text="\u2705 Tasdiqlash",
                        callback_data=f"adm_confirm_pay_{payment_id}",
                    ),
                    InlineKeyboardButton(
                        text="\u274c Rad etish",
                        callback_data=f"adm_reject_pay_{payment_id}",
                    ),
                ]]
            ),
        )
    except Exception:
        pass


@router.callback_query(F.data.startswith("download_"))
async def download_item(callback: CallbackQuery):
    item_id = int(callback.data.split("_")[1])
    user_id = callback.from_user.id
    item = get_item(item_id)
    if not item:
        await callback.answer("Sborka topilmadi.")
        return

    if item["price"] > 0 and not has_purchased(user_id, item_id):
        await callback.answer("Avval sotib oling!")
        return

    if not item["file_id"]:
        await callback.answer("Fayl topilmadi.")
        return

    await callback.message.answer_document(
        document=item["file_id"],
        caption=f"\U0001f4c1 {item['name']}",
    )
    await callback.answer()
