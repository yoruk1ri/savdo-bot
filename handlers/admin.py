import json

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, InputMediaPhoto
from aiogram.fsm.context import FSMContext

from config import ADMIN_ID
from database import (
    add_item, get_item, get_items_by_category, get_all_categories,
    update_item, delete_item, get_likes_count, format_price,
    parse_photos, get_first_photo, get_photo_count,
    add_payment, get_payment, update_payment_status,
    get_pending_payments, add_purchase,
)
from keyboards import (
    main_menu, admin_menu, back_button, photo_collect_keyboard,
    price_type_keyboard, confirm_keyboard, category_choice_admin,
    item_navigation_keyboard, admin_item_edit_keyboard,
    CATEGORY_LABELS, CATEGORY_VALUES,
)
from states import AddItemState, EditItemState, ChangePriceState, DeleteItemState, PaymentState

router = Router()


def is_admin(user_id):
    return user_id == ADMIN_ID


@router.message(F.text == "\u2699\ufe0f Admin panel")
async def admin_panel(message: Message):
    if not is_admin(message.from_user.id):
        return
    await message.answer("Admin panelga xush kelibsiz!", reply_markup=admin_menu())


@router.message(F.text == "\U0001f519 Orqaga")
async def go_back(message: Message, state: FSMContext):
    await state.clear()
    user_id = message.from_user.id
    if is_admin(user_id):
        await message.answer("Bosh menu:", reply_markup=main_menu(is_admin=True))
    else:
        await message.answer("Bosh menu:", reply_markup=main_menu())


@router.message(F.text == "\u2795 Yangi qo'shish")
async def add_item_start(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.set_state(AddItemState.category)
    await message.answer("Qaysi kategoriyaga qo'shamiz?", reply_markup=category_choice_admin())


@router.message(AddItemState.category)
async def add_item_category(message: Message, state: FSMContext):
    text = message.text
    if text not in CATEGORY_VALUES:
        await message.answer("Iltimos, tugmalardan birini tanlang!")
        return
    cat = CATEGORY_VALUES[text]
    await state.update_data(category=cat, photos=[])
    await state.set_state(AddItemState.photo)
    await message.answer(
        "Rasm(lar) yuboring. Bir nechta rasm tashlashingiz mumkin.\n"
        "Tayyor bo'lgach \u2705 Tayyor tugmasini bosing.",
        reply_markup=photo_collect_keyboard(),
    )


@router.message(AddItemState.photo, F.photo)
async def add_item_photo(message: Message, state: FSMContext):
    data = await state.get_data()
    photos = data.get("photos", [])
    photos.append(message.photo[-1].file_id)
    await state.update_data(photos=photos)
    await message.answer(f"\u2705 Rasm qo'shildi ({len(photos)} ta). Yana rasm tashlang yoki \u2705 Tayyor tugmasini bosing.")


@router.message(AddItemState.photo, F.text == "\u2705 Tayyor")
async def add_item_photos_done(message: Message, state: FSMContext):
    data = await state.get_data()
    photos = data.get("photos", [])
    if not photos:
        await message.answer("Hech bo'lmaganda bitta rasm yuboring!")
        return
    await state.set_state(AddItemState.name)
    await message.answer(f"{len(photos)} ta rasm saqlandi. Endi nomini yozing:", reply_markup=back_button())


@router.message(AddItemState.name)
async def add_item_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(AddItemState.description)
    await message.answer("Tavsif yozing (yoki 'yo'q' yozib o'tkazib keting):", reply_markup=back_button())


@router.message(AddItemState.description)
async def add_item_desc(message: Message, state: FSMContext):
    desc = message.text
    if desc.lower() in ("yo'q", "yoq"):
        desc = ""
    await state.update_data(description=desc)
    await state.set_state(AddItemState.price_type)
    await message.answer("Tekinmi yoki pullikmi?", reply_markup=price_type_keyboard())


@router.message(AddItemState.price_type)
async def add_item_price_type(message: Message, state: FSMContext):
    text = message.text
    if text == "\U0001f193 Tekin":
        await state.update_data(price=0)
        await state.set_state(AddItemState.file)
        await message.answer("Faylni yuboring (plugin/mod/setup fayli):", reply_markup=back_button())
    elif text == "\U0001f4b0 Pullik":
        await state.set_state(AddItemState.price)
        await message.answer("Narxini yozing (so'mda):", reply_markup=back_button())
    else:
        await message.answer("Iltimos, tugmalardan birini tanlang!")


@router.message(AddItemState.price)
async def add_item_price(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Faqat son yozing!")
        return
    await state.update_data(price=int(message.text))
    await state.set_state(AddItemState.file)
    await message.answer("Faylni yuboring (plugin/mod/setup fayli):", reply_markup=back_button())


@router.message(AddItemState.file, F.document)
async def add_item_file(message: Message, state: FSMContext):
    file_id = message.document.file_id
    await state.update_data(file_id=file_id)
    data = await state.get_data()
    price_text = format_price(data["price"])
    first_photo = data["photos"][0] if data.get("photos") else ""
    photo_count = len(data.get("photos", []))
    caption = (
        f"Kategoriya: {CATEGORY_LABELS.get(data['category'], data['category'])}\n"
        f"Nomi: {data['name']}\n"
        f"Tavsif: {data['description'] or 'yozilmagan'}\n"
        f"Rasmlar: {photo_count} ta\n"
        f"Narxi: {price_text}"
    )
    await message.answer_photo(
        photo=first_photo,
        caption=caption,
        reply_markup=confirm_keyboard(),
    )
    await state.set_state(AddItemState.confirm)


@router.message(AddItemState.confirm)
async def add_item_confirm(message: Message, state: FSMContext):
    text = message.text
    if text == "\u2705 Tasdiqlash":
        data = await state.get_data()
        photos_json = json.dumps(data.get("photos", []))
        item_id = add_item(
            category=data["category"],
            name=data["name"],
            description=data.get("description", ""),
            photo_id=photos_json,
            file_id=data["file_id"],
            price=data["price"],
        )
        await message.answer(f"\u2705 Sborka #{item_id} muvaffaqiyatli qo'shildi!", reply_markup=admin_menu())
        await state.clear()
    elif text == "\u274c Bekor qilish":
        await message.answer("Bekor qilindi.", reply_markup=admin_menu())
        await state.clear()
    else:
        await message.answer("Iltimos, tugmalardan birini bosing!")


@router.message(F.text == "\u270f\ufe0f Tahrirlash")
async def edit_item_start(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    categories = get_all_categories()
    if not categories:
        await message.answer("Hali hech qanday sborka qo'shilmagan.")
        return
    await state.set_state(EditItemState.choosing_item)
    await state.update_data(categories=categories, cat_index=0, item_index=0)
    await show_category_for_edit(message, state, categories, 0)


async def show_category_for_edit(message: Message, state: FSMContext, categories, idx):
    cat = categories[idx]
    items = get_items_by_category(cat)
    if not items:
        await message.answer(f"{CATEGORY_LABELS.get(cat, cat)} bo'limida hech narsa yo'q.")
        return
    item = items[0]
    await state.update_data(category=cat, items=items, item_index=0, cat_index=idx, categories=categories)
    await show_item_for_edit(message, item, 0, len(items))


async def show_item_for_edit(message: Message, item, index, total):
    price_text = format_price(item["price"])
    photos = parse_photos(item["photo_id"])
    caption = (
        f"#{item['id']} | {CATEGORY_LABELS.get(item['category'], item['category'])}\n"
        f"\U0001f4db {item['name']}\n"
        f"\U0001f4dd {item['description'] or 'tavsif yozilmagan'}\n"
        f"\U0001f5bc {len(photos)} ta rasm\n"
        f"\U0001f4b0 {price_text}\n"
        f"\U0001f44d {get_likes_count(item['id'])} ta yoqtirish"
    )
    await message.answer_photo(
        photo=get_first_photo(item["photo_id"]),
        caption=caption,
        reply_markup=admin_item_edit_keyboard(item["id"], index),
    )


@router.callback_query(EditItemState.choosing_item, F.data.startswith("edit_name_"))
async def edit_name_cb(callback: CallbackQuery, state: FSMContext):
    item_id = int(callback.data.split("_")[2])
    await state.update_data(edit_item_id=item_id, edit_field="name")
    await state.set_state(EditItemState.waiting_value)
    await callback.message.answer("Yangi nomni yozing:")
    await callback.answer()


@router.callback_query(EditItemState.choosing_item, F.data.startswith("edit_desc_"))
async def edit_desc_cb(callback: CallbackQuery, state: FSMContext):
    item_id = int(callback.data.split("_")[2])
    await state.update_data(edit_item_id=item_id, edit_field="description")
    await state.set_state(EditItemState.waiting_value)
    await callback.message.answer("Yangi tavsifni yozing:")
    await callback.answer()


@router.callback_query(EditItemState.choosing_item, F.data.startswith("edit_photo_"))
async def edit_photo_cb(callback: CallbackQuery, state: FSMContext):
    item_id = int(callback.data.split("_")[2])
    await state.update_data(edit_item_id=item_id, edit_field="photo_id", edit_photos=[])
    await state.set_state(EditItemState.waiting_value)
    await callback.message.answer(
        "Yangi rasm(lar) yuboring. Bir nechta rasm tashlashingiz mumkin.\n"
        "Tayyor bo'lgach \u2705 Tayyor tugmasini bosing.",
        reply_markup=photo_collect_keyboard(),
    )
    await callback.answer()


@router.callback_query(EditItemState.choosing_item, F.data.startswith("edit_price_"))
async def edit_price_cb(callback: CallbackQuery, state: FSMContext):
    item_id = int(callback.data.split("_")[2])
    await state.update_data(edit_item_id=item_id, edit_field="price")
    await state.set_state(EditItemState.waiting_value)
    await callback.message.answer("Yangi narxni yozing (0 bo'lsa tekin):")
    await callback.answer()


@router.callback_query(EditItemState.choosing_item, F.data.startswith("edit_file_"))
async def edit_file_cb(callback: CallbackQuery, state: FSMContext):
    item_id = int(callback.data.split("_")[2])
    await state.update_data(edit_item_id=item_id, edit_field="file_id")
    await state.set_state(EditItemState.waiting_value)
    await callback.message.answer("Yangi fayl yuboring:")
    await callback.answer()


@router.callback_query(EditItemState.choosing_item, F.data.startswith("edit_back_"))
async def edit_back_cb(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    items = data["items"]
    index = int(callback.data.split("_")[2])
    await show_item_for_edit(callback.message, items[index], index, len(items))
    await callback.answer()


@router.message(EditItemState.waiting_value)
async def edit_item_value(message: Message, state: FSMContext):
    data = await state.get_data()
    item_id = data["edit_item_id"]
    field = data["edit_field"]

    if field == "photo_id":
        if message.photo:
            edit_photos = data.get("edit_photos", [])
            edit_photos.append(message.photo[-1].file_id)
            await state.update_data(edit_photos=edit_photos)
            await message.answer(
                f"\u2705 Rasm qo'shildi ({len(edit_photos)} ta). "
                f"Yana rasm tashlang yoki \u2705 Tayyor tugmasini bosing."
            )
        elif message.text == "\u2705 Tayyor":
            edit_photos = data.get("edit_photos", [])
            if not edit_photos:
                await message.answer("Hech bo'lmaganda bitta rasm yuboring!")
                return
            update_item(item_id, "photo_id", json.dumps(edit_photos))
            await message.answer(f"\u2705 Rasmlar o'zgartirildi!", reply_markup=admin_menu())
            await state.clear()
        else:
            await message.answer("Rasm yuboring yoki \u2705 Tayyor tugmasini bosing!")
        return

    if field == "file_id":
        if message.document:
            value = message.document.file_id
        else:
            await message.answer("Iltimos, fayl yuboring!")
            return
    elif field == "price":
        if not message.text or not message.text.isdigit():
            await message.answer("Faqat son yozing!")
            return
        value = int(message.text)
    elif message.text:
        value = message.text
    else:
        await message.answer("Iltimos, matn yuboring!")
        return

    update_item(item_id, field, value)
    await message.answer(f"\u2705 Muvaffaqiyatli o'zgartirildi!", reply_markup=admin_menu())
    await state.clear()


@router.message(F.text == "\U0001f4b0 Narxni o'zgartirish")
async def change_price_start(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    categories = get_all_categories()
    if not categories:
        await message.answer("Hali hech narsa yo'q.")
        return
    await state.set_state(ChangePriceState.choosing_item)
    await state.update_data(categories=categories, cat_index=0, item_index=0)
    await show_category_for_price(message, state, categories, 0)


async def show_category_for_price(message: Message, state: FSMContext, categories, idx):
    cat = categories[idx]
    items = get_items_by_category(cat)
    if not items:
        await message.answer(f"{CATEGORY_LABELS.get(cat, cat)} bo'limida hech narsa yo'q.")
        return
    item = items[0]
    await state.update_data(category=cat, items=items, item_index=0, cat_index=idx)
    await show_item_for_price(message, item, 0, len(items))


async def show_item_for_price(message: Message, item, index, total):
    price_text = format_price(item["price"])
    btns = [
        [
            InlineKeyboardButton(text="\u25c0\ufe0f", callback_data=f"cprice_prev_{item['id']}_{index}"),
            InlineKeyboardButton(text="\U0001f4b0 O'zgartirish", callback_data=f"cprice_set_{item['id']}"),
            InlineKeyboardButton(text="\u25b6\ufe0f", callback_data=f"cprice_next_{item['id']}_{index}"),
        ]
    ]
    caption = (
        f"#{item['id']} | {CATEGORY_LABELS.get(item['category'], item['category'])}\n"
        f"\U0001f4db {item['name']}\n"
        f"\U0001f4b0 {price_text}"
    )
    await message.answer_photo(
        photo=get_first_photo(item["photo_id"]),
        caption=caption,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=btns),
    )


@router.callback_query(ChangePriceState.choosing_item, F.data.startswith("cprice_"))
async def change_price_nav(callback: CallbackQuery, state: FSMContext):
    parts = callback.data.split("_")
    action = parts[1]
    item_id = int(parts[2])
    index = int(parts[3])
    data = await state.get_data()
    items = data["items"]

    if action == "prev":
        index = (index - 1) % len(items)
    elif action == "next":
        index = (index + 1) % len(items)
    elif action == "set":
        await state.update_data(price_item_id=item_id)
        await state.set_state(ChangePriceState.waiting_price)
        await callback.message.answer("Yangi narxni yozing (0 bo'lsa tekin):")
        await callback.answer()
        return

    await state.update_data(item_index=index)
    await show_item_for_price(callback.message, items[index], index, len(items))
    await callback.answer()


@router.message(ChangePriceState.waiting_price)
async def change_price_set(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Faqat son yozing!")
        return
    data = await state.get_data()
    update_item(data["price_item_id"], "price", int(message.text))
    await message.answer(f"\u2705 Narx o'zgartirildi!", reply_markup=admin_menu())
    await state.clear()


@router.message(F.text == "\u274c O'chirish")
async def delete_item_start(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.set_state(DeleteItemState.category)
    await message.answer("Qaysi kategoriyadagi narsani o'chirmoqchisiz?", reply_markup=category_choice_admin())


@router.message(DeleteItemState.category)
async def delete_item_category(message: Message, state: FSMContext):
    text = message.text
    if text == "\U0001f519 Orqaga":
        await state.clear()
        await message.answer("Admin panel:", reply_markup=admin_menu())
        return
    if text not in CATEGORY_VALUES:
        await message.answer("Iltimos, tugmalardan birini tanlang!")
        return
    cat = CATEGORY_VALUES[text]
    items = get_items_by_category(cat)
    if not items:
        await message.answer(f"{text} bo'limida hech narsa yo'q.", reply_markup=admin_menu())
        await state.clear()
        return

    await state.set_state(DeleteItemState.choosing_item)
    await state.update_data(category=cat, item_index=0)
    await show_item_for_delete(message, items[0], 0, len(items))


async def show_item_for_delete(message: Message, item, index, total):
    price_text = format_price(item["price"])
    btns = [
        [
            InlineKeyboardButton(text="\u25c0\ufe0f", callback_data=f"del_prev_{item['id']}_{index}"),
            InlineKeyboardButton(text="\u274c O'chirish", callback_data=f"del_confirm_{item['id']}_{index}"),
            InlineKeyboardButton(text="\u25b6\ufe0f", callback_data=f"del_next_{item['id']}_{index}"),
        ]
    ]
    caption = (
        f"#{item['id']} | {CATEGORY_LABELS.get(item['category'], item['category'])}\n"
        f"\U0001f4db {item['name']}\n"
        f"\U0001f4b0 {price_text}"
    )
    await message.answer_photo(
        photo=get_first_photo(item["photo_id"]),
        caption=caption,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=btns),
    )


async def edit_item_for_delete(callback: CallbackQuery, item, index, total):
    price_text = format_price(item["price"])
    btns = [
        [
            InlineKeyboardButton(text="\u25c0\ufe0f", callback_data=f"del_prev_{item['id']}_{index}"),
            InlineKeyboardButton(text="\u274c O'chirish", callback_data=f"del_confirm_{item['id']}_{index}"),
            InlineKeyboardButton(text="\u25b6\ufe0f", callback_data=f"del_next_{item['id']}_{index}"),
        ]
    ]
    caption = (
        f"#{item['id']} | {CATEGORY_LABELS.get(item['category'], item['category'])}\n"
        f"\U0001f4db {item['name']}\n"
        f"\U0001f4b0 {price_text}"
    )
    await callback.message.edit_media(
        media=InputMediaPhoto(media=get_first_photo(item["photo_id"]), caption=caption),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=btns),
    )


@router.callback_query(DeleteItemState.choosing_item, F.data.startswith("del_"))
async def delete_item_nav(callback: CallbackQuery, state: FSMContext):
    parts = callback.data.split("_")
    action = parts[1]
    item_id = int(parts[2])
    index = int(parts[3])
    data = await state.get_data()
    cat = data.get("category")
    items = get_items_by_category(cat) if cat else []
    if not items:
        await callback.message.answer("Ushbu bo'limda hech narsa yo'q.", reply_markup=admin_menu())
        await state.clear()
        await callback.answer()
        return

    if action == "prev":
        index = (index - 1) % len(items)
        await edit_item_for_delete(callback, items[index], index, len(items))
        await callback.answer()
    elif action == "next":
        index = (index + 1) % len(items)
        await edit_item_for_delete(callback, items[index], index, len(items))
        await callback.answer()
    elif action == "confirm":
        item = get_item(item_id)
        if not item:
            await callback.answer("Mahsulot topilmadi!")
            return
        await state.update_data(delete_item_id=item_id)
        await state.set_state(DeleteItemState.confirm)
        await callback.message.answer(
            f"Rostdan ham #{item_id} - '{item['name']}' ni o'chirmoqchimisiz?",
            reply_markup=confirm_keyboard()
        )
        await callback.answer()


@router.message(DeleteItemState.confirm)
async def delete_item_confirm(message: Message, state: FSMContext):
    if message.text == "\u2705 Tasdiqlash":
        data = await state.get_data()
        delete_item(data["delete_item_id"])
        await message.answer("\u2705 Sborka o'chirildi!", reply_markup=admin_menu())
        await state.clear()
    elif message.text == "\u274c Bekor qilish":
        await message.answer("Bekor qilindi.", reply_markup=admin_menu())
        await state.clear()
    else:
        await message.answer("Tugmalardan birini bosing!")


@router.callback_query(F.data.startswith("adm_confirm_pay_"))
async def admin_confirm_payment(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Ruxsat yo'q!")
        return
    payment_id = int(callback.data.split("_")[3])
    update_payment_status(payment_id, "confirmed")
    payment = get_payment(payment_id)
    add_purchase(payment["user_id"], payment["item_id"])
    item = get_item(payment["item_id"])
    await callback.message.edit_caption(
        caption=callback.message.caption + "\n\n\u2705 To'lov tasdiqlandi!",
        reply_markup=None,
    )
    try:
        await callback.bot.send_message(
            payment["user_id"],
            f"\u2705 #{item['id']} - {item['name']} uchun to'lovingiz tasdiqlandi!\n"
            f"Endi sborkani ochib \U0001f4e5 Yuklab olish tugmasini bosishingiz mumkin.",
        )
    except Exception:
        pass
    await callback.answer("\u2705 To'lov tasdiqlandi!")


@router.callback_query(F.data.startswith("adm_reject_pay_"))
async def admin_reject_payment(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Ruxsat yo'q!")
        return
    payment_id = int(callback.data.split("_")[3])
    update_payment_status(payment_id, "rejected")
    payment = get_payment(payment_id)
    item = get_item(payment["item_id"])
    await callback.message.edit_caption(
        caption=callback.message.caption + "\n\n\u274c To'lov rad etildi!",
        reply_markup=None,
    )
    try:
        await callback.bot.send_message(
            payment["user_id"],
            f"\u274c #{item['id']} - {item['name']} uchun to'lovingiz rad etildi.\n"
            f"Iltimos, admin bilan bog'laning.",
        )
    except Exception:
        pass
    await callback.answer("\u274c Rad etildi!")
