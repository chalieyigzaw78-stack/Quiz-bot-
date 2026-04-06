import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import random

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

TOKEN = "8560456248:AAFAc0ZoddI3Uaj1f-MvCcQ_UdCutnaHeYo"

QUESTIONS = [
    {"question": "Identify the wrong claim about strategies", "options": ["Strategies need to examine set of trends", "Strategy should not present inconsistency to goals and policies", "Strategies create new value but not competitive advantage", "Strategies should not require too much resources"], "correct": 2, "explanation": "Strategies should create both new value AND competitive advantage."},
    {"question": "In which leadership style does the leader make all decisions?", "options": ["Autocratic style", "Free-rein style", "Transformational style", "Democratic style"], "correct": 0, "explanation": "Autocratic leadership involves centralized decision-making."},
    {"question": "An inspiring, long-term dream about future achievement is?", "options": ["Mission", "Objective", "Vision", "Goal"], "correct": 2, "explanation": "Vision is the long-term aspirational dream."},
    {"question": "Which is a non-probability sampling technique?", "options": ["Judgmental sampling", "Cluster sampling", "Stratified sampling", "Systematic sampling"], "correct": 0, "explanation": "Judgmental sampling relies on researcher's judgment."},
    {"question": "First step in conducting HR development interventions?", "options": ["Evaluation", "Design", "Implementation", "Need assessment"], "correct": 3, "explanation": "Needs assessment must come first."},
]

user_scores = {}
user_sessions = {}

async def start(update, context):
    user_id = update.effective_user.id
    if user_id not in user_scores:
        user_scores[user_id] = {"correct": 0, "total": 0, "points": 0}
    
    keyboard = [
        [InlineKeyboardButton("🎯 START QUIZ", callback_data="menu_quiz")],
        [InlineKeyboardButton("📊 MY SCORE", callback_data="menu_score")],
        [InlineKeyboardButton("🏆 LEADERBOARD", callback_data="menu_leaderboard")],
        [InlineKeyboardButton("🔄 RESET SCORE", callback_data="menu_reset")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("🎓 EXIT EXAM QUIZ BOT\n\nClick a button below!", reply_markup=reply_markup)

async def menu_handler(update, context):
    query = update.callback_query
    await query.answer()
    
    if query.data == "menu_quiz":
        question = random.choice(QUESTIONS)
        user_sessions[query.from_user.id] = question
        keyboard = [[InlineKeyboardButton(opt, callback_data=f"ans_{i}")] for i, opt in enumerate(question["options"])]
        keyboard.append([InlineKeyboardButton("🔙 BACK", callback_data="back_to_menu")])
        await query.edit_message_text(f"❓ {question['question']}", reply_markup=InlineKeyboardMarkup(keyboard))
    
    elif query.data == "menu_score":
        user_id = query.from_user.id
        if user_id not in user_scores or user_scores[user_id]["total"] == 0:
            text = "📊 No attempts yet! Start quiz!"
        else:
            s = user_scores[user_id]
            acc = (s["correct"] / s["total"]) * 100
            text = f"📊 YOUR STATS 📊\n\n✅ Correct: {s['correct']}\n❌ Wrong: {s['total'] - s['correct']}\n📝 Total: {s['total']}\n🎯 Accuracy: {acc:.1f}%\n⭐ Points: {s['points']}"
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 BACK", callback_data="back_to_menu")]]))
    
    elif query.data == "menu_leaderboard":
        if not user_scores:
            text = "🏆 No scores yet!"
        else:
            sorted_users = sorted(user_scores.items(), key=lambda x: x[1]["points"], reverse=True)[:5]
            text = "🏆 TOP 5 LEADERBOARD 🏆\n\n"
            medals = ["🥇", "🥈", "🥉"]
            for i, (uid, s) in enumerate(sorted_users, 1):
                medal = medals[i-1] if i <= 3 else f"{i}."
                text += f"{medal} User {str(uid)[-4:]}: {s['points']} pts\n"
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 BACK", callback_data="back_to_menu")]]))
    
    elif query.data == "menu_reset":
        user_scores[query.from_user.id] = {"correct": 0, "total": 0, "points": 0}
        await query.edit_message_text("✅ Score reset to zero!", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 BACK", callback_data="back_to_menu")]]))
    
    elif query.data == "back_to_menu":
        keyboard = [
            [InlineKeyboardButton("🎯 START QUIZ", callback_data="menu_quiz")],
            [InlineKeyboardButton("📊 MY SCORE", callback_data="menu_score")],
            [InlineKeyboardButton("🏆 LEADERBOARD", callback_data="menu_leaderboard")],
            [InlineKeyboardButton("🔄 RESET SCORE", callback_data="menu_reset")]
        ]
        await query.edit_message_text("🎓 EXIT EXAM QUIZ BOT\n\nClick a button below!", reply_markup=InlineKeyboardMarkup(keyboard))

async def handle_answer(update, context):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    
    if user_id not in user_sessions:
        await query.edit_message_text("Start quiz from menu!")
        return
    
    if user_id not in user_scores:
        user_scores[user_id] = {"correct": 0, "total": 0, "points": 0}
    
    answer = int(query.data.split('_')[1])
    q = user_sessions[user_id]
    
    user_scores[user_id]["total"] += 1
    
    if answer == q["correct"]:
        user_scores[user_id]["correct"] += 1
        user_scores[user_id]["points"] += 10
        text = f"✅ CORRECT! 🎉\n\n{q['explanation']}"
    else:
        correct = q["options"][q["correct"]]
        text = f"❌ WRONG!\n\nCorrect answer: {correct}\n\n{q['explanation']}"
    
    s = user_scores[user_id]
    acc = (s["correct"] / s["total"]) * 100
    text += f"\n\n📊 Score: {s['correct']}/{s['total']} ({acc:.0f}%) | ⭐ {s['points']} pts"
    
    keyboard = [[InlineKeyboardButton("🎯 NEXT QUESTION", callback_data="menu_quiz")], [InlineKeyboardButton("🔙 MAIN MENU", callback_data="back_to_menu")]]
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
    del user_sessions[user_id]

def main():
    bot = Application.builder().token(TOKEN).build()
    bot.add_handler(CommandHandler("start", start))
    bot.add_handler(CallbackQueryHandler(menu_handler, pattern="^menu_"))
    bot.add_handler(CallbackQueryHandler(handle_answer, pattern="^ans_"))
    bot.add_handler(CallbackQueryHandler(lambda q: None, pattern="^back_to_menu$"))
    
    print("🤖 Quiz Bot is running on Railway!")
    print(f"📚 Loaded {len(QUESTIONS)} questions")
    bot.run_polling()

if __name__ == '__main__':
    main()
  
