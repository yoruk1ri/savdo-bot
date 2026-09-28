from aiogram import BaseMiddleware, Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

import config

verified_users = set()
router = Router()


def get_channels_text():
    if not config.REQUIRED_CHANNELS:
        return ""
    text = "Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling:\n\n"
    for i, ch in enumerate(config.REQUIRED_CHANNELS, 1):
        text += f"{i}. {ch}\n"
    text += "\nObuna bo'lgach pastdagi tugmani bosing."
    return text


def get_subscription_keyboard():
    btns = []
    for ch in config.REQUIRED_CHANNELS:
        name = ch.replace("@", "")
        btns.append([InlineKeyboardButton(text=f"\U0001f4e2 {ch}", url=f"https://t.me/{name}")])
    btns.append([InlineKeyboardButton(text="\u2705 Tekshirish", callback_data="check_sub")])
    return InlineKeyboardMarkup(inline_keyboard=btns)


@router.callback_query(F.data == "check_sub")
async def check_subscription(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    not_subscribed = []
    for ch in config.REQUIRED_CHANNELS:
        try:
            member = await callback.bot.get_chat_member(chat_id=ch, user_id=user_id)
            if member.status in ("left", "kicked"):
                not_subscribed.append(ch)
        except Exception:
            not_subscribed.append(ch)

    if not_subscribed:
        await callback.answer(
            "Siz hali ham kanallarga obuna bo'lmagansiz!\n"
            "Avval kanallarga obuna bo'ling, so'ng tekshirish tugmasini bosing.",
            show_alert=True,
        )
    else:
        verified_users.add(user_id)
        await state.clear()
        await callback.message.edit_text(
            "\u2705 Obuna tasdiqlandi! Botdan foydalanishingiz mumkin.\n\n/start"
        )
        await callback.answer("\u2705 Obuna tasdiqlandi!")


class SubscriptionMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        if not config.REQUIRED_CHANNELS:
            return await handler(event, data)

        if isinstance(event, (Message, CallbackQuery)):
            user_id = event.from_user.id

            if user_id == config.ADMIN_ID:
                return await handler(event, data)

            if isinstance(event, Message) and event.text and event.text.startswith("/start"):
                return await handler(event, data)

            if isinstance(event, CallbackQuery) and event.data == "check_sub":
                return await handler(event, data)

            if user_id not in verified_users:
                not_subscribed = []
                for ch in config.REQUIRED_CHANNELS:
                    try:
                        member = await event.bot.get_chat_member(chat_id=ch, user_id=user_id)
                        if member.status in ("left", "kicked"):
                            not_subscribed.append(ch)
                    except Exception:
                        not_subscribed.append(ch)

                if not_subscribed:
                    if isinstance(event, Message):
                        await event.answer(
                            get_channels_text(),
                            reply_markup=get_subscription_keyboard(),
                        )
                    elif isinstance(event, CallbackQuery):
                        await event.answer(
                            "Iltimos, avval kanallarga obuna bo'ling!",
                            show_alert=True,
                        )
                    return
                else:
                    verified_users.add(user_id)

        return await handler(event, data)
