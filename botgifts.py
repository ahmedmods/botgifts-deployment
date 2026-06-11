import os
import json
import time
import base64
import hashlib
import requests
from datetime import datetime
from colorama import Fore, Style, init
from pyfiglet import Figlet
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# Initialize colorama
init(autoreset=True)

# Colors
G = Fore.GREEN
R = Fore.RED
Y = Fore.YELLOW
C = Fore.CYAN
RESET = Style.RESET_ALL

# --- Configuration ---
TOKEN = os.getenv("TOKEN", "8429856819:AAH3nSKuM_JuvpFIDUlnO6WuVp2L84xETlY")
OWNER_ID = int(os.getenv("OWNER_ID", "8313651330"))
CHANNEL_LINK = os.getenv("CHANNEL_LINK", "https://t.me/AhmedTeam1")
DEV_NAME = os.getenv("DEV_NAME", "Ahmed Pro")
DB_FILE = "database.json"

bot = telebot.TeleBot(TOKEN)
user_states = {}


# --- Database Management ---
def load_db():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    return {"users": {}, "stats": {"total_activations": 0, "start_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}}


def save_db(db):
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(db, f, ensure_ascii=False, indent=4)


def add_user(user):
    db = load_db()
    uid = str(user.id)
    if uid not in db["users"]:
        db["users"][uid] = {
            "username": user.username,
            "first_name": user.first_name,
            "join_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "is_blocked": False
        }
        save_db(db)
        return True
    return False


def is_admin(user_id):
    return user_id == OWNER_ID


# --- Etisalat Gift Function ---
def activate_etisalat_gift(number, password, email, gift_type):
    product_name = "DOWNLOAD_GIFT_1_SOCIAL_UNITS" if gift_type == "social" else "DOWNLOAD_GIFT_2_STREAMING_UNITS"
    num = number[1:] if number.startswith("011") else number

    code = f"{email}:{password}"
    auth = base64.b64encode(code.encode("ascii")).decode("ascii")
    xauth = "Basic " + auth

    headerslog = {
        "applicationVersion": "2",
        "applicationName": "MAB",
        "Accept": "text/xml",
        "Authorization": xauth,
        "APP-BuildNumber": "964",
        "APP-Version": "27.0.0",
        "OS-Type": "Android",
        "OS-Version": "12",
        "APP-STORE": "GOOGLE",
        "Is-Corporate": "false",
        "Content-Type": "text/xml; charset=UTF-8",
        "Host": "mab.etisalat.com.eg:11003",
        "Connection": "Keep-Alive",
        "User-Agent": "okhttp/5.0.0-alpha.11",
    }
    datalog = "<?xml version='1.0' encoding='UTF-8' standalone='yes' ?><loginRequest><deviceId></deviceId><firstLoginAttempt>true</firstLoginAttempt><modelType></modelType><osVersion></osVersion><platform>Android</platform><udid></udid></loginRequest>"

    try:
        log = requests.post("https://mab.etisalat.com.eg:11003/Saytar/rest/authentication/loginWithPlan", headers=headerslog, data=datalog, timeout=30)
        if "true" in log.text:
            st = log.headers["Set-Cookie"]
            ck = st.split(";")[0]
            br = log.headers["auth"]

            headerssub = {
                'applicationVersion': '2',
                'applicationName': 'MAB',
                'Accept': 'text/xml',
                'Cookie': ck,
                'Language': 'ar',
                'APP-BuildNumber': '10501',
                'APP-Version': '30.2.0',
                'OS-Type': 'Android',
                'OS-Version': '7.1.2',
                'APP-STORE': 'GOOGLE',
                'auth': "Bearer " + br,
                'Is-Corporate': 'false',
                'Content-Type': 'text/xml; charset=UTF-8',
                'Host': 'mab.etisalat.com.eg:11003',
                'Connection': 'Keep-Alive',
                'User-Agent': 'okhttp/5.0.0-alpha.11',
            }
            datasub = f"<?xml version='1.0' encoding='UTF-8' standalone='yes' ?><submitOrderRequest><mabOperation></mabOperation><msisdn>{num}</msisdn><operation>REDEEM</operation><productName>{product_name}</productName></submitOrderRequest>"
            subs = requests.post("https://mab.etisalat.com.eg:11003/Saytar/rest/servicemanagement/submitOrderV2", headers=headerssub, data=datasub, timeout=30).text

            if "true" in subs:
                db = load_db()
                db["stats"]["total_activations"] += 1
                save_db(db)
                return True, "✅ تم تفعيل 500 ميجا بنجاح!"
            else:
                return False, "⚠️ العرض متفعل بالفعل أو البيانات غير صحيحة."
        else:
            return False, "❌ الرقم أو كلمة السر غير صحيحة."
    except Exception as e:
        return False, f"🌐 خطأ في الاتصال: {str(e)}"


# --- Orange Gift Function (524 MB) ---
def activate_orange_gift(number, password):
    try:
        # Step 1: Login
        url = "https://services.orange.eg/SignIn.svc/SignInUser"
        payload = {
            "appVersion": "9.0.0",
            "channel": {
                "ChannelName": "MobinilAndMe",
                "Password": "ig3yh*mk5l42@oj7QAR8yF"
            },
            "dialNumber": number,
            "isAndroid": True,
            "lang": "ar",
            "password": password,
        }
        headers = {
            'User-Agent': "okhttp/4.10.0",
            'Connection': "Keep-Alive",
            'Accept-Encoding': "gzip",
            'Content-Type': "application/json; charset=UTF-8"
        }
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        user_id = response.json()['SignInUserResult']['UserData']["UserID"]

        # Step 2: Generate Token
        url1 = "https://services.orange.eg/GetToken.svc/GenerateToken"
        headers1 = {
            "Content-Type": "application/json; charset=UTF-8",
            "Host": "services.orange.eg",
            "User-Agent": "okhttp/3.14.9"
        }
        data1 = '{"channel":{"ChannelName":"MobinilAndMe","Password":"ig3yh*mk5l42@oj7QAR8yF"}}'
        response = requests.post(url1, headers=headers1, data=data1, timeout=30)
        ctv = response.json()['GenerateTokenResult']['Token']
        
        # Step 3: Generate hash
        secret = ",{.c][o^uecnlkijh*.iomv:QzCFRcd;drof/zx}w;ls.e85T^#ASwa?=(lk"
        h = hashlib.sha256((ctv + secret).encode()).hexdigest()
        htv = h.upper()

        # Step 4: Redeem gift
        url4 = "https://services.orange.eg/APIs/Promotions/api/CAF/Redeem"
        headers4 = {
            "_ctv": ctv,
            "_htv": htv,
            "isEasyLogin": "false",
            "UserId": user_id,
            "Content-Type": "application/json; charset=UTF-8",
            "Host": "services.orange.eg",
            "User-Agent": "okhttpwhitepro/3.12.1"
        }
        json4 = {
            "Language": "ar",
            "OSVersion": "Android7.0",
            "PromoCode": "رمضان كريم",
            "dial": number,
            "password": password,
            "Channelname": "MobinilAndMe",
            "ChannelPassword": "ig3yh*mk5l42@oj7QAR8yF"
        }
        response4 = requests.post(url4, headers=headers4, json=json4, timeout=30)
        result = response4.json()
        
        ErrorDescription = result.get('ErrorDescription')
        if ErrorDescription == "Success":
            db = load_db()
            db["stats"]["total_activations"] += 1
            save_db(db)
            return True, "✅ تم تفعيل 524 ميجا أورانج بنجاح! 🎉"
        elif ErrorDescription == "User is redeemed before":
            return False, "❌ لقد قمت بتفعيل هذه الهدية من قبل!"
        else:
            return False, f"❌ فشل التفعيل: {ErrorDescription}"
            
    except Exception as e:
        return False, f"🌐 خطأ: {str(e)}"


# --- Bot Handlers ---
@bot.message_handler(commands=['start'])
def start(message):
    db = load_db()
    uid = str(message.from_user.id)
    if uid in db["users"] and db["users"][uid].get("is_blocked"):
        bot.send_message(message.chat.id, "🚫 أنت محظور من استخدام البوت.")
        return

    is_new = add_user(message.from_user)

    # إشعار عند دخول مستخدم جديد
    if is_new and not is_admin(message.from_user.id):
        bot.send_message(OWNER_ID, f"🆕 *مستخدم جديد دخل البوت*\n┌─👤 الاسم: {message.from_user.first_name}\n├─🆔 الايدي: `{uid}`\n├─📛 اليوزر: @{message.from_user.username if message.from_user.username else 'لا يوجد'}\n└─📅 الوقت: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", parse_mode="Markdown")

    # تصميم الأزرار - كل زر في سطر منفصل
    markup = InlineKeyboardMarkup(row_width=1)
    markup.add(
        InlineKeyboardButton("📱 500 ميجا اتصالات سوشيال", callback_data="gift_social"),
        InlineKeyboardButton("🎬 500 ميجا اتصالات ستريمينج", callback_data="gift_streaming"),
        InlineKeyboardButton("🍊 524 ميجا أورانج", callback_data="gift_orange"),
        InlineKeyboardButton("📢 قناة المطور", url=CHANNEL_LINK)
    )
    if is_admin(message.from_user.id):
        markup.add(InlineKeyboardButton("👑 لوحة التحكم", callback_data="admin_main"))

    bot.send_message(message.chat.id, f"👋 أهلاً بك *{message.from_user.first_name}*\n\n🚀 بوت تفعيل الهدايا \n✨ اختر خدمتك الآن:", parse_mode="Markdown", reply_markup=markup)


# أمر إحصائيات للمالك
@bot.message_handler(commands=['stats'])
def stats_command(message):
    if not is_admin(message.from_user.id):
        bot.send_message(message.chat.id, "🚫 هذا الأمر مخصص للأدمن فقط.")
        return
    db = load_db()
    users_count = len(db["users"])
    activations = db["stats"]["total_activations"]
    start_date = db["stats"]["start_date"]
    text = f"📊 *إحصائيات البوت*\n\n👥 عدد المستخدمين الكلي: `{users_count}`\n✅ إجمالي التفعيلات: `{activations}`\n📅 تاريخ الإنشاء: `{start_date}`"
    bot.send_message(message.chat.id, text, parse_mode="Markdown")


# أمر عدد المستخدمين فقط
@bot.message_handler(commands=['users_count'])
def users_count_command(message):
    if not is_admin(message.from_user.id):
        bot.send_message(message.chat.id, "🚫 هذا الأمر مخصص للأدمن فقط.")
        return
    db = load_db()
    users_count = len(db["users"])
    bot.send_message(message.chat.id, f"👥 عدد المستخدمين منذ نشأة البوت: `{users_count}`", parse_mode="Markdown")


@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    uid = str(call.from_user.id)
    db = load_db()

    if uid in db["users"] and db["users"][uid].get("is_blocked") and not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "🚫 محظور")
        return

    if call.data == "admin_main" and is_admin(call.from_user.id):
        show_admin_panel(call.message)

    elif call.data == "admin_stats" and is_admin(call.from_user.id):
        users_count = len(db["users"])
        activations = db["stats"]["total_activations"]
        start_date = db["stats"]["start_date"]
        text = f"📊 *إحصائيات البوت الشاملة*\n\n👥 عدد المستخدمين الكلي: `{users_count}`\n✅ إجمالي التفعيلات الناجحة: `{activations}`\n📅 تاريخ إنشاء البوت: `{start_date}`"
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode="Markdown", reply_markup=back_to_admin())

    elif call.data == "admin_broadcast" and is_admin(call.from_user.id):
        msg = bot.send_message(call.message.chat.id, "📢 أرسل الرسالة التي تريد إذاعتها للجميع:")
        bot.register_next_step_handler(msg, perform_broadcast)

    elif call.data == "admin_users" and is_admin(call.from_user.id):
        text = "👥 *آخر 10 مستخدمين انضموا:*\n\n"
        last_users = list(db["users"].items())[-10:]
        for id, data in reversed(last_users):
            text += f"• `{id}` - {data['first_name']} ({data['join_date']})\n"
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode="Markdown", reply_markup=back_to_admin())

    elif call.data == "back_home":
        bot.delete_message(call.message.chat.id, call.message.message_id)
        start(call.message)

    elif call.data == "gift_orange":
        user_states[call.from_user.id] = {"service": "orange"}
        bot.send_message(call.message.chat.id, "📱 أرسل رقم الهاتف (مثال: 012...):")
        bot.register_next_step_handler(call.message, get_number)

    elif call.data.startswith("gift_"):
        service = call.data.replace("gift_", "")
        user_states[call.from_user.id] = {"service": service}
        bot.send_message(call.message.chat.id, "📱 أرسل رقم الهاتف (مثال: 011...):")
        bot.register_next_step_handler(call.message, get_number)


def show_admin_panel(message):
    markup = InlineKeyboardMarkup(row_width=1)
    markup.add(
        InlineKeyboardButton("📊 الإحصائيات", callback_data="admin_stats"),
        InlineKeyboardButton("📢 إذاعة (Broadcast)", callback_data="admin_broadcast"),
        InlineKeyboardButton("👥 قائمة المستخدمين", callback_data="admin_users"),
        InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="back_home")
    )
    bot.edit_message_text("👑 *لوحة تحكم الأدمن*\nتحكم في البوت وراقب الإحصائيات من هنا:", message.chat.id, message.message_id, parse_mode="Markdown", reply_markup=markup)


def back_to_admin():
    return InlineKeyboardMarkup().add(InlineKeyboardButton("🔙 رجوع للوحة التحكم", callback_data="admin_main"))


def perform_broadcast(message):
    db = load_db()
    success, fail = 0, 0
    bot.send_message(OWNER_ID, "⏳ جاري الإرسال...")
    for uid in db["users"]:
        try:
            bot.send_message(uid, f"📢 *رسالة من الإدارة:*\n\n{message.text}", parse_mode="Markdown")
            success += 1
            time.sleep(0.05)
        except:
            fail += 1
    bot.send_message(OWNER_ID, f"✅ تم الانتهاء:\nنجاح: {success}\nفشل: {fail}")


def get_number(message):
    num = message.text.strip()
    if not num.isdigit() or len(num) < 10:
        bot.send_message(message.chat.id, "❌ رقم غير صحيح.")
        return
    user_states[message.from_user.id]["number"] = num
    bot.send_message(message.chat.id, "🔑 أرسل كلمة السر:")
    bot.register_next_step_handler(message, get_password)


def get_password(message):
    pwd = message.text.strip()
    state = user_states[message.from_user.id]
    state["password"] = pwd
    
    if state["service"] == "orange":
        bot.send_message(message.chat.id, "⏳ جاري تفعيل 524 ميجا أورانج...")
        success, res_msg = activate_orange_gift(state["number"], pwd)
        bot.send_message(message.chat.id, res_msg)
        
        if success:
            bot.send_message(OWNER_ID, f"✅ *تم تفعيل هدية أورانج جديدة*\n┌─🎁 الهدية: 524 ميجا أورانج\n├─📱 الرقم: `{state['number']}`\n├─👤 المستخدم: {message.from_user.first_name}\n└─🆔 ايدي: `{message.from_user.id}`", parse_mode="Markdown")
        return
    
    bot.send_message(message.chat.id, "📧 أرسل الإيميل:")
    bot.register_next_step_handler(message, get_email)


def get_email(message):
    email = message.text.strip()
    state = user_states[message.from_user.id]
    gift_name = "500 ميجا سوشيال" if state["service"] == "social" else "500 ميجا ستريمينج"

    bot.send_message(message.chat.id, "⏳ جاري التفعيل...")
    success, res_msg = activate_etisalat_gift(state["number"], state["password"], email, state["service"])
    bot.send_message(message.chat.id, res_msg)

    if success:
        bot.send_message(OWNER_ID, f"✅ *تم تفعيل هدية اتصالات جديدة*\n┌─🎁 الهدية: {gift_name}\n├─📱 الرقم: `{state['number']}`\n├─👤 المستخدم: {message.from_user.first_name}\n└─🆔 ايدي: `{message.from_user.id}`", parse_mode="Markdown")


if __name__ == "__main__":
    os.system('clear')
    f = Figlet(font='slant')
    print(G + f.renderText("ADMIN PRO") + RESET)
    print(C + f"--- Bot Started Successfully ---" + RESET)
    print(Y + f"Owner ID: {OWNER_ID}" + RESET)
    bot.infinity_polling()