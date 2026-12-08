from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
def main_menu_kb() -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text="🏆 Top", callback_data="menu:top"),
         InlineKeyboardButton(text="📊 Stats", callback_data="menu:stats")],
        [InlineKeyboardButton(text="🎖 Achievements", callback_data="menu:ach"),
         InlineKeyboardButton(text="⬆️ Upload", callback_data="menu:upload")],
        [InlineKeyboardButton(text="👀 Watch", callback_data="menu:watch")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)
def upload_type_kb() -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text="defense.log", callback_data="upload:type:defense")],
        [InlineKeyboardButton(text="shapes.json", callback_data="upload:type:shapes")],
        [InlineKeyboardButton(text="CSV", callback_data="upload:type:csv")],
        [InlineKeyboardButton(text="↩️ Назад", callback_data="menu:home")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)
def watch_kb(enabled: bool) -> InlineKeyboardMarkup:
    text = "Выключить уведомления" if enabled else "Включить уведомления"
    cb = "watch:off" if enabled else "watch:on"
    rows = [
        [InlineKeyboardButton(text=text, callback_data=cb)],
        [InlineKeyboardButton(text="↩️ Назад", callback_data="menu:home")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)