"""
AMIR VPN - Telegram bot starter with Persian inline menu.

Requirements:
  pip install "python-telegram-bot>=21,<23"

Set environment variables:
  BOT_TOKEN   = a fresh token from @BotFather (keep private)
  ADMIN_ID    = your numeric Telegram user ID (optional)

Run:
  python amir_vpn_bot.py

This starter does NOT claim to provide live VPN/proxy service. It displays
availability only from endpoints you add after confirming you own them or
have permission to share them. Public proxy links are intentionally empty.
"""

import os
import logging
from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup,
)
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, ContextTypes,
)

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=logging.INFO,
)
log = logging.getLogger("amir-vpn")

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
ADMIN_ID = os.getenv("ADMIN_ID", "").strip()

COUNTRIES = {
    "de": "🇩🇪 آلمان",
    "fi": "🇫🇮 فنلاند",
    "nl": "🇳🇱 هلند",
    "tr": "🇹🇷 ترکیه",
    "ir": "🇮🇷 ایران",
}

# Add only proxy endpoints you own or are explicitly authorized to distribute.
# Keep credentials private. Example:
# PROXIES = {"de": ["https://t.me/proxy?server=YOUR_SERVER&port=YOUR_PORT&secret=YOUR_SECRET"]}
PROXIES = {country: [] for country in COUNTRIES}


def main_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🌐 دریافت پروکسی رایگان", callback_data="countries")],
        [
            InlineKeyboardButton("🌍 انتخاب کشور", callback_data="countries"),
            InlineKeyboardButton("🔄 وضعیت منابع", callback_data="status"),
        ],
        [
            InlineKeyboardButton("📱 آموزش اتصال", callback_data="android"),
            InlineKeyboardButton("ℹ️ درباره پروژه", callback_data="about"),
        ],
        [InlineKeyboardButton("🛠 پشتیبانی", callback_data="support")],
    ])


def back_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("⬅️ بازگشت به منوی اصلی", callback_data="home")]
    ])


def countries_keyboard() -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(label, callback_data=f"country:{key}")]
        for key, label in COUNTRIES.items()
    ]
    rows.append([InlineKeyboardButton("⬅️ منوی اصلی", callback_data="home")])
    return InlineKeyboardMarkup(rows)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        "💙 به ربات *AMIR VPN* خوش آمدی!\n\n"
        "پروژه‌ای آزمایشی برای نمایش منابع پروکسی مجاز و راهنمای اتصال.\n"
        "از دکمه‌های زیر استفاده کن:"
    )
    await update.effective_message.reply_text(
        text, parse_mode="Markdown", reply_markup=main_keyboard()
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(
        "دستورات ربات:\n/start — منوی اصلی\n/help — راهنما"
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    data = query.data or ""

    if data == "home":
        await query.edit_message_text(
            "💙 منوی اصلی AMIR VPN\nیکی از گزینه‌ها رو انتخاب کن:",
            reply_markup=main_keyboard(),
        )
        return

    if data == "countries":
        await query.edit_message_text(
            "🌍 کشور موردنظرت رو انتخاب کن:",
            reply_markup=countries_keyboard(),
        )
        return

    if data.startswith("country:"):
        key = data.split(":", 1)[1]
        if key not in COUNTRIES:
            await query.edit_message_text("کشور نامعتبره.", reply_markup=back_keyboard())
            return
        links = PROXIES.get(key, [])
        if links:
            message = (
                f"{COUNTRIES[key]}\n\n"
                "منابع ثبت‌شده:\n" + "\n".join(f"• {link}" for link in links) +
                "\n\nفقط از منابعی استفاده کن که به ارائه‌دهنده‌شون اعتماد داری."
            )
        else:
            message = (
                f"{COUNTRIES[key]}\n\n"
                "فعلاً منبع پروکسیِ مجاز و تأییدشده‌ای برای این کشور ثبت نشده.\n"
                "وقتی منبع معتبر اضافه بشه، از همین قسمت نمایش داده می‌شه."
            )
        await query.edit_message_text(
            message,
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🌍 انتخاب کشور دیگر", callback_data="countries")],
                [InlineKeyboardButton("⬅️ منوی اصلی", callback_data="home")],
            ]),
            disable_web_page_preview=True,
        )
        return

    if data == "status":
        total = sum(len(items) for items in PROXIES.values())
        await query.edit_message_text(
            "📡 وضعیت منابع Amir VPN\n\n"
            f"تعداد لینک‌های ثبت‌شده: {total}\n"
            "وضعیت اتصال زنده: هنوز پایشگر سرور متصل نشده است.\n\n"
            "این ربات تا زمان اتصال منابع واقعی، وضعیت آنلاین یا سرعت ساختگی نشان نمی‌دهد.",
            reply_markup=back_keyboard(),
        )
        return

    if data == "android":
        await query.edit_message_text(
            "📱 راهنمای کلی اندروید\n\n"
            "۱. برنامه سازگار را فقط از منبع رسمی نصب کن.\n"
            "۲. لینک را فقط از منبعی باز کن که به آن اعتماد داری.\n"
            "۳. مجوزها و سیاست حریم خصوصی برنامه را بررسی کن.\n"
            "۴. اطلاعات حساس و رمزهای شخصی را از طریق پروکسی ناشناس ارسال نکن.",
            reply_markup=back_keyboard(),
        )
        return

    if data == "about":
        await query.edit_message_text(
            "💙 درباره AMIR VPN\n\n"
            "یک پروژه آزمایشی رایگان با هدف فهرست‌کردن منابع مجاز و ارائه راهنمای اتصال.\n"
            "پروژه مستقل است و وابستگی یا دسترسی مدیریتی به Nova Proxy ندارد.",
            reply_markup=back_keyboard(),
        )
        return

    if data == "support":
        await query.edit_message_text(
            "🛠 برای پشتیبانی، از طریق مدیر پروژه پیگیری کن.\n"
            "بخش پشتیبانی مستقیم هنوز تنظیم نشده است.",
            reply_markup=back_keyboard(),
        )
        return


async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if not ADMIN_ID or not user or str(user.id) != ADMIN_ID:
        await update.effective_message.reply_text("این بخش فقط برای مدیر رباته.")
        return
    total = sum(len(items) for items in PROXIES.values())
    await update.effective_message.reply_text(
        "⚙️ پنل مدیر\n\n"
        f"تعداد کشورها: {len(COUNTRIES)}\n"
        f"تعداد لینک‌های ثبت‌شده: {total}\n"
        "برای افزودن منابع، فهرست PROXIES در فایل برنامه باید توسط مدیر ویرایش شود."
    )


def main() -> None:
    if not BOT_TOKEN:
        raise SystemExit(
            "BOT_TOKEN تنظیم نشده. یک توکن تازه از @BotFather بگیر و آن را "
            "در متغیر محیطی BOT_TOKEN قرار بده؛ توکن را در چت نفرست."
        )

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("admin", admin_command))
    app.add_handler(CallbackQueryHandler(button_handler))
    log.info("AMIR VPN bot is starting")
    app.run_polling()


if __name__ == "__main__":
    main()
