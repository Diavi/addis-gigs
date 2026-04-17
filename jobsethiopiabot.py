import os
import json
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ChatMemberStatus
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)

# Configuration
BOT_TOKEN = '8210153844:AAGfsgfYKbhG4kU8G2BR84eOVs5VAZFEt-E'
CHANNEL_USERNAME = '@AddisGigs11'
ADMIN_IDS = [7474592277]

# Addis Ababa neighbourhoods
NEIGHBOURHOODS = [
    "Bole", "Kazanchis", "Piassa", "Merkato", "Lideta",
    "Gerji", "CMC", "Ayat", "Sarbet", "Megenagna",
    "4 Kilo", "6 Kilo", "Kolfe", "Akaki", "Nifas Silk"
]

# Job categories
CATEGORIES = [
    "🏗 Construction / ግንባታ",
    "🍽 Restaurant / ምግብ ቤት",
    "🚚 Delivery / ዴሊቨሪ",
    "🧹 Cleaning / ጽዳት",
    "🏪 Shop / ሱቅ",
    "📦 Loading & Moving / ጭነት",
    "👶 Babysitting / ልጅ ጠባቂ",
    "💻 IT / ቴክኖሎጂ",
    "🔧 Repair / ጥገና",
    "📋 Other / ሌላ"
]

# Storage files
DATA_DIR = os.path.dirname(os.path.abspath(__file__))
USERS_FILE = os.path.join(DATA_DIR, 'users.json')
JOBS_FILE = os.path.join(DATA_DIR, 'jobs.json')
WORKERS_FILE = os.path.join(DATA_DIR, 'workers.json')

users = {}
jobs = []
workers = []

def save_data():
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, ensure_ascii=False)
    with open(JOBS_FILE, 'w') as f:
        json.dump(jobs, f, ensure_ascii=False)
    with open(WORKERS_FILE, 'w') as f:
        json.dump(workers, f, ensure_ascii=False)

def load_data():
    global users, jobs, workers
    try:
        with open(USERS_FILE, 'r') as f:
            users = json.load(f)
    except:
        users = {}
    try:
        with open(JOBS_FILE, 'r') as f:
            jobs = json.load(f)
    except:
        jobs = []
    try:
        with open(WORKERS_FILE, 'r') as f:
            workers = json.load(f)
    except:
        workers = []

def get_main_menu():
    keyboard = [
        [InlineKeyboardButton("💼 Post a Gig | ሥራ ለጥፍ", callback_data='role_client')],
        [InlineKeyboardButton("👷 Find Work | ሥራ ፈልግ", callback_data='role_worker')],
        [InlineKeyboardButton("📋 Browse Gigs | ሥራዎችን ይመልከቱ", callback_data='browse_jobs')],
        [InlineKeyboardButton("👥 Browse Workers | ሠራተኞችን ይመልከቱ", callback_data='browse_workers')],
        [InlineKeyboardButton("👤 My Profile | የእኔ መገለጫ", callback_data='my_profile')],
    ]
    return InlineKeyboardMarkup(keyboard)

def neighbourhood_keyboard(prefix):
    keyboard = []
    row = []
    for i, n in enumerate(NEIGHBOURHOODS):
        row.append(InlineKeyboardButton(n, callback_data=f'{prefix}_area_{n}'))
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    return InlineKeyboardMarkup(keyboard)

def category_keyboard(prefix):
    keyboard = [[InlineKeyboardButton(cat, callback_data=f'{prefix}_cat_{i}')] for i, cat in enumerate(CATEGORIES)]
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    welcome = (
        "👋 *Welcome to Addis Gigs!*\n"
        "የአዲስ ጊጉስ እንኳን ደህና መጡ!\n\n"
        "🇪🇹 Connect workers & businesses in Addis Ababa\n"
        "አዲስ አበባ ውስጥ ሠራተኞችን እና ቢዝነሶችን ያገናኛል\n\n"
        "What would you like to do?\n"
        "ምን ማድረግ ይፈልጋሉ?"
    )
    await update.message.reply_text(welcome, parse_mode='Markdown', reply_markup=get_main_menu())

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user_id = query.from_user.id

    # Main menu
    if data == 'main_menu':
        context.user_data.clear()
        await query.edit_message_text(
            "🏠 Main Menu | ዋና ምናሌ",
            reply_markup=get_main_menu()
        )
        return

    # My profile
    if data == 'my_profile':
        await show_profile(query, user_id)
        return

    # Delete my listing
    if data == 'delete_profile':
        await delete_profile(query, user_id)
        return

    # Browse jobs - show filter first
    if data == 'browse_jobs':
        keyboard = [
            [InlineKeyboardButton("📋 All Gigs | ሁሉም ሥራዎች", callback_data='jobs_all')],
            [InlineKeyboardButton("📍 By Area | በአካባቢ", callback_data='jobs_by_area')],
            [InlineKeyboardButton("🏠 Main Menu", callback_data='main_menu')],
        ]
        await query.edit_message_text(
            "📋 *Browse Gigs | ሥራዎችን ይመልከቱ*\n\nHow would you like to filter?\nእንዴት መፈለግ ይፈልጋሉ?",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return

    if data == 'jobs_all':
        await show_jobs(query, context)
        return

    if data == 'jobs_by_area':
        await query.edit_message_text(
            "📍 Select area | አካባቢ ይምረጡ:",
            reply_markup=neighbourhood_keyboard('filter')
        )
        return

    if data.startswith('filter_area_'):
        area = data.replace('filter_area_', '')
        await show_jobs(query, context, area=area)
        return

    # Browse workers
    if data == 'browse_workers':
        await show_workers(query, context)
        return

    # Apply for job
    if data.startswith('apply_'):
        job_id = int(data.split('_')[1])
        await apply_for_job(query, context, job_id)
        return

    # Contact worker
    if data.startswith('contact_worker_'):
        worker_id = int(data.split('_')[2])
        await contact_worker(query, context, worker_id)
        return

    # --- WORKER REGISTRATION ---
    if data == 'role_worker':
        context.user_data.clear()
        context.user_data['registering_as'] = 'worker'
        context.user_data['step'] = 'name'
        await query.edit_message_text(
            "👷 *Worker Registration | ሠራተኛ ምዝገባ*\n\n"
            "Step 1/5: What is your full name?\n"
            "ደረጃ 1/5: ሙሉ ስምዎ ምንድነው?"
        )
        return

    if data.startswith('worker_area_'):
        area = data.replace('worker_area_', '')
        context.user_data['area'] = area
        context.user_data['step'] = 'category'
        await query.edit_message_text(
            "👷 *Worker Registration | ሠራተኛ ምዝገባ*\n\n"
            "Step 3/5: Select your work category:\n"
            "ደረጃ 3/5: የሥራ ዓይነት ይምረጡ:",
            reply_markup=category_keyboard('worker')
        )
        return

    if data.startswith('worker_cat_'):
        cat_idx = int(data.replace('worker_cat_', ''))
        context.user_data['category'] = CATEGORIES[cat_idx]
        context.user_data['step'] = 'skills'
        await query.edit_message_text(
            "👷 *Worker Registration | ሠራተኛ ምዝገባ*\n\n"
            "Step 4/5: Describe your skills & experience:\n"
            "ደረጃ 4/5: ክህሎቶችዎን እና ልምድዎን ይግለጹ:"
        )
        return

    # --- CLIENT REGISTRATION ---
    if data == 'role_client':
        context.user_data.clear()
        context.user_data['registering_as'] = 'client'
        context.user_data['step'] = 'company'
        await query.edit_message_text(
            "💼 *Post a Gig | ሥራ ለጥፍ*\n\n"
            "Step 1/6: Your business/company name:\n"
            "ደረጃ 1/6: የቢዝነስ/ኩባንያ ስም:"
        )
        return

    if data.startswith('client_area_'):
        area = data.replace('client_area_', '')
        context.user_data['area'] = area
        context.user_data['step'] = 'category'
        await query.edit_message_text(
            "💼 *Post a Gig | ሥራ ለጥፍ*\n\n"
            "Step 3/6: Select job category:\n"
            "ደረጃ 3/6: የሥራ ዓይነት ይምረጡ:",
            reply_markup=category_keyboard('client')
        )
        return

    if data.startswith('client_cat_'):
        cat_idx = int(data.replace('client_cat_', ''))
        context.user_data['category'] = CATEGORIES[cat_idx]
        context.user_data['step'] = 'description'
        await query.edit_message_text(
            "💼 *Post a Gig | ሥራ ለጥፍ*\n\n"
            "Step 4/6: Describe the job (what needs to be done, when, how many people):\n"
            "ደረጃ 4/6: ሥራውን ይግለጹ (ምን፣ መቼ፣ ስንት ሰው):"
        )
        return

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text.strip()

    if 'registering_as' not in context.user_data:
        await update.message.reply_text(
            "Use /start to begin.\nለመጀመር /start ይጠቀሙ።",
            reply_markup=get_main_menu()
        )
        return

    role = context.user_data['registering_as']
    step = context.user_data.get('step')

    # --- WORKER FLOW ---
    if role == 'worker':
        if step == 'name':
            context.user_data['name'] = text
            context.user_data['step'] = 'area'
            await update.message.reply_text(
                "👷 *Worker Registration | ሠራተኛ ምዝገባ*\n\n"
                "Step 2/5: Select your area in Addis:\n"
                "ደረጃ 2/5: አካባቢዎን ይምረጡ:",
                parse_mode='Markdown',
                reply_markup=neighbourhood_keyboard('worker')
            )

        elif step == 'skills':
            context.user_data['skills'] = text
            context.user_data['step'] = 'phone'
            await update.message.reply_text(
                "👷 *Worker Registration | ሠራተኛ ምዝገባ*\n\n"
                "Step 5/5: Your phone number (e.g. 0911123456):\n"
                "ደረጃ 5/5: ስልክ ቁጥርዎ:",
                parse_mode='Markdown'
            )

        elif step == 'phone':
            if not text.replace('+', '').replace(' ', '').isdigit() or len(text.replace('+','').replace(' ','')) < 9:
                await update.message.reply_text("❌ Please enter a valid phone number.\nትክክለኛ ስልክ ቁጥር ያስገቡ።")
                return

            worker = {
                'user_id': user_id,
                'username': update.effective_user.username,
                'name': context.user_data['name'],
                'area': context.user_data['area'],
                'category': context.user_data['category'],
                'skills': context.user_data['skills'],
                'phone': text,
                'created_at': datetime.now().isoformat()
            }

            # Remove old profile if exists
            global workers
            workers = [w for w in workers if w['user_id'] != user_id]
            workers.append(worker)
            users[str(user_id)] = {'role': 'worker', **worker}
            save_data()

            keyboard = [
                [InlineKeyboardButton("📋 Browse Gigs | ሥራዎችን ይመልከቱ", callback_data='browse_jobs')],
                [InlineKeyboardButton("👤 My Profile | የእኔ መገለጫ", callback_data='my_profile')],
                [InlineKeyboardButton("🏠 Main Menu", callback_data='main_menu')],
            ]

            await update.message.reply_text(
                f"✅ *Registered! | ተመዝግበዋል!*\n\n"
                f"📛 Name: {worker['name']}\n"
                f"📍 Area: {worker['area']}\n"
                f"🏷 Category: {worker['category']}\n"
                f"🛠 Skills: {worker['skills']}\n"
                f"📞 Phone: {worker['phone']}\n\n"
                f"Your profile is now live on {CHANNEL_USERNAME}!\n"
                f"መገለጫዎ አሁን በ{CHANNEL_USERNAME} ላይ ይታያል!",
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(keyboard)
            )

            await post_worker_to_channel(context, worker)
            context.user_data.clear()

    # --- CLIENT FLOW ---
    elif role == 'client':
        if step == 'company':
            context.user_data['company'] = text
            context.user_data['step'] = 'area'
            await update.message.reply_text(
                "💼 *Post a Gig | ሥራ ለጥፍ*\n\n"
                "Step 2/6: Where in Addis is the job?\n"
                "ደረጃ 2/6: ሥራው የት አካባቢ ነው?",
                parse_mode='Markdown',
                reply_markup=neighbourhood_keyboard('client')
            )

        elif step == 'description':
            context.user_data['description'] = text
            context.user_data['step'] = 'pay'
            await update.message.reply_text(
                "💼 *Post a Gig | ሥራ ለጥፍ*\n\n"
                "Step 5/6: What is the pay? (e.g. 500 ETB/day, Negotiable)\n"
                "ደረጃ 5/6: ክፍያው ስንት ነው? (ለምሳሌ 500 ብር/ቀን, ይደራደራሉ)",
                parse_mode='Markdown'
            )

        elif step == 'pay':
            context.user_data['pay'] = text
            context.user_data['step'] = 'phone'
            await update.message.reply_text(
                "💼 *Post a Gig | ሥራ ለጥፍ*\n\n"
                "Step 6/6: Your contact phone number:\n"
                "ደረጃ 6/6: ስልክ ቁጥርዎ:",
                parse_mode='Markdown'
            )

        elif step == 'phone':
            if not text.replace('+', '').replace(' ', '').isdigit() or len(text.replace('+','').replace(' ','')) < 9:
                await update.message.reply_text("❌ Please enter a valid phone number.\nትክክለኛ ስልክ ቁጥር ያስገቡ።")
                return

            job = {
                'id': len(jobs) + 1,
                'user_id': user_id,
                'username': update.effective_user.username,
                'company': context.user_data['company'],
                'area': context.user_data['area'],
                'category': context.user_data['category'],
                'description': context.user_data['description'],
                'pay': context.user_data['pay'],
                'phone': text,
                'applications': 0,
                'created_at': datetime.now().isoformat()
            }
            jobs.append(job)
            save_data()

            keyboard = [
                [InlineKeyboardButton("👥 Browse Workers | ሠራተኞችን ይመልከቱ", callback_data='browse_workers')],
                [InlineKeyboardButton("💼 Post Another | ሌላ ሥራ ለጥፍ", callback_data='role_client')],
                [InlineKeyboardButton("🏠 Main Menu", callback_data='main_menu')],
            ]

            await update.message.reply_text(
                f"✅ *Gig Posted! | ሥራ ተለጠፈ!*\n\n"
                f"🏢 Company: {job['company']}\n"
                f"📍 Area: {job['area']}\n"
                f"🏷 Category: {job['category']}\n"
                f"📝 Job: {job['description']}\n"
                f"💰 Pay: {job['pay']}\n"
                f"📞 Contact: {job['phone']}\n\n"
                f"Posted to {CHANNEL_USERNAME}!\n"
                f"በ{CHANNEL_USERNAME} ላይ ተለጠፈ!",
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(keyboard)
            )

            await post_job_to_channel(context, job)
            context.user_data.clear()

async def show_jobs(query, context, area=None):
    filtered = [j for j in jobs if not area or j.get('area') == area]

    if not filtered:
        msg = "📋 No gigs available"
        if area:
            msg += f" in {area}"
        msg += ".\nሥራ አልተገኘም።"
        keyboard = [[InlineKeyboardButton("🏠 Main Menu", callback_data='main_menu')]]
        await query.edit_message_text(msg, reply_markup=InlineKeyboardMarkup(keyboard))
        return

    # Store job list in context for pagination
    context.user_data['job_list'] = [j['id'] for j in filtered[-20:]]
    context.user_data['job_idx'] = 0
    await show_job_card(query, context)

async def show_job_card(query, context):
    job_list = context.user_data.get('job_list', [])
    idx = context.user_data.get('job_idx', 0)

    if not job_list or idx >= len(job_list):
        await query.edit_message_text("No more gigs.\nሌላ ሥራ የለም።")
        return

    job_id = job_list[idx]
    job = next((j for j in jobs if j['id'] == job_id), None)
    if not job:
        return

    text = (
        f"💼 *Gig #{job['id']}* ({idx+1}/{len(job_list)})\n\n"
        f"🏢 *{job['company']}*\n"
        f"📍 Area: {job.get('area', 'N/A')}\n"
        f"🏷 Category: {job.get('category', 'N/A')}\n"
        f"📝 {job['description']}\n"
        f"💰 Pay: {job['pay']}\n"
        f"👥 Applications: {job.get('applications', 0)}\n"
        f"🕐 Posted: {job['created_at'][:10]}"
    )

    keyboard = []
    nav = []
    if idx > 0:
        nav.append(InlineKeyboardButton("⬅️ Prev", callback_data='job_prev'))
    if idx < len(job_list) - 1:
        nav.append(InlineKeyboardButton("Next ➡️", callback_data='job_next'))
    if nav:
        keyboard.append(nav)
    keyboard.append([InlineKeyboardButton("✅ Apply | ያመልክቱ", callback_data=f'apply_{job_id}')])
    keyboard.append([InlineKeyboardButton("🏠 Main Menu", callback_data='main_menu')])

    await query.edit_message_text(text, parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(keyboard))

async def show_workers(query, context):
    if not workers:
        keyboard = [[InlineKeyboardButton("🏠 Main Menu", callback_data='main_menu')]]
        await query.edit_message_text(
            "👥 No workers registered yet.\nሠራተኞች እስካሁን አልተመዘገቡም።",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return

    context.user_data['worker_list'] = [w['user_id'] for w in workers[-20:]]
    context.user_data['worker_idx'] = 0
    await show_worker_card(query, context)

async def show_worker_card(query, context):
    worker_list = context.user_data.get('worker_list', [])
    idx = context.user_data.get('worker_idx', 0)

    if not worker_list or idx >= len(worker_list):
        await query.edit_message_text("No more workers.\nሌላ ሠራተኛ የለም።")
        return

    worker_id = worker_list[idx]
    worker = next((w for w in workers if w['user_id'] == worker_id), None)
    if not worker:
        return

    text = (
        f"👷 *{worker['name']}* ({idx+1}/{len(worker_list)})\n\n"
        f"📍 Area: {worker.get('area', 'N/A')}\n"
        f"🏷 Category: {worker.get('category', 'N/A')}\n"
        f"🛠 Skills: {worker['skills']}\n"
        f"🕐 Registered: {worker['created_at'][:10]}"
    )

    keyboard = []
    nav = []
    if idx > 0:
        nav.append(InlineKeyboardButton("⬅️ Prev", callback_data='worker_prev'))
    if idx < len(worker_list) - 1:
        nav.append(InlineKeyboardButton("Next ➡️", callback_data='worker_next'))
    if nav:
        keyboard.append(nav)
    keyboard.append([InlineKeyboardButton("📞 Contact | ያነጋግሩ", callback_data=f'contact_worker_{worker_id}')])
    keyboard.append([InlineKeyboardButton("🏠 Main Menu", callback_data='main_menu')])

    await query.edit_message_text(text, parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(keyboard))

async def apply_for_job(query, context, job_id):
    user_id = query.from_user.id
    job = next((j for j in jobs if j['id'] == job_id), None)

    if not job:
        await query.edit_message_text("❌ Gig not found.\nሥራ አልተገኘም።")
        return

    job['applications'] = job.get('applications', 0) + 1
    save_data()

    username = query.from_user.username
    contact = f"@{username}" if username else "No username"

    # Notify the job poster
    try:
        await context.bot.send_message(
            chat_id=job['user_id'],
            text=(
                f"🔔 *New Application! | አዲስ ማመልከቻ!*\n\n"
                f"Someone applied to your gig: *{job['description'][:50]}*\n\n"
                f"Applicant: {contact}\n"
                f"Contact them directly on Telegram."
            ),
            parse_mode='Markdown'
        )
    except:
        pass

    keyboard = [[InlineKeyboardButton("🏠 Main Menu", callback_data='main_menu')]]
    await query.edit_message_text(
        f"✅ *Applied! | ተመዝግበዋል!*\n\n"
        f"The business will contact you soon.\n"
        f"ቢዝነሱ በቅርቡ ያነጋግርዎታል።\n\n"
        f"📞 Their number: {job['phone']}",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def contact_worker(query, context, worker_id):
    worker = next((w for w in workers if w['user_id'] == worker_id), None)

    if not worker:
        await query.edit_message_text("❌ Worker not found.\nሠራተኛ አልተገኘም።")
        return

    username = f"@{worker['username']}" if worker.get('username') else "No Telegram username"
    keyboard = [[InlineKeyboardButton("🏠 Main Menu", callback_data='main_menu')]]

    await query.edit_message_text(
        f"📞 *Contact Info | የእውቂያ መረጃ*\n\n"
        f"👷 Name: {worker['name']}\n"
        f"📍 Area: {worker.get('area', 'N/A')}\n"
        f"🛠 Skills: {worker['skills']}\n"
        f"📞 Phone: {worker['phone']}\n"
        f"💬 Telegram: {username}",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def show_profile(query, user_id):
    user = users.get(str(user_id))
    keyboard = [
        [InlineKeyboardButton("🗑 Delete Profile | መገለጫ ሰርዝ", callback_data='delete_profile')],
        [InlineKeyboardButton("🏠 Main Menu", callback_data='main_menu')],
    ]

    if not user:
        await query.edit_message_text(
            "👤 You don't have a profile yet.\nእስካሁን መገለጫ የለዎትም።\n\nUse /start to register.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Main Menu", callback_data='main_menu')]])
        )
        return

    if user['role'] == 'worker':
        text = (
            f"👤 *Your Profile | የእኔ መገለጫ*\n\n"
            f"Role: Worker | ሠራተኛ\n"
            f"📛 Name: {user['name']}\n"
            f"📍 Area: {user.get('area', 'N/A')}\n"
            f"🏷 Category: {user.get('category', 'N/A')}\n"
            f"🛠 Skills: {user['skills']}\n"
            f"📞 Phone: {user['phone']}"
        )
    else:
        text = (
            f"👤 *Your Profile | የእኔ መገለጫ*\n\n"
            f"Role: Business | ቢዝነስ\n"
            f"🏢 Company: {user.get('company', 'N/A')}\n"
            f"📍 Area: {user.get('area', 'N/A')}\n"
            f"📞 Phone: {user.get('phone', 'N/A')}"
        )

    await query.edit_message_text(text, parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(keyboard))

async def delete_profile(query, user_id):
    global workers, jobs
    users.pop(str(user_id), None)
    workers = [w for w in workers if w['user_id'] != user_id]
    jobs = [j for j in jobs if j['user_id'] != user_id]
    save_data()

    keyboard = [[InlineKeyboardButton("🏠 Main Menu", callback_data='main_menu')]]
    await query.edit_message_text(
        "🗑 *Profile deleted. | መገለጫ ተሰርዟል።*\n\nUse /start to register again.",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def post_job_to_channel(context, job):
    try:
        text = (
            f"💼 *NEW GIG | አዲስ ሥራ*\n\n"
            f"🏢 {job['company']}\n"
            f"📍 {job.get('area', 'Addis Ababa')}\n"
            f"🏷 {job.get('category', '')}\n"
            f"📝 {job['description']}\n"
            f"💰 Pay: {job['pay']}\n\n"
            f"👉 Apply via @AddisGigsBot\n"
            f"Gig ID: #{job['id']}"
        )
        keyboard = [[InlineKeyboardButton("✅ Apply Now | አሁን ያመልክቱ", url=f"https://t.me/AddisGigsBot?start=apply_{job['id']}")]]
        await context.bot.send_message(
            chat_id=CHANNEL_USERNAME,
            text=text,
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    except Exception as e:
        print(f"Channel post error: {e}")

async def post_worker_to_channel(context, worker):
    try:
        text = (
            f"👷 *NEW WORKER | አዲስ ሠራተኛ*\n\n"
            f"📛 {worker['name']}\n"
            f"📍 {worker.get('area', 'Addis Ababa')}\n"
            f"🏷 {worker.get('category', '')}\n"
            f"🛠 {worker['skills']}\n\n"
            f"👉 Contact via @AddisGigsBot"
        )
        keyboard = [[InlineKeyboardButton("💼 Hire Now | አሁን ቅጠሩ", url="https://t.me/AddisGigsBot")]]
        await context.bot.send_message(
            chat_id=CHANNEL_USERNAME,
            text=text,
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    except Exception as e:
        print(f"Channel post error: {e}")

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ Admins only.")
        return

    total_apps = sum(j.get('applications', 0) for j in jobs)
    await update.message.reply_text(
        f"📊 *Stats | ስታቲስቲክስ*\n\n"
        f"👥 Total Users: {len(users)}\n"
        f"💼 Total Gigs: {len(jobs)}\n"
        f"👷 Total Workers: {len(workers)}\n"
        f"📋 Total Applications: {total_apps}",
        parse_mode='Markdown'
    )

async def handle_pagination(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == 'job_next':
        context.user_data['job_idx'] = context.user_data.get('job_idx', 0) + 1
        await show_job_card(query, context)
    elif data == 'job_prev':
        context.user_data['job_idx'] = max(0, context.user_data.get('job_idx', 0) - 1)
        await show_job_card(query, context)
    elif data == 'worker_next':
        context.user_data['worker_idx'] = context.user_data.get('worker_idx', 0) + 1
        await show_worker_card(query, context)
    elif data == 'worker_prev':
        context.user_data['worker_idx'] = max(0, context.user_data.get('worker_idx', 0) - 1)
        await show_worker_card(query, context)

def main():
    load_data()
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler('start', start))
    app.add_handler(CommandHandler('stats', stats_command))

    # Pagination handler (must be before general button handler)
    app.add_handler(CallbackQueryHandler(handle_pagination, pattern='^(job_next|job_prev|worker_next|worker_prev)$'))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("🤖 Addis Gigs Bot is running...")
    print(f"📢 Channel: {CHANNEL_USERNAME}")
    print(f"👥 {len(users)} users | {len(jobs)} gigs | {len(workers)} workers")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
