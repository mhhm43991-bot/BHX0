import telebot, json, os, time, random, string
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
TOKEN = "9026877062:AAFOxcYVAO-KCh6jcrtkuh_5yzWYap_Vi7A"
ADMIN_ID = 7529961261
ADMINS = [ADMIN_ID]
CHANNEL_USERNAME = "@NEXO_SCRIPT"
CHANNEL_LINK = "https://t.me/NEXO_SCRIPT"
bot = telebot.TeleBot(TOKEN)
TEXTS = {"welcome": "اهلا بيك في بوت BHX-TEAM", "need_points": "لسه لازم تجمع نقطة لفتح هذه الميزة.", "send_point": "ارسل نقطتك", "send_two": "ارسل نقطتك 2", "loading": "جاري التحميل...", "plus_one": "حد جديد دخل من لينكك! +1 نقطة", "final_code": "58004", "bot_closed": "البوت مقفول حاليا", "ban_msg": "انت محظور من البوت", "must_join": "لازم تشترك في القناة الاول عشان البوت يتفعل", "joined_ok": "تمام اشتركت كمل باقي الخطوات", "vip_only": "الميزة دي للـ VIP بس", "link_text": "لينك المشاركة بتاعك:", "daily_ok": "اخدت هديتك اليومية +1 نقطة", "daily_wait": "هديتك الجاية بعد 24 ساعة", "luck_win": "كسبت! +1 نقطة", "luck_lose": "حظ اوفر المرة الجاية", "contact_ok": "تم ارسال رسالتك للادمن"}
SETTINGS = {"required_points": 3, "site_code": "58004", "open": True, "link_position": "bottom", "daily_points": 1, "vip_features": ["تفعيل فوري بدون نقط", "كود موقع خاص للـ VIP", "دعم سريع من الادمن", "تحديثات حصرية", "دخول الكلان الخاص", "نقط مضاعفة", "بدون انتظار", "بدون اعلانات", "هدايا اسبوعية", "رتبة VIP"], "main_buttons": [{"text": "تم", "action": "done", "content_type": "none", "file_id": "", "caption": "", "url": ""}, {"text": "مميزات VIP", "action": "vip_show", "content_type": "none", "file_id": "", "caption": "", "url": ""}, {"text": "هدية يومية", "action": "daily", "content_type": "none", "file_id": "", "caption": "", "url": ""}, {"text": "لوحة الشرف", "action": "top", "content_type": "none", "file_id": "", "caption": "", "url": ""}, {"text": "جرب حظك", "action": "luck", "content_type": "none", "file_id": "", "caption": "", "url": ""}, {"text": "مستوايا", "action": "level", "content_type": "none", "file_id": "", "caption": "", "url": ""}, {"text": "قناتنا", "action": "url", "content_type": "none", "file_id": "", "caption": "", "url": "https://t.me/NEXO_SCRIPT"}, {"text": "تواصل مع الادمن", "action": "contact", "content_type": "none", "file_id": "", "caption": "", "url": ""}]}
def load_json(f, d):
    if os.path.exists(f):
        try:
            with open(f, encoding="utf-8") as x: return json.load(x)
        except Exception: return d
    return d
saved = load_json("settings.json", {})
if isinstance(saved, dict):
    if "texts" in saved: TEXTS.update(saved["texts"])
    for k, v in saved.items():
        if k != "texts": SETTINGS[k] = v
users_raw = load_json("users.json", {})
users = {}
for kk, vv in users_raw.items():
    try: users[int(kk)] = vv
    except Exception: pass
links = load_json("links.json", {})
waiting = {}
last_msg = {}
def save_all():
    try:
        data = {"texts": TEXTS}
        data.update(SETTINGS)
        with open("settings.json", "w", encoding="utf-8") as f: json.dump(data, f, ensure_ascii=False, indent=2)
        with open("users.json", "w", encoding="utf-8") as f: json.dump(users, f, ensure_ascii=False, indent=2)
        with open("links.json", "w", encoding="utf-8") as f: json.dump(links, f, ensure_ascii=False, indent=2)
    except Exception as e: print("save error", e)
def is_admin(u): return u in ADMINS
def is_vip(u): return users.get(u, {}).get("is_vip", False)
def new_user(): return {"points": 0, "step": "collect", "point": "", "banned": False, "is_vip": False, "last_daily": 0, "invites": 0}
def get_link(u):
    try:
        n = bot.get_me().username
        return "https://t.me/" + n + "?start=ref_" + str(u)
    except Exception: return "start=ref_" + str(u)
def get_level(p):
    if p >= 50: return "اسطوري"
    if p >= 30: return "محترف"
    if p >= 15: return "نشط"
    if p >= 5: return "مبتدئ"
    return "جديد"
def check_joined(u):
    try:
        s = bot.get_chat_member(CHANNEL_USERNAME, u).status
        return s in ["member", "administrator", "creator", "restricted"]
    except Exception: return False
def build_kb():
    m = InlineKeyboardMarkup(row_width=1)
    for i, b in enumerate(SETTINGS["main_buttons"]):
        if b.get("action") == "url": m.add(InlineKeyboardButton(b.get("text", "زرار"), url=b.get("url", CHANNEL_LINK)))
        else: m.add(InlineKeyboardButton(b.get("text", "زرار"), callback_data="btn_" + str(i)))
    return m
def welcome_txt(cid):
    u = users.get(cid, new_user())
    pts = u.get("points", 0)
    base = TEXTS["welcome"] + "\n\n🎟️ كودك الخاص:\n`" + get_user_code(cid) + "`" + "\n\nنقطك: " + str(pts) + "/" + str(SETTINGS["required_points"]) + "\nمستواك: " + get_level(pts) + "\nدعواتك: " + str(u.get("invites", 0))
    pos = SETTINGS.get("link_position", "bottom")
    if pos == "top": return TEXTS["link_text"] + "\n" + get_link(cid) + "\n\n" + base
    if pos == "hidden": return base
    return base + "\n\n" + TEXTS["link_text"] + "\n" + get_link(cid)
def send_join(cid):
    m = InlineKeyboardMarkup(row_width=1)
    m.add(InlineKeyboardButton("اشترك في القناة", url=CHANNEL_LINK))
    m.add(InlineKeyboardButton("تحققت", callback_data="check_join"))
    bot.send_message(cid, TEXTS["must_join"], reply_markup=m)
def vip_txt():
    o = "مميزات VIP:\n\n"
    for i, f in enumerate(SETTINGS["vip_features"], 1): o = o + str(i) + ". " + f + "\n"
    return o
def btn(t, d): return InlineKeyboardButton(t, callback_data=d)
def gen_user_code():
    import random, string
    return 'BHX-' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
def get_user_code(cid):
    u = users.get(cid)
    if not u:
        return 'BHX-XXXXX'
    if not u.get('code'):
        u['code'] = gen_user_code()
        save_all()
    return u['code']
def forward_to_admin(cid, txt):
    if cid in ADMINS:
        return
    for a in ADMINS:
        try:
            m = InlineKeyboardMarkup(row_width=1)
            m.add(InlineKeyboardButton('رد عليه', callback_data='reply_' + str(cid)))
            bot.send_message(a, 'رسالة جديدة من ' + str(cid) + ':\n' + txt, reply_markup=m)
        except Exception:
            pass
def send_content(cid, b):
    ct = b.get("content_type", "none")
    cap = b.get("caption", "") or b.get("text", "")
    fid = b.get("file_id", "")
    try:
        if ct == "video" and fid: bot.send_video(cid, fid, caption=cap); return True
        if ct == "photo" and fid: bot.send_photo(cid, fid, caption=cap); return True
        if ct == "text" and cap: bot.send_message(cid, cap); return True
    except Exception: return False
    return False
def admin_main(cid):
    m = InlineKeyboardMarkup(row_width=2)
    m.add(btn("النصوص", "m_texts"), btn("مدير الازرار", "m_buttons"))
    m.add(btn("عدد النقط", "e_points"), btn("كود الموقع", "e_code"))
    m.add(btn("نظام VIP", "m_vip"), btn("رسالة جماعية", "a_broadcast"))
    m.add(btn("الحظر", "m_ban"), btn("نقط يدوي", "a_points"))
    m.add(btn("بحث", "a_search"), btn("احصائيات", "a_stats"))
    m.add(btn("مكان اللينك", "m_link"), btn("القناة", "m_channel"))
    m.add(btn("قفل / فتح", "a_toggle"), btn("المستخدمين", "a_users"))
    m.add(btn("رابط بنقط", "a_makelink"), btn("روابطي", "a_mylinks"))
    m.add(btn("نسخة احتياطية", "a_backup"), btn("تصفير الكل", "a_reset"))
    m.add(btn("اضافة ادمن", "a_addadmin"), btn("لوحة الشرف", "a_top"))
    m.add(btn("اكواد المستخدمين", "a_codes"), btn("تحكم في مستخدم", "a_control"))
    tot = sum(v.get("points", 0) for v in users.values())
    vc = sum(1 for v in users.values() if v.get("is_vip"))
    bc = sum(1 for v in users.values() if v.get("banned"))
    ot = "مفتوح" if SETTINGS.get("open", True) else "مقفول"
    txt = "لوحة تحكم BHX-TEAM\n\nالقناة: " + CHANNEL_USERNAME + "\nالنقط: " + str(SETTINGS["required_points"]) + " | الكود: " + str(SETTINGS["site_code"]) + "\nمكان اللينك: " + str(SETTINGS.get("link_position")) + "\nالازرار: " + str(len(SETTINGS["main_buttons"])) + "\nالمستخدمين: " + str(len(users)) + " | VIP: " + str(vc) + " | محظور: " + str(bc) + "\nمجموع النقط: " + str(tot) + " | الروابط: " + str(len(links)) + "\nالبوت: " + ot
    bot.send_message(cid, txt, reply_markup=m)
def texts_menu(cid):
    m = InlineKeyboardMarkup(row_width=1)
    for k in list(TEXTS.keys()): m.add(btn(k, "edit_" + k))
    m.add(btn("رجوع", "admin_main"))
    bot.send_message(cid, "اختار النص اللي عايز تعدله:", reply_markup=m)
def buttons_menu(cid):
    m = InlineKeyboardMarkup(row_width=1)
    txt = "مدير الازرار + فيديو:\n\n"
    for i, b in enumerate(SETTINGS["main_buttons"], 1):
        ex = ""
        if b.get("content_type") == "video": ex = " [فيديو]"
        elif b.get("content_type") == "photo": ex = " [صورة]"
        elif b.get("content_type") == "text": ex = " [نص]"
        txt = txt + str(i) + ". " + b["text"] + " -> " + str(b.get("action")) + ex + "\n"
    m.add(btn("اضافة زرار", "b_add"), btn("حذف زرار", "b_del"))
    m.add(btn("تعديل اسم زرار", "b_rename"), btn("تغيير مكان زرار", "b_move"))
    m.add(btn("فيديو لزرار", "b_video"), btn("صورة لزرار", "b_photo"))
    m.add(btn("نص لزرار", "b_text"), btn("لينك لزرار", "b_link"))
    m.add(btn("مسح فيديو / صورة", "b_clear_media"))
    m.add(btn("رجوع", "admin_main"))
    bot.send_message(cid, txt, reply_markup=m)
def link_menu(cid):
    m = InlineKeyboardMarkup(row_width=1)
    m.add(btn("اللينك فوق", "link_top"), btn("اللينك تحت", "link_bottom"))
    m.add(btn("اخفي اللينك", "link_hidden"), btn("تعديل نص اللينك", "link_text"))
    m.add(btn("رجوع", "admin_main"))
    bot.send_message(cid, "مكان اللينك: " + str(SETTINGS.get("link_position")) + "\nنص اللينك: " + TEXTS.get("link_text", ""), reply_markup=m)
def vip_menu(cid):
    m = InlineKeyboardMarkup(row_width=1)
    m.add(btn("ادي VIP", "vip_give"), btn("شيل VIP", "vip_take"), btn("قائمة VIP", "vip_list"))
    m.add(btn("تعديل ميزة", "vip_edit"), btn("اضافة ميزة", "vip_add"), btn("حذف ميزة", "vip_del"))
    m.add(btn("رجوع", "admin_main"))
    bot.send_message(cid, vip_txt(), reply_markup=m)
def btn_list():
    s = ""
    for i, b in enumerate(SETTINGS["main_buttons"], 1): s = s + str(i) + ". " + b["text"] + "\n"
    return s
@bot.message_handler(commands=['start'])
def start_cmd(msg):
    cid = msg.chat.id
    # حدث الاسم واليوزر والكود كل مرة يدخل - عشان القدام يتصلحوا
    if cid in users:
        try:
            fn = (msg.from_user.first_name or '').strip()
            ln = (msg.from_user.last_name or '').strip()
            full = (fn + ' ' + ln).strip()
            if full and full != 'بدون':
                users[cid]['name'] = full
            if msg.from_user.username:
                users[cid]['username'] = '@' + msg.from_user.username
        except Exception:
            pass
        if not users[cid].get('code'):
            users[cid]['code'] = gen_user_code()
        save_all()
    if cid in users and users[cid].get("banned"): bot.send_message(cid, TEXTS["ban_msg"]); return
    if not SETTINGS.get("open", True) and not is_admin(cid): bot.send_message(cid, TEXTS["bot_closed"]); return
    args = msg.text.split()
    if cid not in users:
        users[cid] = new_user()
        if len(args) > 1:
            p = args[1]
            if p.startswith("ref_"):
                try:
                    inv = int(p.replace("ref_", ""))
                    if inv != cid and inv in users and not users[inv].get("banned"):
                        ad = 2 if is_vip(inv) else 1
                        users[inv]["points"] = users[inv].get("points", 0) + ad
                        users[inv]["invites"] = users[inv].get("invites", 0) + 1
                        save_all()
                        try: bot.send_message(inv, TEXTS["plus_one"] + "\nنقطك: " + str(users[inv]["points"]) + "/" + str(SETTINGS["required_points"]))
                        except Exception: pass
                except Exception: pass
            elif p.startswith("link_"):
                code = p.replace("link_", "")
                if code in links:
                    L = links[code]
                    if L.get("used", 0) < L.get("max_uses", 999):
                        users[cid]["points"] = users[cid].get("points", 0) + L.get("points", 0)
                        L["used"] = L.get("used", 0) + 1
                        save_all()
                        bot.send_message(cid, "دخلت من رابط خاص! خدت +" + str(L.get("points", 0)) + " نقطة\nنقطك بقت: " + str(users[cid]["points"]))
                    else: bot.send_message(cid, "الرابط ده خلص")
                else: bot.send_message(cid, "الرابط ده مش موجود")
        save_all()
    forward_to_admin(cid, '/start')
    # معالجة رابط النقط لأي مستخدم
    if len(args) > 1:
        pp = args[1]
        if pp.startswith('link_'):
            _code = pp.replace('link_', '')
            if _code in links:
                _L = links[_code]
                _used = _L.get('used_by', [])
                if cid in _used:
                    bot.send_message(cid, 'انت خدت نقط الرابط ده قبل كده')
                elif _L.get('used', 0) >= _L.get('max_uses', 999):
                    bot.send_message(cid, 'الرابط ده خلص')
                else:
                    users[cid]['points'] = users[cid].get('points', 0) + _L.get('points', 0)
                    _L['used'] = _L.get('used', 0) + 1
                    _used.append(cid)
                    _L['used_by'] = _used
                    save_all()
                    bot.send_message(cid, 'دخلت من رابط خاص! خدت +' + str(_L.get('points', 0)) + ' نقطة\nنقطك بقت: ' + str(users[cid]['points']))
            else:
                bot.send_message(cid, 'الرابط ده مش موجود')
    if not check_joined(cid) and not is_admin(cid): send_join(cid); return
    bot.send_message(cid, welcome_txt(cid), reply_markup=build_kb())
@bot.message_handler(commands=['admin'])
def admin_cmd(msg):
    if is_admin(msg.chat.id): admin_main(msg.chat.id)
@bot.message_handler(commands=['vip'])
def vip_cmd(msg):
    cid = msg.chat.id
    bot.send_message(cid, vip_txt() if cid in users and is_vip(cid) else TEXTS["vip_only"])
@bot.message_handler(commands=['points'])
def points_cmd(msg):
    cid = msg.chat.id
    if cid in users:
        u = users[cid]
        bot.send_message(cid, "نقطك: " + str(u.get("points", 0)) + "\nمستواك: " + get_level(u.get("points", 0)) + "\nدعواتك: " + str(u.get("invites", 0)) + "\nلينكك:\n" + get_link(cid))
@bot.callback_query_handler(func=lambda c: True)
def all_cb(call):
    cid = call.message.chat.id
    d = call.data
    if d == "check_join":
        if check_joined(cid):
            bot.send_message(cid, TEXTS["joined_ok"])
            bot.send_message(cid, welcome_txt(cid), reply_markup=build_kb())
        else:
            bot.answer_callback_query(call.id, "لسه مشتركتش", show_alert=True)
            send_join(cid)
        return
    if d.startswith("reply_"):
        if not is_admin(cid): return
    # --- تحكم ctrl: ---
    if d.startswith("ctrl:"):
        try:
            _, act, tid_s = d.split(":", 2)
            tid = int(tid_s) if tid_s.isdigit() else tid_s
            if tid not in users and str(tid) not in users:
                bot.send_message(cid, "❌ المستخدم مش موجود"); return
            tid = tid if tid in users else str(tid)
            u = users[tid]
            if act == "points_add": waiting[cid] = ("ctrl_points_add", tid); bot.send_message(cid, "ابعت عدد النقط اللي هتزودها لـ " + str(tid) + ":"); return
            if act == "points_sub": waiting[cid] = ("ctrl_points_sub", tid); bot.send_message(cid, "ابعت عدد النقط اللي هتنقصها من " + str(tid) + ":"); return
            if act == "ban": u["banned"] = True; save_all(); bot.send_message(cid, "🚫 تم حظر " + str(tid)); return
            if act == "unban": u["banned"] = False; save_all(); bot.send_message(cid, "✅ تم فك حظر " + str(tid)); return
            if act == "vip": u["is_vip"] = True; save_all(); bot.send_message(cid, "⭐ بقى VIP: " + str(tid)); return
            if act == "unvip": u["is_vip"] = False; save_all(); bot.send_message(cid, "❌ اتشال VIP من " + str(tid)); return
            if act == "del": del users[tid]; save_all(); bot.send_message(cid, "🗑️ تم مسح " + str(tid)); return
        except Exception as e:
            bot.send_message(cid, "خطأ ctrl: " + str(e)); return
        try:
            uid = int(d.replace("reply_", ""))
            waiting[cid] = ("do_reply", uid)
            bot.send_message(cid, "اكتب ردك للمستخدم " + str(uid) + ":")
        except Exception: pass
        return
    if d.startswith("btn_"):
        try:
            b = SETTINGS["main_buttons"][int(d.replace("btn_", ""))]
        except Exception: return
        act = b.get("action", "done")
        if act == "done":
            if not check_joined(cid) and not is_admin(cid): send_join(cid); return
            if cid not in users: users[cid] = new_user(); save_all()
            pts = users[cid].get("points", 0)
            if not is_vip(cid) and pts < SETTINGS["required_points"]:
                bot.answer_callback_query(call.id, "لسه مكملتش", show_alert=True)
                bot.send_message(cid, TEXTS["need_points"] + "\nمعاك " + str(pts) + "/" + str(SETTINGS["required_points"]) + "\nلينكك:\n" + get_link(cid))
                return
            users[cid]["step"] = "point"; save_all()
            bot.send_message(cid, TEXTS["send_point"]); return
        if act == "vip_show": bot.send_message(cid, vip_txt()); return
        if act == "daily":
            if cid not in users: users[cid] = new_user()
            now = int(time.time())
            if now - users[cid].get("last_daily", 0) < 86400: bot.send_message(cid, TEXTS["daily_wait"])
            else:
                users[cid]["last_daily"] = now
                users[cid]["points"] = users[cid].get("points", 0) + SETTINGS.get("daily_points", 1)
                save_all()
                bot.send_message(cid, TEXTS["daily_ok"] + "\nنقطك بقت: " + str(users[cid]["points"]))
            return
        if act == "top":
            top = sorted(users.items(), key=lambda x: x[1].get("points", 0), reverse=True)[:10]
            txt = "لوحة الشرف - توب 10:\n\n"
            for i, it in enumerate(top, 1): txt = txt + str(i) + ". " + str(it[0]) + " - " + str(it[1].get("points", 0)) + " نقطة" + (" VIP" if it[1].get("is_vip") else "") + "\n"
            bot.send_message(cid, txt if top else "مفيش حد"); return
        if act == "luck":
            if cid not in users: users[cid] = new_user()
            if random.choice([True, False]):
                users[cid]["points"] = users[cid].get("points", 0) + 1; save_all()
                bot.send_message(cid, TEXTS["luck_win"] + "\nنقطك: " + str(users[cid]["points"]))
            else: bot.send_message(cid, TEXTS["luck_lose"])
            return
        if act == "level":
            if cid not in users: users[cid] = new_user()
            u = users[cid]
            bot.send_message(cid, "مستواك: " + get_level(u.get("points", 0)) + "\nنقطك: " + str(u.get("points", 0)) + "\nدعواتك: " + str(u.get("invites", 0)) + "\nVIP: " + ("نعم" if u.get("is_vip") else "لا")); return
        if act == "contact":
            waiting[cid] = ("contact", None); bot.send_message(cid, "ابعت رسالتك للادمن:"); return
        send_content(cid, b); return
    if d == "contact":
        waiting[cid] = ("contact", None); bot.send_message(cid, "ابعت رسالتك للادمن:"); return
    if not is_admin(cid): return
    if d == "admin_main": admin_main(cid); return
    if d == "m_texts": texts_menu(cid); return
    if d == "m_buttons": buttons_menu(cid); return
    if d == "m_link": link_menu(cid); return
    if d == "m_vip": vip_menu(cid); return
    if d == "m_ban":
        m = InlineKeyboardMarkup(row_width=2); m.add(btn("حظر", "a_ban"), btn("فك حظر", "a_unban")); m.add(btn("رجوع", "admin_main")); bot.send_message(cid, "الحظر:", reply_markup=m); return
    if d == "m_channel":
        m = InlineKeyboardMarkup(row_width=1); m.add(btn("رسالة لازم تشترك", "edit_must_join")); m.add(btn("رجوع", "admin_main")); bot.send_message(cid, "القناة: " + CHANNEL_USERNAME + "\nلازم البوت يكون ادمن فيها", reply_markup=m); return
    if d.startswith("link_"):
        if d == "link_top": SETTINGS["link_position"] = "top"
        elif d == "link_bottom": SETTINGS["link_position"] = "bottom"
        elif d == "link_hidden": SETTINGS["link_position"] = "hidden"
        elif d == "link_text": waiting[cid] = ("set_text", "link_text"); bot.send_message(cid, "ابعت نص اللينك الجديد:"); return
        save_all(); bot.send_message(cid, "تم مكان اللينك بقى: " + str(SETTINGS["link_position"])); link_menu(cid); return
    if d.startswith("edit_"):
        k = d.replace("edit_", ""); waiting[cid] = ("set_text", k); bot.send_message(cid, "ابعت القيمة الجديدة:\nالحالي: " + str(TEXTS.get(k, ""))); return
    if d == "e_points": waiting[cid] = ("set", "required_points"); bot.send_message(cid, "ابعت عدد النقط الجديد:"); return
    if d == "e_code": waiting[cid] = ("set", "site_code"); bot.send_message(cid, "ابعت كود الموقع الجديد: " + str(SETTINGS["site_code"])); return
    if d == "a_broadcast": waiting[cid] = ("broadcast", None); bot.send_message(cid, "ابعت الرسالة الجماعية - ممكن نص او فيديو او صورة:"); return
    if d == "a_ban": waiting[cid] = ("ban", None); bot.send_message(cid, "ابعت ID اللي هتحظره:"); return
    if d == "a_unban": waiting[cid] = ("unban", None); bot.send_message(cid, "ابعت ID اللي هتفك حظره:"); return
    if d == "a_points": waiting[cid] = ("points", None); bot.send_message(cid, "ابعت: ID عدد\nمثال: 123456 5"); return
    if d == "a_search": waiting[cid] = ("search", None); bot.send_message(cid, "ابعت ID او كود او يوزر المستخدم:"); return
    if d == "a_stats":
        tot = sum(v.get("points", 0) for v in users.values()); vc = sum(1 for v in users.values() if v.get("is_vip")); bc = sum(1 for v in users.values() if v.get("banned"))
        bot.send_message(cid, "احصائيات:\nالمستخدمين: " + str(len(users)) + "\nVIP: " + str(vc) + "\nالمحظورين: " + str(bc) + "\nمجموع النقط: " + str(tot) + "\nالروابط: " + str(len(links))); return
    if d == "a_top":
        top = sorted(users.items(), key=lambda x: x[1].get("points", 0), reverse=True)[:10]
        txt = "لوحة الشرف:\n"
        for i, it in enumerate(top, 1): txt = txt + str(i) + ". " + str(it[0]) + " - " + str(it[1].get("points", 0)) + "\n"
        bot.send_message(cid, txt); return
    if d == "a_toggle":
        SETTINGS["open"] = not SETTINGS.get("open", True); save_all()
        bot.send_message(cid, "البوت بقى: " + ("مفتوح" if SETTINGS.get("open", True) else "مقفول")); return
    if d == "a_users":
        items = list(users.items())[:30]
        if not items: bot.send_message(cid, "مفيش مستخدمين"); return
        txt = ""
        for k, v in items: txt = txt + str(k) + " | نقط: " + str(v.get("points", 0)) + (" VIP" if v.get("is_vip") else "") + (" محظور" if v.get("banned") else "") + "\n"
        bot.send_message(cid, txt); return
    if d == "a_makelink": waiting[cid] = ("makelink", None); bot.send_message(cid, "ابعت كده: عدد النقط عدد المرات\nمثال: 5 10"); return
    if d == "a_mylinks":
        if not links: bot.send_message(cid, "مفيش روابط لسه"); return
        try: uname = bot.get_me().username
        except Exception: uname = "BOT"
        txt = "روابطك:\n\n"
        for code, L in links.items(): txt = txt + "كود " + code + " | +" + str(L.get("points", 0)) + " نقطة | " + str(L.get("used", 0)) + "/" + str(L.get("max_uses", 0)) + "\nhttps://t.me/" + uname + "?start=link_" + code + "\n\n"
        bot.send_message(cid, txt); return
    if d == "a_backup":
        save_all()
        try:
            bot.send_document(cid, open("users.json", "rb"), caption="نسخة المستخدمين"); bot.send_document(cid, open("settings.json", "rb"), caption="نسخة الاعدادات")
        except Exception: bot.send_message(cid, "تم الحفظ")
        return
    if d == "a_reset":
        for v in users.values(): v["points"] = 0
        save_all(); bot.send_message(cid, "تم تصفير الكل"); return
    if d == "mycode":
        code = get_user_code(cid)
        try:
            from telebot import types as _types
            kb = _types.InlineKeyboardMarkup()
            kb.add(_types.InlineKeyboardButton(text="📋 " + code, copy_text=_types.CopyTextButton(text=code)))
            bot.send_message(cid, "🎟️ كودك الخاص:", reply_markup=kb)
        except Exception:
            bot.send_message(cid, "🎟️ كودك الخاص:" + chr(10) + "<code>" + code + "</code>", parse_mode="HTML")
        return
    if d == "a_codes":
        from telebot import types as _t
        if not users:
            bot.send_message(cid, "مفيش مستخدمين لسه")
            return
        for uid, u in list(users.items()):
            if not u.get("code"):
                u["code"] = gen_user_code()
            save_all()
            name = str(u.get("name", "بدون"))
            un = str(u.get("username", ""))
            code = str(u.get("code"))
            pts = str(u.get("points", 0))
            kb = _t.InlineKeyboardMarkup()
            kb.add(_t.InlineKeyboardButton(text="📋 " + code, copy_text=_t.CopyTextButton(text=code)))
            kb.add(_t.InlineKeyboardButton(text="🆔 " + str(uid), copy_text=_t.CopyTextButton(text=str(uid))))
            if un:
                kb.add(_t.InlineKeyboardButton(text="🔗 " + un, copy_text=_t.CopyTextButton(text=un)))
            kb.add(_t.InlineKeyboardButton(text="👤 " + name, copy_text=_t.CopyTextButton(text=name)))
            txt = "🎟️ مستخدم" + chr(10) + "⭐ النقط: " + pts + chr(10) + "دوس على أي زرار عشان يتنسخ:"
            bot.send_message(cid, txt, reply_markup=kb)
        return
    if d == "a_control":
        waiting[cid] = ("control_id", None)
        bot.send_message(cid, "ابعت ID او كود او يوزر المستخدم اللي عايز تتحكم فيه:")
        return
    if d == "a_addadmin": waiting[cid] = ("addadmin", None); bot.send_message(cid, "الادمنز: " + str(ADMINS) + "\nابعت ID الادمن الجديد:"); return
    if d == "b_add": waiting[cid] = ("b_add", None); bot.send_message(cid, "ابعت اسم الزرار الجديد:"); return
    if d == "b_del": waiting[cid] = ("b_del", None); bot.send_message(cid, "ابعت رقم الزرار اللي هتحذفه:\n" + btn_list()); return
    if d == "b_rename": waiting[cid] = ("b_rename_num", None); bot.send_message(cid, "ابعت رقم الزرار اللي هتغير اسمه:"); return
    if d == "b_move": waiting[cid] = ("b_move", None); bot.send_message(cid, "ابعت كده: رقم الزرار اتجاه\nمثال: 1 فوق / 2 تحت"); return
    if d == "b_link": waiting[cid] = ("b_link_num", None); bot.send_message(cid, "ابعت رقم الزرار اللي هتغير اللينك بتاعه:"); return
    if d == "b_video": waiting[cid] = ("b_video_num", None); bot.send_message(cid, "ابعت رقم الزرار اللي هتحطله فيديو:\n" + btn_list()); return
    if d == "b_photo": waiting[cid] = ("b_photo_num", None); bot.send_message(cid, "ابعت رقم الزرار اللي هتحطله صورة:\n" + btn_list()); return
    if d == "b_text": waiting[cid] = ("b_text_num", None); bot.send_message(cid, "ابعت رقم الزرار اللي هتحطله نص:\n" + btn_list()); return
    if d == "b_clear_media": waiting[cid] = ("b_clear_num", None); bot.send_message(cid, "ابعت رقم الزرار اللي هتمسح منه الفيديو / الصورة:\n" + btn_list()); return
    if d == "vip_give": waiting[cid] = ("vip_give", None); bot.send_message(cid, "ابعت ID اللي هتديله VIP:"); return
    if d == "vip_take": waiting[cid] = ("vip_take", None); bot.send_message(cid, "ابعت ID اللي هتشيل منه VIP:"); return
    if d == "vip_list":
        v = [str(k) for k, u in users.items() if u.get("is_vip")]; bot.send_message(cid, "قائمة VIP:\n" + ("\n".join(v) if v else "مفيش حد")); return
    if d == "vip_edit": waiting[cid] = ("vip_edit_num", None); bot.send_message(cid, "ابعت رقم الميزة اللي هتعدلها:"); return
    if d == "vip_add": waiting[cid] = ("vip_add", None); bot.send_message(cid, "ابعت الميزة الجديدة:"); return
    if d == "vip_del": waiting[cid] = ("vip_del", None); bot.send_message(cid, "ابعت رقم الميزة اللي هتحذفها:"); return
def control_kb(tid):
    from telebot import types as _t
    kb = _t.InlineKeyboardMarkup()
    kb.add(_t.InlineKeyboardButton("➕ زود نقط", callback_data="ctrl:points_add:" + str(tid)), _t.InlineKeyboardButton("➖ نقص نقط", callback_data="ctrl:points_sub:" + str(tid)))
    kb.add(_t.InlineKeyboardButton("🚫 حظر", callback_data="ctrl:ban:" + str(tid)), _t.InlineKeyboardButton("✅ فك حظر", callback_data="ctrl:unban:" + str(tid)))
    kb.add(_t.InlineKeyboardButton("⭐ VIP", callback_data="ctrl:vip:" + str(tid)), _t.InlineKeyboardButton("❌ شيل VIP", callback_data="ctrl:unvip:" + str(tid)))
    kb.add(_t.InlineKeyboardButton("🗑️ مسح", callback_data="ctrl:del:" + str(tid)), _t.InlineKeyboardButton("🔙 رجوع", callback_data="admin_main"))
    return kb
@bot.message_handler(content_types=['text', 'video', 'photo', 'document', 'voice'])
def all_msg(msg):
    cid = msg.chat.id
    # --- رد على زود/نقص نقط من التحكم ---
    try:
        if cid in waiting and waiting[cid][0] in ("ctrl_points_add", "ctrl_points_sub"):
            act2, tid2 = waiting[cid]
            try: num = int((msg.text or "").strip())
            except: bot.send_message(cid, "ابعت رقم بس:"); return
            if tid2 not in users: bot.send_message(cid, "مش موجود"); waiting.pop(cid, None); return
            if act2 == "ctrl_points_add": users[tid2]["points"] = users[tid2].get("points", 0) + num
            else: users[tid2]["points"] = max(0, users[tid2].get("points", 0) - num)
            save_all(); waiting.pop(cid, None)
            bot.send_message(cid, "✅ نقط " + str(tid2) + " بقت: " + str(users[tid2]["points"]), reply_markup=control_kb(tid2))
            return
    except Exception as e:
        print("ctrl_points error:", e)
    # --- تحكم بالكود او الايدي - اول حاجة في all_msg ---
    try:
        if cid in waiting and waiting[cid][0] == "control_id":
            inp = (msg.text or "").strip()
            target = None
            target_id = None
            for uid2, u2 in list(users.items()):
                if str(u2.get("code", "")).strip().upper() == inp.upper():
                    target = u2; target_id = uid2; break
            if target is None:
                if inp in users: target = users[inp]; target_id = inp
                else:
                    try:
                        tid = int(inp)
                        if tid in users: target = users[tid]; target_id = tid
                        elif str(tid) in users: target = users[str(tid)]; target_id = str(tid)
                    except: pass
            if target is None:
                bot.send_message(cid, "❌ مش لاقي حد بالكود او الايدي ده، ابعت تاني:")
                return
            waiting[cid] = ("control_menu", target_id)
            bot.send_message(cid, "✅ لقيته: " + str(target.get("name", "بدون")) + " | كود: " + str(target.get("code", "")) + " | نقط: " + str(target.get("points", 0)) + chr(10) + "الايدي: " + str(target_id))
            try:
                bot.send_message(cid, "اختار:", reply_markup=control_kb(target_id))
            except Exception as e:
                bot.send_message(cid, "قايمة التحكم مش شغالة: " + str(e))
            return
    except Exception as e:
        print("control_id error:", e)
        bot.send_message(cid, "حصل خطأ في التحكم: " + str(e))
        return
    text = msg.text.strip() if msg.text else ""
    now = time.time()
    if cid in last_msg and now - last_msg[cid] < 0.8 and msg.content_type == "text": return
    last_msg[cid] = now
    if is_admin(cid) and cid in waiting:
        action, key = waiting[cid]
        if text == "/cancel": waiting.pop(cid, None); bot.send_message(cid, "تم الالغاء"); return
        if action in ["b_video_file", "b_photo_file", "b_add_video_file", "b_add_photo_file"]:
            fid = ""
            if msg.content_type == "video" and msg.video: fid = msg.video.file_id
            elif msg.content_type == "photo" and msg.photo: fid = msg.photo[-1].file_id
            elif msg.content_type == "document" and msg.document: fid = msg.document.file_id
            if fid == "": bot.send_message(cid, "ابعت فيديو / صورة صح، مش نص"); return
            waiting.pop(cid, None)
            if action == "b_video_file":
                SETTINGS["main_buttons"][key].update({"content_type": "video", "file_id": fid, "action": "custom_video"}); save_all(); bot.send_message(cid, "تم! الزرار بقى فيه فيديو"); buttons_menu(cid); return
            if action == "b_photo_file":
                SETTINGS["main_buttons"][key].update({"content_type": "photo", "file_id": fid, "action": "custom_photo"}); save_all(); bot.send_message(cid, "تم! الزرار بقى فيه صورة"); buttons_menu(cid); return
            if action == "b_add_video_file":
                SETTINGS["main_buttons"].append({"text": key, "action": "custom_video", "content_type": "video", "file_id": fid, "caption": key, "url": ""}); save_all(); bot.send_message(cid, "تم اضافة زرار بفيديو"); buttons_menu(cid); return
            if action == "b_add_photo_file":
                SETTINGS["main_buttons"].append({"text": key, "action": "custom_photo", "content_type": "photo", "file_id": fid, "caption": key, "url": ""}); save_all(); bot.send_message(cid, "تم اضافة زرار بصورة"); buttons_menu(cid); return
        if action == "broadcast" and msg.content_type in ["video", "photo", "document"]:
            fid = ""; ctype = msg.content_type
            if ctype == "video": fid = msg.video.file_id
            elif ctype == "photo": fid = msg.photo[-1].file_id
            elif ctype == "document": fid = msg.document.file_id
            cap = msg.caption or ""; waiting.pop(cid, None); c = 0
            for uid in list(users.keys()):
                try:
                    if ctype == "video": bot.send_video(uid, fid, caption=cap)
                    elif ctype == "photo": bot.send_photo(uid, fid, caption=cap)
                    else: bot.send_document(uid, fid, caption=cap)
                    c = c + 1
                except Exception: pass
            bot.send_message(cid, "تم الارسال لـ " + str(c)); return
        waiting.pop(cid, None)
        if action == "set_text": TEXTS[key] = text; save_all(); bot.send_message(cid, "تم " + key + " = " + TEXTS[key]); admin_main(cid); return
        if action == "set":
            if key == "required_points":
                try: SETTINGS[key] = int(text)
                except Exception: bot.send_message(cid, "لازم تبعت رقم!"); return
            else:
                SETTINGS[key] = text
                if key == "site_code": TEXTS["final_code"] = "" + text
            save_all(); bot.send_message(cid, "تم " + key + " = " + str(SETTINGS[key])); admin_main(cid); return
        if action == "broadcast":
            c = 0
            for uid in list(users.keys()):
                try: bot.send_message(uid, text); c = c + 1
                except Exception: pass
            bot.send_message(cid, "تم الارسال لـ " + str(c)); return
        if action == "ban":
            uid = int(text); users.setdefault(uid, new_user()); users[uid]["banned"] = True; save_all(); bot.send_message(cid, "تم حظر " + str(uid))
    if waiting[cid][0] == "control_id":
        inp = msg.text.strip()
        target = None
        target_id = None
        # 1. كود
        for uid2, u2 in list(users.items()):
            if str(u2.get("code", "")).strip().upper() == inp.upper():
                target = u2
                target_id = uid2
                break
        # 2. ايدي
        if target is None:
            try:
                tid = int(inp)
                if tid in users:
                    target = users[tid]
                    target_id = tid
                elif str(tid) in users:
                    target = users[str(tid)]
                    target_id = str(tid)
            except:
                pass
            if target is None and inp in users:
                target = users[inp]
                target_id = inp
        # 3. يوزر
        if target is None:
            clean = inp.replace("@", "").lower()
            for uid2, u2 in list(users.items()):
                if str(u2.get("username", "")).replace("@", "").lower() == clean:
                    target = u2
                    target_id = uid2
                    break
        if target is None:
            bot.send_message(cid, "❌ مش لاقي مستخدم بالكود او الايدي او اليوزر ده، جرب تاني:")
            return
        waiting[cid] = ("control_menu", target_id)
        try:
            bot.send_message(cid, "✅ لقيته: " + str(target.get("name", "بدون")) + " | الكود: " + str(target.get("code", "")) + " | النقط: " + str(target.get("points", 0)), reply_markup=control_kb(target_id))
        except Exception:
            bot.send_message(cid, "✅ لقيته: " + str(target.get("name", "بدون")) + " | الكود: " + str(target.get("code", "")) + " | النقط: " + str(target.get("points", 0)))
        return
        if action == "unban":
            try:
                uid = int(text)
                if uid in users: users[uid]["banned"] = False; save_all(); bot.send_message(cid, "تم فك حظر " + str(uid))
            except Exception: bot.send_message(cid, "ابعت ID صح")
            return
        if action == "points":
            try:
                p = text.split(); uid = int(p[0]); num = int(p[1]); users.setdefault(uid, new_user()); users[uid]["points"] = max(0, users[uid].get("points", 0) + num); save_all(); bot.send_message(cid, "نقط " + str(uid) + " بقت " + str(users[uid]["points"]))
            except Exception: bot.send_message(cid, "اكتب صح: ID عدد")
            return
        if action == "search":
            try:
                uid = int(text)
                if uid in users:
                    u = users[uid]; bot.send_message(cid, "ID: " + str(uid) + "\nنقط: " + str(u.get("points", 0)) + "\nVIP: " + str(u.get("is_vip")) + "\nمحظور: " + str(u.get("banned")) + "\nالمرحلة: " + str(u.get("step")) + "\nدعوات: " + str(u.get("invites", 0)))
                else: bot.send_message(cid, "مش موجود")
            except Exception: bot.send_message(cid, "ابعت ID صح")
            return
        if action == "addadmin":
            try:
                nid = int(text)
                if nid not in ADMINS: ADMINS.append(nid)
                bot.send_message(cid, "تم اضافة ادمن " + text)
            except Exception: bot.send_message(cid, "ابعت ID صح")
            return
        if action == "makelink":
            try:
                p = text.split(); pts = int(p[0]); uses = int(p[1]); code = "".join(random.choices(string.ascii_letters + string.digits, k=6)); links[code] = {"points": pts, "max_uses": uses, "used": 0, "used_by": []}; save_all()
                try: uname = bot.get_me().username
                except Exception: uname = "BOT"
                bot.send_message(cid, "تم عمل الرابط!\n+" + str(pts) + " نقطة | " + str(uses) + " مرة\nالرابط:\nhttps://t.me/" + uname + "?start=link_" + code)
            except Exception: bot.send_message(cid, "اكتب صح: 5 10")
            return
        if action == "b_add": waiting[cid] = ("b_add_type", text); bot.send_message(cid, "الزرار: " + text + "\nابعت نوع الزرار: فيديو / صورة / نص / تم / vip / daily / top / luck / level / لينك"); return
        if action == "b_add_type":
            name = key; low = text.lower()
            if low in ["فيديو", "video"]: waiting[cid] = ("b_add_video_file", name); bot.send_message(cid, "ابعت الفيديو دلوقتي:"); return
            if low in ["صورة", "photo"]: waiting[cid] = ("b_add_photo_file", name); bot.send_message(cid, "ابعت الصورة دلوقتي:"); return
            if low in ["نص", "text"]: waiting[cid] = ("b_add_text", name); bot.send_message(cid, "ابعت النص اللي هيظهر:"); return
            if low in ["لينك", "url"]: waiting[cid] = ("b_add_url", name); bot.send_message(cid, "ابعت اللينك:"); return
            if low == "vip": SETTINGS["main_buttons"].append({"text": name, "action": "vip_show", "content_type": "none", "file_id": "", "caption": "", "url": ""})
            elif low == "daily": SETTINGS["main_buttons"].append({"text": name, "action": "daily", "content_type": "none", "file_id": "", "caption": "", "url": ""})
            elif low == "top": SETTINGS["main_buttons"].append({"text": name, "action": "top", "content_type": "none", "file_id": "", "caption": "", "url": ""})
            elif low == "luck": SETTINGS["main_buttons"].append({"text": name, "action": "luck", "content_type": "none", "file_id": "", "caption": "", "url": ""})
            elif low == "level": SETTINGS["main_buttons"].append({"text": name, "action": "level", "content_type": "none", "file_id": "", "caption": "", "url": ""})
            else: SETTINGS["main_buttons"].append({"text": name, "action": "done", "content_type": "none", "file_id": "", "caption": "", "url": ""})
            save_all(); bot.send_message(cid, "تم اضافة زرار " + name); buttons_menu(cid); return
        if action == "b_add_text":
            SETTINGS["main_buttons"].append({"text": key, "action": "custom_text", "content_type": "text", "file_id": "", "caption": text, "url": ""}); save_all(); bot.send_message(cid, "تم اضافة زرار " + key + " بنص"); buttons_menu(cid); return
        if action == "b_add_url":
            SETTINGS["main_buttons"].append({"text": key, "action": "url", "content_type": "none", "file_id": "", "caption": "", "url": text}); save_all(); bot.send_message(cid, "تم اضافة زرار " + key); buttons_menu(cid); return
        if action == "b_del":
            try: d = SETTINGS["main_buttons"].pop(int(text) - 1); save_all(); bot.send_message(cid, "تم حذف " + d["text"])
            except Exception: bot.send_message(cid, "رقم غلط")
            buttons_menu(cid); return
        if action == "b_rename_num":
            try: waiting[cid] = ("b_rename_text", int(text)); bot.send_message(cid, "ابعت الاسم الجديد للزرار:")
            except Exception: bot.send_message(cid, "ابعت رقم صح")
            return
        if action == "b_rename_text":
            try: SETTINGS["main_buttons"][key - 1]["text"] = text; save_all(); bot.send_message(cid, "تم تعديل الاسم")
            except Exception: bot.send_message(cid, "رقم غلط")
            buttons_menu(cid); return
        if action == "b_move":
            try:
                p = text.split(); num = int(p[0]) - 1; b = SETTINGS["main_buttons"].pop(num)
                if p[1] == "فوق": SETTINGS["main_buttons"].insert(max(0, num - 1), b)
                else: SETTINGS["main_buttons"].insert(min(len(SETTINGS["main_buttons"]), num + 1), b)
                save_all(); bot.send_message(cid, "تم تغيير المكان")
            except Exception: bot.send_message(cid, "اكتب: 1 فوق")
            buttons_menu(cid); return
        if action == "b_link_num":
            try: waiting[cid] = ("b_link_url", int(text)); bot.send_message(cid, "ابعت اللينك الجديد:")
            except Exception: bot.send_message(cid, "ابعت رقم صح")
            return
        if action == "b_link_url":
            try: SETTINGS["main_buttons"][key - 1].update({"action": "url", "url": text, "content_type": "none", "file_id": ""}); save_all(); bot.send_message(cid, "تم تغيير اللينك")
            except Exception: bot.send_message(cid, "رقم غلط")
            buttons_menu(cid); return
        if action == "b_video_num":
            try: waiting[cid] = ("b_video_file", int(text) - 1); bot.send_message(cid, "ابعت الفيديو دلوقتي:")
            except Exception: bot.send_message(cid, "ابعت رقم صح")
            return
        if action == "b_photo_num":
            try: waiting[cid] = ("b_photo_file", int(text) - 1); bot.send_message(cid, "ابعت الصورة دلوقتي:")
            except Exception: bot.send_message(cid, "ابعت رقم صح")
            return
        if action == "b_text_num":
            try: waiting[cid] = ("b_text_content", int(text) - 1); bot.send_message(cid, "ابعت النص اللي هيظهر لما حد يدوس الزرار:")
            except Exception: bot.send_message(cid, "ابعت رقم صح")
            return
        if action == "b_text_content":
            SETTINGS["main_buttons"][key].update({"content_type": "text", "caption": text, "action": "custom_text"}); save_all(); bot.send_message(cid, "تم! الزرار بقى فيه نص"); buttons_menu(cid); return
        if action == "b_clear_num":
            try: SETTINGS["main_buttons"][int(text) - 1].update({"content_type": "none", "file_id": "", "caption": ""}); save_all(); bot.send_message(cid, "تم مسح الفيديو / الصورة")
            except Exception: bot.send_message(cid, "رقم غلط")
            buttons_menu(cid); return
        if action == "vip_give":
            try: uid = int(text); users.setdefault(uid, new_user()); users[uid]["is_vip"] = True; save_all(); bot.send_message(cid, "تم ادخال " + str(uid) + " VIP")
            except Exception: bot.send_message(cid, "ابعت ID صح")
            return
        if action == "vip_take":
            try:
                uid = int(text)
                if uid in users: users[uid]["is_vip"] = False; save_all(); bot.send_message(cid, "تم ازالة VIP من " + str(uid))
            except Exception: bot.send_message(cid, "ابعت ID صح")
            return
        if action == "vip_edit_num":
            try: waiting[cid] = ("vip_edit_text", int(text)); bot.send_message(cid, "ابعت النص الجديد للميزة " + text + ":\nالحالي: " + SETTINGS["vip_features"][int(text) - 1])
            except Exception: bot.send_message(cid, "ابعت رقم صح")
            return
        if action == "vip_edit_text":
            try: SETTINGS["vip_features"][key - 1] = text; save_all(); bot.send_message(cid, "تم تعديل الميزة")
            except Exception: bot.send_message(cid, "رقم غلط")
            vip_menu(cid); return
        if action == "vip_add": SETTINGS["vip_features"].append(text); save_all(); bot.send_message(cid, "تم اضافة ميزة بقى عندك " + str(len(SETTINGS["vip_features"]))); vip_menu(cid); return
        if action == "vip_del":
            try: d = SETTINGS["vip_features"].pop(int(text) - 1); save_all(); bot.send_message(cid, "تم حذف: " + d)
            except Exception: bot.send_message(cid, "رقم غلط")
            vip_menu(cid); return
        if action == "control_id":
            try:
                uid = int(text)
                if uid not in users:
                    bot.send_message(cid, 'المستخدم مش موجود'); return
                waiting[cid] = ("control_act", uid)
                u = users[uid]
                code = u.get('code', 'بدون')
                bot.send_message(cid, 'المستخدم:\nالاسم: ' + str(u.get('name', '')) + '\nاليوزر: ' + str(u.get('username', '')) + '\nالايدي: ' + str(uid) + '\nالكود: ' + str(code) + '\nالنقط: ' + str(u.get('points', 0)) + '\nVIP: ' + str(u.get('is_vip')) + '\nمحظور: ' + str(u.get('banned')) + '\n\nابعت:\nاضف 5  (يزود 5 نقط)\nاخصم 5  (يخصم 5 نقط)\nحظر\nفك حظر\nادي VIP\nشيل VIP\nكود جديد')
            except Exception:
                bot.send_message(cid, 'ابعت ID صح')
            return
        if action == "control_act":
            uid = key
            if uid not in users:
                bot.send_message(cid, 'المستخدم مش موجود'); return
            low = text.strip()
            if low.startswith('اضف') or low.lower().startswith('add'):
                try:
                    n = int(low.split()[-1]); users[uid]['points'] = users[uid].get('points', 0) + n; save_all(); bot.send_message(cid, 'تم اضافة ' + str(n) + ' نقط\nنقطه بقت: ' + str(users[uid]['points']))
                except Exception: bot.send_message(cid, 'اكتب: اضف 5')
                return
            if low.startswith('اخصم') or low.lower().startswith('deduct'):
                try:
                    n = int(low.split()[-1]); users[uid]['points'] = max(0, users[uid].get('points', 0) - n); save_all(); bot.send_message(cid, 'تم خصم ' + str(n) + ' نقط\nنقطه بقت: ' + str(users[uid]['points']))
                except Exception: bot.send_message(cid, 'اكتب: اخصم 5')
                return
            if low == 'حظر':
                users[uid]['banned'] = True; save_all(); bot.send_message(cid, 'تم حظر ' + str(uid)); return
            if low == 'فك حظر':
                users[uid]['banned'] = False; save_all(); bot.send_message(cid, 'تم فك حظر ' + str(uid)); return
            if low == 'ادي VIP':
                users[uid]['is_vip'] = True; save_all(); bot.send_message(cid, 'تم ادخال ' + str(uid) + ' VIP'); return
            if low == 'شيل VIP':
                users[uid]['is_vip'] = False; save_all(); bot.send_message(cid, 'تم ازالة VIP من ' + str(uid)); return
            if low == 'كود جديد':
                users[uid]['code'] = gen_user_code(); save_all(); bot.send_message(cid, 'الكود الجديد: ' + users[uid]['code']); return
            bot.send_message(cid, 'اكتب: اضف 5 / اخصم 5 / حظر / فك حظر / ادي VIP / شيل VIP / كود جديد')
            return
        if action == "do_reply":
            try: bot.send_message(key, "رد الادمن عليك:\n" + text); bot.send_message(cid, "تم ارسال ردك")
            except Exception: bot.send_message(cid, "المستخدم قافل البوت")
            return
        if action == "contact":
            for a in ADMINS:
                try:
                    m = InlineKeyboardMarkup(row_width=1); m.add(InlineKeyboardButton("رد عليه", callback_data="reply_" + str(cid))); bot.send_message(a, "رسالة من " + str(cid) + ":\n" + text, reply_markup=m)
                except Exception: pass
            bot.send_message(cid, TEXTS["contact_ok"]); return
    if is_admin(cid) and users.get(cid, {}).get("step") not in ("point", "two"): return
    if cid not in users: return
    if not users[cid].get('code'): users[cid]['code'] = gen_user_code(); save_all()
    if not is_admin(cid) and msg.content_type == 'text' and text: forward_to_admin(cid, text)
    if users[cid].get("banned"): bot.send_message(cid, TEXTS["ban_msg"]); return
    if not check_joined(cid): send_join(cid); return
    step = users[cid].get("step", "collect")
    if step == "point": users[cid]["point"] = text; users[cid]["step"] = "two"; save_all(); bot.send_message(cid, TEXTS["send_two"]); return
    if step == "two": users[cid]["step"] = "done"; save_all(); bot.send_message(cid, TEXTS["loading"]); bot.send_message(cid, get_user_code(cid)); return
print("البوت شغال...")
# --- Keep Alive لـ Render ---
from flask import Flask
import threading, os
app = Flask(__name__)
@app.route("/")
def home(): return "BHX0 شغال"
threading.Thread(target=lambda: app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000))), daemon=True).start()
# --- نهاية Keep Alive ---

while True:
    try: 
        bot.infinity_polling(timeout=60, long_polling_timeout=60)
    except Exception as e: print("فصل، هحاول تاني...", e); time.sleep(5)
