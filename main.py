import logging
from datetime import datetime

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

logging.basicConfig(level=logging.INFO)


_users = {}

def _get_user(user_id: int):
    if user_id not in _users:
        _users[user_id] = {"total_he": 0.0, "history": []}
    return _users[user_id]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привіт! Я рахую хлібні одиниці (ХО).\n"
        "Формула: 1 ХО = 10 г вуглеводів.\n"
        "Команди:\n"
        "/add Назва | вага_г | вуглеводи_на_порцію_г\n"
        "Приклад: Хліб | 50 | 5\n"
        "/total — поточний баланс ХО\n"
        "/history — історія порцій\n"
        "/reset — скинути баланс"
    )

async def add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text.split(' ', 1)
    if len(text) < 2:
        await update.message.reply_text("Використовуйте формат: /add Назва | вага_г | вуглеводи_на_порцію_г")
        return

    payload = text[1].strip()
    parts = [p.strip() for p in payload.split('|')]
    if len(parts) != 3:
        await update.message.reply_text("Неправильний формат. Формат: Назва | вага_г | вуглеводи_на_порцію_г")
        return

    name, weight_g_s, carbs_on_portion_s = parts
    try:
        weight_g = float(weight_g_s)
        carbs_on_portion = float(carbs_on_portion_s)
    except ValueError:
        await update.message.reply_text("Вкажи числа після імені: вага_г и вуглеводи_на_порцію_г")
        return

    he = carbs_on_portion / 10.0  # 1 ХО = 10 г вуглеводів
    ud = _get_user(user_id)
    ud["total_he"] += he
    ud["history"].append({"time": datetime.utcnow(), "name": name, "weight_g": weight_g, "carbs_on_portion_g": carbs_on_portion, "he": he})

    await update.message.reply_text(
        f"Додано: {name} {weight_g} г, вуглеводи порції: {carbs_on_portion} г, ХО: {he:.2f}\n"
        f"Баланс ХО: {ud['total_he']:.2f}"
    )

async def total(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ud = _get_user(update.effective_user.id)
    await update.message.reply_text(f"Ваш поточний баланс ХО: {ud['total_he']:.2f}")

async def history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ud = _get_user(update.effective_user.id)
    if not ud["history"]:
        await update.message.reply_text("Історія порожня.")
        return
    lines = []
    for it in ud["history"]:
        t = it["time"].strftime("%Y-%m-%d %H:%M")
        lines.append(f"{t} - {it['name']} {it['weight_g']}г → ХЕ {it['he']:.2f}")
    await update.message.reply_text("\n".join(lines))

async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ud = _get_user(update.effective_user.id)
    ud["total_he"] = 0.0
    ud["history"] = []
    await update.message.reply_text("Баланс ХО скинуто.")

def main():
    TOKEN = "YOUR TELEGRAM_TOKEN"
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("add", add))
    app.add_handler(CommandHandler("total", total))
    app.add_handler(CommandHandler("history", history))
    app.add_handler(CommandHandler("reset", reset))

    app.run_polling()

if __name__ == "__main__":
    main()
