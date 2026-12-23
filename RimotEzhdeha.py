# ═══════════════════════════════════════════════════════════
# ✏️ CONFIG — این ۳ خط رو پر کن
# ═══════════════════════════════════════════════════════════
BOT_TOKEN = "6781691391:AAGCYF7zi--4FJmrlHAqxtXkknlioT6WvVo"
API_ID    = 38999977
API_HASH  = "10aca93a1da1f7d8990fc8f7867b34fc"
# ═══════════════════════════════════════════════════════════

import asyncio, re, os, json, datetime, random, zipfile, io, sys
from telethon import TelegramClient, events, Button
from telethon.tl.functions.messages import (
    ImportChatInviteRequest, ExportChatInviteRequest,
    DeleteChatUserRequest, GetScheduledHistoryRequest,
    DeleteScheduledMessagesRequest, ForwardMessagesRequest,
    SendReactionRequest, ReportRequest,
)
from telethon.tl.functions.channels import JoinChannelRequest, LeaveChannelRequest
from telethon.tl.functions.account import UpdateProfileRequest
from telethon.tl.functions.photos import UploadProfilePhotoRequest
from telethon.tl.types import (
    Channel, Chat, ReactionEmoji, InputReportReasonSpam,
    InputReportReasonViolence, InputReportReasonPornography,
    InputReportReasonChildAbuse, InputReportReasonOther,
)
from telethon.errors import (
    UserAlreadyParticipantError, InviteHashExpiredError, InviteHashInvalidError,
    ChannelsTooMuchError, ChannelPrivateError, ChatAdminRequiredError,
    FloodWaitError, UsernameOccupiedError, UsernameInvalidError,
    UsernameNotModifiedError, InviteRequestSentError,
    PhoneCodeExpiredError, PhoneCodeInvalidError, MessageIdInvalidError,
    FileReferenceExpiredError,
)

# ═══════════════════════════════════════════════════════════
# 📁 FILES
# ═══════════════════════════════════════════════════════════
SESSIONS_DIR   = "sessions"
STATE_FILE     = "state.json"
ADMINS_FILE    = "admins.json"
ACCOUNTS_FILE  = "accounts.json"
AUTOREPLY_FILE = "autoreply.json"
AUTOGIF_FILE   = "autogif.json"
REACT_FILE     = "autoreact.json"
GIF_FILE       = "saved_gif.mp4"
BANNER_FILE    = "saved_banner.jpg"
BANNER_CAP_FILE = "saved_banner.txt"
LOGS_FILE      = "bot.log"

os.makedirs(SESSIONS_DIR, exist_ok=True)

# ═══════════════════════════════════════════════════════════
# ⚙️ STATE
# ═══════════════════════════════════════════════════════════
STATE = {
    "mode": "parallel",
    "delay": 30.0,
    "text_delay": 60.0,
    "gif_delay": 60.0,
    "reply_delay": 30.0,
    "mention_delay": 30.0,
    "react_delay": 30.0,
    "banner_delay": 30.0,
    "profile_delay": 60.0,
    "leave_delay": 2.0,
    "theme": "naruto",
    "status_text": "DATTEBAYO!",
    "mention_emoji": "🍥",
    "sage_mode": False,
    "main_id": None,
    "main_phone": None,
    "active_accounts": [],
    "autogif_time": 10.0,
    "cancel_event": None,
    "running": False,
    "banner_chat": None,
    "banner_msg": None,
    "autoreact_enabled": False,
    "autoreact_emojis": ["👍","❤️","🔥","🎉","😍","😎","🤯","😢","👏","💯"],
}

ACCOUNTS = []
MAIN_ACCOUNT = None
account_clients = []
authorized_admins = set()
current_mentions = []
autoreply_targets = {}
autogif_targets = {}
autoreact_targets = {}
pending_logins = {}
LOG_LINES = []
main_client = None
_handlers_registered = False

# ═══════════════════════════════════════════════════════════
# 🎨 THEMES
# ═══════════════════════════════════════════════════════════
THEMES = {
    "naruto": {
        "name": "NARUTO", "emoji": "🍥", "tag": "DATTEBAYO!",
        "join": "ENTERED THE VILLAGE", "leave": "LEFT THE VILLAGE",
        "name_t": "SHADOW CLONE NAME UPDATED", "bio": "BIO UPDATED",
        "photo": "PHOTO CHANGED", "username": "USERNAME SET",
        "status": "RASENGAN READY", "stop": "MISSION ABORTED",
        "react": "REACTION MODE ON", "banner": "BANNER DEPLOYED",
        "forward": "FORWARD JUTSU", "error": "SHADOW CLONE FAILED",
        "login": "SUMMONING JUTSU", "login_ok": "SHINOBI JOINED",
        "sage": "SAGE MODE ACTIVE", "sage_final": "SAGE ART: ULTIMATE",
        "admin": "HOKAGE STATUS", "cleanup": "SUSANO'O PURGE",
        "logs": "SCROLL OF TRUTH", "export": "SEALING JUTSU",
        "mode": "SHADOW CLONE", "help": "SHINOBI GUIDE",
        "random": "KAGE BUNSHIN", "active": "SHINOBI UNITS",
        "time": "CHAKRA CONTROL", "report": "REPORT JUTSU",
    },
    "bleach": {
        "name": "BLEACH", "emoji": "⚔️", "tag": "BANKAI!",
        "join": "ENTERED SOUL SOCIETY", "leave": "LEFT SOUL SOCIETY",
        "name_t": "SHIKAI RELEASED", "bio": "BIO UPDATED",
        "photo": "PHOTO CHANGED", "username": "USERNAME SET",
        "status": "BANKAI READY", "stop": "BANKAI STOPPED",
        "react": "REACTION MODE ON", "banner": "BANNER DEPLOYED",
        "forward": "FORWARD JUTSU", "error": "HOLLOW ATTACK",
        "login": "SOUL REAPER LOGIN", "login_ok": "SHINIGAMI JOINED",
        "sage": "BANKAI ACTIVE", "sage_final": "BANKAI: FINAL FORM",
        "admin": "CAPTAIN STATUS", "cleanup": "KONSO PURGE",
        "logs": "SOUL SCROLL", "export": "SOUL SEALING",
        "mode": "SHUNPO", "help": "SHINIGAMI GUIDE",
        "random": "SOUL LOTTERY", "active": "SHINIGAMI UNITS",
        "time": "REIATSU CONTROL", "report": "HOLLOW REPORT",
    },
    "demonslayer": {
        "name": "DEMON SLAYER", "emoji": "💧", "tag": "HINOKAMI KAGURA!",
        "join": "ENTERED DEMON CORPS", "leave": "LEFT DEMON CORPS",
        "name_t": "BREATH STYLE UPDATED", "bio": "BIO UPDATED",
        "photo": "PHOTO CHANGED", "username": "USERNAME SET",
        "status": "BREATHING READY", "stop": "MISSION ABORTED",
        "react": "REACTION MODE ON", "banner": "BANNER DEPLOYED",
        "forward": "FORWARD JUTSU", "error": "DEMON ATTACK",
        "login": "DEMON CORPS LOGIN", "login_ok": "SLAYER JOINED",
        "sage": "BREATHING ACTIVE", "sage_final": "HINOKAMI KAGURA",
        "admin": "HASHIRA STATUS", "cleanup": "DEMON PURGE",
        "logs": "CORPS SCROLL", "export": "SEALING JUTSU",
        "mode": "BREATHING", "help": "SLAYER GUIDE",
        "random": "CORPS LOTTERY", "active": "SLAYER UNITS",
        "time": "BREATH CONTROL", "report": "DEMON REPORT",
    },
    "onepiece": {
        "name": "ONE PIECE", "emoji": "☠️", "tag": "SUN GOD NIKA!",
        "join": "JOINED THE CREW", "leave": "LEFT THE CREW",
        "name_t": "CREW NAME UPDATED", "bio": "BIO UPDATED",
        "photo": "PHOTO CHANGED", "username": "USERNAME SET",
        "status": "GEAR READY", "stop": "VOYAGE STOPPED",
        "react": "REACTION MODE ON", "banner": "BANNER DEPLOYED",
        "forward": "FORWARD JUTSU", "error": "MARINE ATTACK",
        "login": "CREW LOGIN", "login_ok": "PIRATE JOINED",
        "sage": "GEAR FIVE ACTIVE", "sage_final": "SUN GOD NIKA",
        "admin": "CAPTAIN STATUS", "cleanup": "CREW PURGE",
        "logs": "LOG POSE", "export": "SEALING JUTSU",
        "mode": "GEAR", "help": "PIRATE GUIDE",
        "random": "CREW LOTTERY", "active": "CREW UNITS",
        "time": "HAKI CONTROL", "report": "MARINE REPORT",
    },
    "aot": {
        "name": "ATTACK ON TITAN", "emoji": "🗡️", "tag": "SHINZOU WO SASAGEYO!",
        "join": "JOINED THE SURVEY CORPS", "leave": "LEFT THE CORPS",
        "name_t": "UNIFORM UPDATED", "bio": "BIO UPDATED",
        "photo": "PHOTO CHANGED", "username": "USERNAME SET",
        "status": "ODM READY", "stop": "MISSION ABORTED",
        "react": "REACTION MODE ON", "banner": "BANNER DEPLOYED",
        "forward": "FORWARD JUTSU", "error": "TITAN ATTACK",
        "login": "CORPS LOGIN", "login_ok": "SOLDIER JOINED",
        "sage": "TITAN SLAYER ACTIVE", "sage_final": "SHINZOU WO SASAGEYO",
        "admin": "COMMANDER STATUS", "cleanup": "TITAN PURGE",
        "logs": "CORPS SCROLL", "export": "SEALING JUTSU",
        "mode": "ODM", "help": "SOLDIER GUIDE",
        "random": "CORPS LOTTERY", "active": "SOLDIER UNITS",
        "time": "ODM CONTROL", "report": "TITAN REPORT",
    },
    "jujutsu": {
        "name": "JUJUTSU KAISEN", "emoji": "👁️", "tag": "UNLIMITED VOID!",
        "join": "JOINED JUJUTSU HIGH", "leave": "LEFT JUJUTSU HIGH",
        "name_t": "CURSED NAME UPDATED", "bio": "BIO UPDATED",
        "photo": "PHOTO CHANGED", "username": "USERNAME SET",
        "status": "DOMAIN READY", "stop": "DOMAIN CLOSED",
        "react": "REACTION MODE ON", "banner": "BANNER DEPLOYED",
        "forward": "FORWARD JUTSU", "error": "CURSE ATTACK",
        "login": "SORCERER LOGIN", "login_ok": "SORCERER JOINED",
        "sage": "DOMAIN EXPANSION", "sage_final": "UNLIMITED VOID",
        "admin": "SPECIAL GRADE", "cleanup": "CURSE PURGE",
        "logs": "SORCERER SCROLL", "export": "SEALING JUTSU",
        "mode": "DOMAIN", "help": "SORCERER GUIDE",
        "random": "SORCERER LOTTERY", "active": "SORCERER UNITS",
        "time": "CURSED CONTROL", "report": "CURSE REPORT",
    },
    "dragonball": {
        "name": "DRAGON BALL", "emoji": "⚡", "tag": "KAMEHAMEHA!",
        "join": "JOINED Z FIGHTERS", "leave": "LEFT Z FIGHTERS",
        "name_t": "FIGHTER NAME UPDATED", "bio": "BIO UPDATED",
        "photo": "PHOTO CHANGED", "username": "USERNAME SET",
        "status": "KI READY", "stop": "BATTLE STOPPED",
        "react": "REACTION MODE ON", "banner": "BANNER DEPLOYED",
        "forward": "FORWARD JUTSU", "error": "ENEMY ATTACK",
        "login": "FIGHTER LOGIN", "login_ok": "FIGHTER JOINED",
        "sage": "ULTRA INSTINCT", "sage_final": "KAMEHAMEHA",
        "admin": "GOD STATUS", "cleanup": "KI PURGE",
        "logs": "DRAGON SCROLL", "export": "SEALING JUTSU",
        "mode": "INSTINCT", "help": "FIGHTER GUIDE",
        "random": "DRAGON LOTTERY", "active": "FIGHTER UNITS",
        "time": "KI CONTROL", "report": "ENEMY REPORT",
    },
}

def T(key):
    return THEMES.get(STATE.get("theme", "naruto"), THEMES["naruto"]).get(key, key)

def emoji_T():
    return THEMES.get(STATE.get("theme", "naruto"), THEMES["naruto"])["emoji"]

def mention_emoji():
    return STATE.get("mention_emoji") or emoji_T()

# ═══════════════════════════════════════════════════════════
# 📦 LOAD/SAVE
# ═══════════════════════════════════════════════════════════
def load_json(path, default):
    if not os.path.exists(path): return default
    try:
        with open(path, "r", encoding="utf-8") as f: return json.load(f)
    except Exception: return default

def save_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        log(f"save_json {path}: {e}")

def load_state():
    data = load_json(STATE_FILE, {})
    for k in ("mode","delay","text_delay","gif_delay","reply_delay","mention_delay",
              "react_delay","banner_delay","profile_delay","leave_delay","theme",
              "status_text","mention_emoji","sage_mode","main_id","main_phone",
              "autogif_time","banner_chat","banner_msg","autoreact_enabled","autoreact_emojis"):
        if k in data: STATE[k] = data[k]

def save_state():
    data = {k: STATE[k] for k in ("mode","delay","text_delay","gif_delay","reply_delay",
            "mention_delay","react_delay","banner_delay","profile_delay","leave_delay",
            "theme","status_text","mention_emoji","sage_mode","main_id","main_phone",
            "autogif_time","banner_chat","banner_msg","autoreact_enabled","autoreact_emojis")}
    save_json(STATE_FILE, data)

def load_admins():
    global authorized_admins
    authorized_admins = set(load_json(ADMINS_FILE, []))

def save_admins():
    save_json(ADMINS_FILE, list(authorized_admins))

def load_accounts():
    global ACCOUNTS
    ACCOUNTS = load_json(ACCOUNTS_FILE, [])

def save_accounts():
    save_json(ACCOUNTS_FILE, ACCOUNTS)

def load_autoreply():
    global autoreply_targets
    autoreply_targets = {}
    for k, v in load_json(AUTOREPLY_FILE, {}).items():
        try: autoreply_targets[int(k)] = v
        except ValueError: autoreply_targets[k] = v

def save_autoreply():
    save_json(AUTOREPLY_FILE, {str(k): v for k, v in autoreply_targets.items()})

def load_autogif():
    global autogif_targets
    autogif_targets = load_json(AUTOGIF_FILE, {})

def save_autogif():
    save_json(AUTOGIF_FILE, autogif_targets)

def load_autoreact():
    global autoreact_targets
    autoreact_targets = load_json(REACT_FILE, {})

def save_autoreact():
    save_json(REACT_FILE, autoreact_targets)

def log(msg):
    line = f"[{datetime.datetime.now().strftime('%H:%M:%S')}] {msg}"
    print(line)
    LOG_LINES.append(line)
    if len(LOG_LINES) > 200: LOG_LINES[:] = LOG_LINES[-200:]
    try:
        with open(LOGS_FILE, "a", encoding="utf-8") as f: f.write(line + "\n")
    except Exception: pass

# ═══════════════════════════════════════════════════════════
# 🧰 HELPERS
# ═══════════════════════════════════════════════════════════
def normalize_digits(s):
    return s.translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789"))

async def safe_edit(event, text, **kw):
    try:
        return await event.edit(text, **kw)
    except Exception:
        try:
            return await event.respond(text, **kw)
        except Exception as e:
            log(f"safe_edit: {e}")
            return None

async def interruptible_sleep(seconds):
    try:
        await asyncio.wait_for(STATE["cancel_event"].wait(), timeout=seconds)
        return True
    except asyncio.TimeoutError:
        return False

def parse_invite(text):
    text = (text or "").strip()
    m = re.search(r't\.me/(?:\+|joinchat/)([A-Za-z0-9_-]+)', text)
    if m: return ("hash", m.group(1))
    m = re.search(r't\.me/([A-Za-z][A-Za-z0-9_]{3,})', text)
    if m: return ("public", m.group(1))
    m = re.match(r'^@([A-Za-z][A-Za-z0-9_]{3,})$', text)
    if m: return ("public", m.group(1))
    return None

def parse_tme_link(text):
    m = re.search(r't\.me/c/(\d+)/(\d+)', text)
    if m: return ("-100" + m.group(1), int(m.group(2)))
    m = re.search(r't\.me/([A-Za-z][A-Za-z0-9_]{3,})/(\d+)', text)
    if m: return (m.group(1), int(m.group(2)))
    return None

async def resolve_link(client, link):
    parsed = parse_tme_link(link)
    if not parsed: return None, None
    chat_ref, msg_id = parsed
    try:
        if chat_ref.startswith("-100"):
            entity = await client.get_entity(int(chat_ref))
        else:
            entity = await client.get_entity(chat_ref)
        return entity, msg_id
    except Exception as e:
        log(f"resolve_link: {e}")
        return None, None

async def get_reply_sender(event):
    if not event.reply_to_msg_id: return None
    try:
        replied = await event.get_reply_message()
        return await replied.get_sender()
    except Exception:
        return None

def build_mention_html(user_id):
    return f'<a href="tg://user?id={user_id}">{mention_emoji()}</a>'

def build_text_with_mentions(base_text, extra_ids=None, auto_id=None):
    ids = []
    if auto_id: ids.append(auto_id)
    if extra_ids: ids.extend(extra_ids)
    if not ids: return base_text
    mentions = " ".join(build_mention_html(i) for i in ids)
    return f"{base_text} {mentions}"

def active_clients():
    if not account_clients: return []
    if STATE.get("sage_mode"): return account_clients
    active = STATE.get("active_accounts") or []
    if not active: return account_clients
    return [a for a in account_clients if a["phone"] in active]

def clients_for_command(count=None):
    pool = active_clients()
    if not pool: return []
    if count is None: return pool
    try: count = int(count)
    except ValueError: return pool
    if count <= 0: return []
    if count >= len(pool): return pool
    return random.sample(pool, count)

def extract_command(raw):
    if not raw: return ""
    return raw.strip().split()[0]

def download_client_for_event(event):
    if MAIN_ACCOUNT and MAIN_ACCOUNT.get("client"):
        return MAIN_ACCOUNT["client"]
    accs = active_clients()
    if accs:
        return accs[0]["client"]
    return main_client

# ═══════════════════════════════════════════════════════════
# 📤 SEND + LIVE
# ═══════════════════════════════════════════════════════════
async def _send_one(acc, chat_id, text, reply_to, file_path, forward_ref=None):
    c = acc["client"]
    try:
        if forward_ref:
            src_chat, src_msg = forward_ref
            await c.forward_messages(chat_id, src_msg, from_peer=src_chat)
            return True
        if file_path:
            if reply_to:
                await c.send_file(chat_id, file=file_path, reply_to=reply_to)
            else:
                await c.send_file(chat_id, file=file_path)
        else:
            kwargs = {"parse_mode": "html"}
            if reply_to: kwargs["reply_to"] = reply_to
            await c.send_message(chat_id, text, **kwargs)
        return True
    except FloodWaitError as e:
        log(f"⏳ {acc['phone']}: wait {e.seconds}s")
        await asyncio.sleep(e.seconds)
        return await _send_one(acc, chat_id, text, reply_to, file_path, forward_ref)
    except Exception as e:
        log(f"❌ {acc['phone']}: {type(e).__name__}: {e}")
        return False

async def run_live(accounts, chat_id, text_builder, delay, reply_to=None,
                   file_path=None, count=None, forward_ref=None):
    STATE["cancel_event"] = asyncio.Event()
    STATE["running"] = True
    mode = STATE["mode"]
    if STATE.get("sage_mode"):
        mode = "parallel"
        delay = max(1.0, delay / 2)
    round_no = 0
    total_sent = 0
    target = count
    try:
        while not STATE["cancel_event"].is_set():
            if target is not None and total_sent >= target: break
            round_no += 1
            text = text_builder() if text_builder else None
            if mode == "parallel":
                tasks = [_send_one(a, chat_id, text, reply_to, file_path, forward_ref) for a in accounts]
                results = await asyncio.gather(*tasks)
                sent = sum(1 for r in results if r)
                total_sent += sent
                log(f"✅ round {round_no} | sent={sent}/{len(accounts)} | total={total_sent}")
                if target is not None and total_sent >= target: break
                if await interruptible_sleep(delay): break
            else:
                for i, a in enumerate(accounts, start=1):
                    if STATE["cancel_event"].is_set(): break
                    if target is not None and total_sent >= target: break
                    ok = await _send_one(a, chat_id, text, reply_to, file_path, forward_ref)
                    if ok: total_sent += 1
                    log(f"✅ round {round_no} ({i}/{len(accounts)}) | total={total_sent}")
                    if await interruptible_sleep(delay): break
    finally:
        STATE["running"] = False
    log(f"✅ done. rounds={round_no} total={total_sent}")

def make_text_builder(base_text, auto_id=None):
    def _b(): return build_text_with_mentions(base_text, current_mentions, auto_id=auto_id)
    return _b

# ═══════════════════════════════════════════════════════════
# 🎨 TEMPLATE BOXES
# ═══════════════════════════════════════════════════════════
def box(title, lines=None, footer=None, footer_icon="🔥"):
    em = emoji_T()
    out = [
        "╔═══════════════════════════╗",
        f"║   {em} **{title}**",
        "╚═══════════════════════════╝",
    ]
    if lines:
        out.append("         │")
        n = len(lines)
        for i, ln in enumerate(lines):
            prefix = "├──" if i < n - 1 else "└──"
            out.append(f"         {prefix} {ln}")
    if footer:
        out.append("         │")
        out.append("    ┌────▼──────────────────┐")
        out.append(f"    │  {footer_icon} **{footer}** │")
        out.append("    └───────────────────────┘")
    return "\n".join(out)

def status_box():
    em = emoji_T()
    if STATE.get("sage_mode"):
        return box(
            f"{T('sage')} {emoji_T()}",
            ["**POWER**  : **100%**", "**SPEED**  : **2x**",
             f"**UNITS**  : **{len(active_clients())}/{len(account_clients)}**"],
            T('sage_final'), "🔥"
        )
    return box(
        f"{T('status')} {em}",
        ["**CHAKRA** : **100%**",
         f"**UNITS**  : **{len(active_clients())}/{len(account_clients)}**"],
        STATE.get("status_text", T("tag")), "⚡"
    )

# ═══════════════════════════════════════════════════════════
# ✅ جواب قالب — هر ساب دقیقاً یک بار، بدون تکرار دستور
# ═══════════════════════════════════════════════════════════
async def send_each_account_reply(event, box_text, only_first=False):
    accounts = active_clients()
    if not accounts: return
    targets = accounts[:1] if only_first else accounts
    for acc in targets:
        # اگه خود این اکانت فرستنده پیامه، قالب نده
        if event.sender_id == acc["user_id"]:
            continue
        try:
            await acc["client"].send_message(
                event.chat_id, box_text,
                reply_to=event.id,
                parse_mode="md"
            )
        except Exception as e:
            log(f"send_each_account_reply {acc['phone']}: {e}")

# ═══════════════════════════════════════════════════════════
# 🧠 AUTHORIZATION
# ═══════════════════════════════════════════════════════════
def is_main_account(user_id):
    return STATE.get("main_id") and user_id == STATE["main_id"]

def is_authorized_user(user_id):
    if is_main_account(user_id): return True
    if user_id in authorized_admins: return True
    return False

async def is_authorized(event):
    try: sender = await event.get_sender()
    except Exception: return False
    if not sender: return False
    return is_authorized_user(sender.id)

def edit_main_only(event):
    if is_authorized_user(event.sender_id):
        return safe_edit(event, extract_command(event.raw_text))
    return None

# ═══════════════════════════════════════════════════════════
# 🔐 LOGIN
# ═══════════════════════════════════════════════════════════
async def cmd_bot_start(event):
    if not event.is_private: return
    uid = event.sender_id
    pending_logins.pop(uid, None)
    pending_logins[uid] = {"step": "phone"}
    btns = [[Button.inline("📱 Send Phone", b"login_phone")]]
    await event.respond(
        box(f"{T('login')} {emoji_T()}",
            ["**STEP 1** : **PHONE NUMBER**", "**شماره را بفرست یا روی دکمه بزن**"], T("tag")),
        buttons=btns
    )

async def cmd_login(event):
    if not event.is_private: return
    uid = event.sender_id
    pending_logins[uid] = {"step": "phone"}
    btns = [[Button.inline("📱 Send Phone", b"login_phone")]]
    await event.respond(
        box(f"{T('login')} {emoji_T()}",
            ["**STEP 1** : **PHONE NUMBER**", "**شماره را بفرست یا روی دکمه بزن**"], T("tag")),
        buttons=btns
    )
    try: await event.delete()
    except Exception: pass

async def on_login_phone_btn(event):
    uid = event.sender_id
    pending_logins[uid] = {"step": "phone"}
    await event.answer("Send phone")
    await event.respond(
        box("📱 **ENTER PHONE**", ["**FORMAT** : **+937...**", "**REPLY TO THIS MSG**"], T("tag")),
        buttons=Button.force_reply(single_use=True, selective=True, placeholder="+93779838254")
    )

async def on_login_code_btn(event):
    uid = event.sender_id
    if uid not in pending_logins or pending_logins[uid].get("step") != "code":
        await event.answer("No active login", alert=True)
        return
    await event.answer("Send code")
    await event.respond(
        box("🔑 **ENTER CODE**", ["**REPLY TO THIS MSG**", "**5 DIGITS**"], T("tag")),
        buttons=Button.force_reply(single_use=True, selective=True, placeholder="12345")
    )

async def handle_login_text(event):
    uid = event.sender_id
    if uid not in pending_logins:
        return False
    st = pending_logins[uid]
    txt = (event.text or "").strip()

    if st.get("step") == "phone":
        phone = normalize_digits(txt).strip()
        if not phone.startswith("+"): phone = "+" + phone
        if not re.match(r'^\+\d{7,15}$', phone):
            await event.respond(box("❌ INVALID PHONE", ["**EXAMPLE** : **+93779838254**"], T("error")))
            return True
        try:
            client = TelegramClient(os.path.join(SESSIONS_DIR, f"user_{phone.replace('+','')}"),
                                    API_ID, API_HASH)
            await client.connect()
            sent = await client.send_code_request(phone)
            st.update({"step": "code", "phone": phone, "hash": sent.phone_code_hash, "client": client})
            btns = [[Button.inline("🔑 Send Code", b"login_code")]]
            await event.respond(
                box(f"{T('login')} {emoji_T()}",
                    [f"**PHONE** : **{phone}**", "**STEP 2** : **کد را بفرست**"], T("tag")),
                buttons=btns
            )
        except FloodWaitError as e:
            await event.respond(box("⏳ FLOOD WAIT", [f"**WAIT** : **{e.seconds}s**"], T("error")))
        except Exception as e:
            log(f"login send_code: {type(e).__name__}: {e}")
            await event.respond(box("❌ LOGIN ERROR", [f"**ERR** : **{type(e).__name__}**"], T("error")))
        return True

    if st.get("step") == "code":
        code = normalize_digits(txt)
        client = st["client"]; phone = st["phone"]; phash = st["hash"]
        try:
            await client.sign_in(phone, code, phone_code_hash=phash)
        except PhoneCodeExpiredError:
            await event.respond(box("❌ CODE EXPIRED", ["**REQUEST NEW CODE**"], T("error")))
            try: await client.disconnect()
            except Exception: pass
            pending_logins.pop(uid, None)
            return True
        except PhoneCodeInvalidError:
            await event.respond(box("❌ WRONG CODE", ["**TRY AGAIN**"], T("error")))
            return True
        except Exception as e:
            if type(e).__name__ == "SessionPasswordNeededError":
                st["step"] = "password"
                await event.respond(
                    box("🔐 **PASSWORD NEEDED**", ["**2FA ENABLED**", "**رمز را بفرست**"], T("tag")),
                    buttons=Button.force_reply(single_use=True, selective=True, placeholder="Your password")
                )
                return True
            log(f"login sign_in: {type(e).__name__}: {e}")
            await event.respond(box("❌ WRONG CODE", [f"**ERR** : **{type(e).__name__}**"], T("error")))
            return True
        await _finish_login(event, client, phone)
        pending_logins.pop(uid, None)
        return True

    if st.get("step") == "password":
        pw = txt
        client = st["client"]; phone = st["phone"]
        try:
            await client.sign_in(password=pw)
            await _finish_login(event, client, phone)
            pending_logins.pop(uid, None)
        except Exception as e:
            log(f"login pw: {type(e).__name__}: {e}")
            await event.respond(box("❌ WRONG PASSWORD", [f"**ERR** : **{type(e).__name__}**"], T("error")))
        return True
    return False

async def _finish_login(event, client, phone):
    global MAIN_ACCOUNT, _handlers_registered
    try:
        me = await client.get_me()
        name = ((me.first_name or "") + (" " + me.last_name if me.last_name else "")).strip() or str(me.id)
        acc = {"phone": phone, "user_id": me.id, "name": name, "session": client.session.filename}
        for i, a in enumerate(ACCOUNTS):
            if a["phone"] == phone: ACCOUNTS[i] = acc; break
        else: ACCOUNTS.append(acc)
        save_accounts()

        if STATE.get("main_phone") and phone == STATE["main_phone"]:
            MAIN_ACCOUNT = {"client": client, "phone": phone, "user_id": me.id, "name": name}
            add_main_handlers(client)
            log(f"👑 main account ready: {phone}")
            await event.respond(box(f"{T('login_ok')} {emoji_T()}",
                [f"**USER** : **{name}**", f"**ID** : **{me.id}**",
                 f"**ROLE** : **MAIN 👑**"], T("tag")))
        else:
            account_clients.append({"client": client, "phone": phone, "user_id": me.id, "name": name})
            _handlers_registered = False
            add_account_handlers(client)
            log(f"✅ sub account ready: {phone}")
            await event.respond(box(f"{T('login_ok')} {emoji_T()}",
                [f"**USER** : **{name}**", f"**ID** : **{me.id}**",
                 f"**UNITS** : **{len(account_clients)}**"], T("tag")))
    except Exception as e:
        log(f"_finish_login: {e}")
        await event.respond(box("❌ FINISH ERROR", [f"**ERR** : **{type(e).__name__}**"], T("error")))

async def cmd_accounts(event):
    lines = []
    for i, a in enumerate(account_clients, start=1):
        mark = "🟢" if (not STATE["active_accounts"] or a["phone"] in STATE["active_accounts"]) else "⚪"
        lines.append(f"{mark} **#{i}** {a['name']} | `{a['phone']}`")
    if MAIN_ACCOUNT:
        lines.append(f"👑 **MAIN** {MAIN_ACCOUNT['name']} | `{MAIN_ACCOUNT['phone']}`")
    if not lines: lines = ["**NO ACCOUNTS**"]
    await event.respond(box("ACCOUNTS LIST", lines, T("tag")))

async def cmd_del_account(event):
    raw = event.pattern_match.group(1).strip()
    phone = normalize_digits(raw)
    global account_clients, MAIN_ACCOUNT
    found = None
    for a in account_clients:
        if a["phone"] == phone: found = a; break
    if MAIN_ACCOUNT and MAIN_ACCOUNT["phone"] == phone:
        found = MAIN_ACCOUNT
    if not found:
        await event.respond(box("❌ NOT FOUND", [f"**PHONE** : **{phone}**"], T("error")))
        return
    try: await found["client"].disconnect()
    except Exception: pass
    if MAIN_ACCOUNT and MAIN_ACCOUNT["phone"] == phone:
        MAIN_ACCOUNT = None
        STATE["main_phone"] = None; save_state()
    else:
        account_clients = [a for a in account_clients if a["phone"] != phone]
    ACCOUNTS[:] = [a for a in ACCOUNTS if a["phone"] != phone]
    save_accounts()
    try:
        path = os.path.join(SESSIONS_DIR, f"user_{phone.replace('+','')}.session")
        if os.path.exists(path): os.remove(path)
    except Exception: pass
    await event.respond(box("ACCOUNT REMOVED", [f"**PHONE** : **{phone}**"], T("tag")))

async def cmd_set_main(event):
    raw = event.pattern_match.group(1).strip()
    if raw.startswith("@"):
        try:
            ent = await main_client.get_entity(raw)
            STATE["main_id"] = ent.id
        except Exception:
            await event.respond(box("❌ NOT FOUND", [f"**USER** : **{raw}**"], T("error")))
            return
    else:
        try: STATE["main_id"] = int(normalize_digits(raw))
        except ValueError:
            await event.respond(box("❌ INVALID ID", [f"**ID** : **{raw}**"], T("error")))
            return
    save_state()
    await event.respond(box("MAIN SET", [f"**ID** : **{STATE['main_id']}**"], T("tag")))

async def cmd_set_main_phone(event):
    raw = event.pattern_match.group(1).strip()
    phone = normalize_digits(raw)
    STATE["main_phone"] = phone; save_state()
    await event.respond(box("MAIN PHONE SET", [f"**PHONE** : **{phone}**"], T("tag")))

# ═══════════════════════════════════════════════════════════
# 💬 AUTOGIF
# ═══════════════════════════════════════════════════════════
async def cmd_autogif(event):
    if not await is_authorized(event): return
    raw = event.pattern_match.group(1).strip()
    if raw.lower() == "off":
        autogif_targets.clear(); save_autogif()
        await send_each_account_reply(event, box("AUTOGIF OFF", ["**DISABLED**"], T("tag")), only_first=True)
        await edit_main_only(event)
        return
    try: uid = int(normalize_digits(raw))
    except ValueError:
        await send_each_account_reply(event, box("❌ INVALID ID", [f"**ID** : **{raw}**"], T("error")), only_first=True)
        return
    autogif_targets[str(uid)] = {"enabled": True}
    save_autogif()
    await send_each_account_reply(event, box("AUTOGIF ON", [f"**USER** : **{uid}**"], T("tag")), only_first=True)
    await edit_main_only(event)

async def cmd_set_autogif(event):
    if not await is_authorized(event): return
    if not event.reply_to_msg_id:
        await send_each_account_reply(event, box("❌ REPLY GIF", ["**REPLY TO GIF**"], T("error")), only_first=True)
        return
    replied = await event.get_reply_message()
    if not replied or not (replied.gif or replied.video or replied.document or replied.photo):
        await send_each_account_reply(event, box("❌ NOT MEDIA", ["**BAD FILE**"], T("error")), only_first=True)
        return
    try:
        path = await download_client_for_event(event).download_media(replied, file=GIF_FILE)
        await edit_main_only(event)
        await send_each_account_reply(event, box("AUTOGIF SAVED", [f"**FILE** : `{os.path.basename(path)}`"], T("tag")), only_first=True)
    except Exception as e:
        await send_each_account_reply(event, box("❌ ERROR", [f"**ERR** : **{type(e).__name__}**"], T("error")), only_first=True)

async def cmd_set_autogif_time(event):
    if not await is_authorized(event): return
    sec = float(normalize_digits(event.pattern_match.group(1)))
    STATE["autogif_time"] = sec; save_state()
    await edit_main_only(event)
    await send_each_account_reply(event, box("AUTOGIF TIME", [f"**TIME** : **{sec:g}s**"], T("tag")), only_first=True)

async def cmd_list_autogif(event):
    if not await is_authorized(event): return
    if not autogif_targets:
        await send_each_account_reply(event, box("ℹ️ NO AUTOGIF", ["**EMPTY**"], T("tag")), only_first=True)
        return
    lines = [f"**ID** : `{k}`" for k in autogif_targets.keys()]
    await edit_main_only(event)
    await send_each_account_reply(event, box("AUTOGIF LIST", lines, T("tag")), only_first=True)

async def cmd_del_autogif(event):
    if not await is_authorized(event): return
    raw = event.pattern_match.group(1).strip()
    uid = normalize_digits(raw)
    if str(uid) in autogif_targets:
        autogif_targets.pop(str(uid), None); save_autogif()
    await edit_main_only(event)
    await send_each_account_reply(event, box("AUTOGIF REMOVED", [f"**ID** : **{uid}**"], T("tag")), only_first=True)

async def on_main_pv_message(event):
    if not MAIN_ACCOUNT: return
    if event.out: return
    sender = await event.get_sender()
    if not sender: return
    key = str(sender.id)
    if key not in autogif_targets: return
    if not autogif_targets[key].get("enabled"): return
    if not os.path.exists(GIF_FILE): return
    delay = float(STATE.get("autogif_time", 10.0))
    await asyncio.sleep(delay)
    try:
        await MAIN_ACCOUNT["client"].send_file(event.chat_id, file=GIF_FILE)
    except Exception as e:
        log(f"autogif send: {e}")

# ═══════════════════════════════════════════════════════════
# 🚀 COMMAND HANDLERS
# ═══════════════════════════════════════════════════════════
async def _parse_count(parts):
    if parts and re.fullmatch(r'\d+', normalize_digits(parts[-1] or "")):
        return int(normalize_digits(parts[-1])), parts[:-1]
    return None, parts

async def cmd_start(event):
    if not await is_authorized(event): return
    raw = event.pattern_match.group(1).strip()
    text = raw.split("|")[0].strip()
    seg = text.split()
    count, seg = await _parse_count(seg)
    text = " ".join(seg) if seg else text
    replied = await get_reply_sender(event)
    auto_id = replied.id if replied else None
    accounts = clients_for_command(count)
    if not accounts:
        await send_each_account_reply(event, box("❌ NO UNITS", ["**NO ACTIVE ACCOUNTS**"], T("error")), only_first=True)
        return
    chat_id = event.chat_id
    await edit_main_only(event)
    current_mentions.clear()
    builder = make_text_builder(text, auto_id=auto_id)
    await run_live(accounts, chat_id, builder, STATE["delay"], count=count)

async def cmd_reply(event):
    if not await is_authorized(event): return
    if not event.reply_to_msg_id:
        await send_each_account_reply(event, box("❌ REPLY REQUIRED", ["**REPLY TO MSG**"], T("error")), only_first=True)
        return
    raw = event.pattern_match.group(1).strip()
    seg = raw.split()
    count, seg = await _parse_count(seg)
    text = " ".join(seg) if seg else raw
    replied = await event.get_reply_message()
    accounts = clients_for_command(count)
    if not accounts:
        await send_each_account_reply(event, box("❌ NO UNITS", ["**NO ACTIVE ACCOUNTS**"], T("error")), only_first=True)
        return
    chat_id = event.chat_id
    await edit_main_only(event)
    current_mentions.clear()
    builder = make_text_builder(text)
    await run_live(accounts, chat_id, builder, STATE["reply_delay"], reply_to=replied.id, count=count)

async def cmd_text(event):
    if not await is_authorized(event): return
    raw = event.pattern_match.group(1).strip()
    parts = [p.strip() for p in raw.split("|")]
    text = parts[0]
    chat_id = event.chat_id
    reply_to_id = event.reply_to_msg_id
    seg = text.split()
    count, seg = await _parse_count(seg)
    text = " ".join(seg) if seg else text
    if len(parts) >= 2:
        p1 = parts[1]
        if p1.startswith("http") or p1.startswith("t.me"):
            ent, mid = await resolve_link(download_client_for_event(event), p1)
            if ent is None:
                await send_each_account_reply(event, box("❌ INVALID LINK", ["**BAD LINK**"], T("error")), only_first=True)
                return
            chat_id, reply_to_id = ent.id, mid
    if reply_to_id is None:
        await send_each_account_reply(event, box("❌ REPLY REQUIRED", ["**REPLY OR LINK**"], T("error")), only_first=True)
        return
    accounts = clients_for_command(count)
    if not accounts:
        await send_each_account_reply(event, box("❌ NO UNITS", ["**NO ACTIVE ACCOUNTS**"], T("error")), only_first=True)
        return
    await edit_main_only(event)
    builder = make_text_builder(text)
    await run_live(accounts, chat_id, builder, STATE["text_delay"], reply_to=reply_to_id, count=count)

async def cmd_gif(event):
    if not await is_authorized(event): return
    if not os.path.exists(GIF_FILE):
        await send_each_account_reply(event, box("❌ NO GIF", ["**NO GIF SAVED**"], T("error")), only_first=True)
        return
    raw = (event.pattern_match.group(1) or "").strip()
    seg = raw.split()
    count, seg = await _parse_count(seg)
    link = " ".join(seg) if seg else ""
    chat_id = event.chat_id
    reply_to_id = event.reply_to_msg_id
    if link:
        ent, mid = await resolve_link(download_client_for_event(event), link)
        if ent is None:
            await send_each_account_reply(event, box("❌ INVALID LINK", ["**BAD LINK**"], T("error")), only_first=True)
            return
        chat_id, reply_to_id = ent.id, mid
    accounts = clients_for_command(count)
    if not accounts:
        await send_each_account_reply(event, box("❌ NO UNITS", ["**NO ACTIVE ACCOUNTS**"], T("error")), only_first=True)
        return
    await edit_main_only(event)
    await run_live(accounts, chat_id, None, STATE["gif_delay"], reply_to=reply_to_id, file_path=GIF_FILE, count=count)

async def cmd_stop(event):
    if not await is_authorized(event): return
    if STATE["cancel_event"]: STATE["cancel_event"].set()
    current_mentions.clear()
    autoreact_targets.clear(); save_autoreact()
    STATE["autoreact_enabled"] = False; save_state()
    await send_each_account_reply(event, box(T("stop"), ["**STATUS** : **STOPPED**"], T("tag")))

async def cmd_status(event):
    if not await is_authorized(event): return
    txt = status_box()
    await send_each_account_reply(event, txt)
    await edit_main_only(event)

async def cmd_add_mention(event):
    if not await is_authorized(event): return
    sender = await get_reply_sender(event)
    if not sender:
        await send_each_account_reply(event, box("❌ REPLY REQUIRED", ["**REPLY TO USER**"], T("error")), only_first=True)
        return
    if sender.id not in current_mentions: current_mentions.append(sender.id)
    await edit_main_only(event)
    await send_each_account_reply(event, box("MENTION ADDED", [f"**TOTAL** : **{len(current_mentions)}**"], T("tag")))

async def cmd_remove_mention(event):
    if not await is_authorized(event): return
    sender = await get_reply_sender(event)
    if not sender:
        await send_each_account_reply(event, box("❌ REPLY REQUIRED", ["**REPLY TO USER**"], T("error")), only_first=True)
        return
    if sender.id in current_mentions: current_mentions.remove(sender.id)
    await edit_main_only(event)
    await send_each_account_reply(event, box("MENTION REMOVED", [f"**TOTAL** : **{len(current_mentions)}**"], T("tag")))

async def cmd_id(event):
    if not await is_authorized(event): return
    replied = await get_reply_sender(event)
    if replied:
        uname = f"@{replied.username}" if replied.username else "-"
        await send_each_account_reply(event, box("USER ID", [f"**ID** : `{replied.id}`", f"**NAME** : {replied.first_name or '-'}", f"**USERNAME** : {uname}"], T("tag")))
        await edit_main_only(event)
        return
    chat = await event.get_chat()
    lines = [f"**CHAT ID** : `{chat.id}`", f"**TYPE** : **{type(chat).__name__}**"]
    if hasattr(chat, "title"): lines.append(f"**TITLE** : {chat.title}")
    if getattr(chat, "username", None): lines.append(f"**USERNAME** : @{chat.username}")
    await send_each_account_reply(event, box("CHAT ID", lines, T("tag")))
    await edit_main_only(event)

async def cmd_stats(event):
    if not await is_authorized(event): return
    chat = await event.get_chat()
    if not isinstance(chat, (Channel, Chat)):
        await send_each_account_reply(event, box("❌ NOT GROUP", ["**RUN IN GROUP**"], T("error")), only_first=True)
        return
    try:
        count = await download_client_for_event(event).get_participants(chat.id, limit=0)
        n = getattr(count, "total", "?")
    except Exception: n = "?"
    await edit_main_only(event)
    await send_each_account_reply(event, box("GROUP STATS",
        [f"**CHAT ID** : `{chat.id}`", f"**TITLE** : {getattr(chat,'title','?')}",
         f"**MEMBERS** : **{n}**", f"**TYPE** : **{type(chat).__name__}**"], T("tag")))

async def cmd_time(event):
    if not await is_authorized(event): return
    sec = float(normalize_digits(event.pattern_match.group(1)))
    if sec < 0.5:
        await send_each_account_reply(event, box("❌ MIN 0.5s", ["**TOO SMALL**"], T("error")), only_first=True)
        return
    STATE["delay"] = sec; save_state()
    await edit_main_only(event)
    await send_each_account_reply(event, box(T("time"), [f"**DELAY** : **{sec:g}s**"], T("tag")))

async def cmd_time_type(event):
    if not await is_authorized(event): return
    raw = event.pattern_match.group(1).strip()
    parts = raw.split()
    if len(parts) < 2:
        await send_each_account_reply(event, box("❌ FORMAT", ["**/time text 30**"], T("error")), only_first=True)
        return
    kind = parts[0].lower()
    try: sec = float(normalize_digits(parts[1]))
    except ValueError:
        await send_each_account_reply(event, box("❌ BAD NUMBER", ["**INVALID SEC**"], T("error")), only_first=True)
        return
    key = {"text":"text_delay","gif":"gif_delay","reply":"reply_delay",
           "mention":"mention_delay","react":"react_delay","banner":"banner_delay"}.get(kind)
    if not key:
        await send_each_account_reply(event, box("❌ UNKNOWN", [f"**TYPE** : **{kind}**"], T("error")), only_first=True)
        return
    STATE[key] = sec; save_state()
    await edit_main_only(event)
    await send_each_account_reply(event, box(T("time"),
        [f"**TYPE** : **{kind.upper()}**", f"**DELAY** : **{sec:g}s**"], T("tag")))

async def cmd_parallel(event):
    if not await is_authorized(event): return
    STATE["mode"] = "parallel"; save_state()
    await edit_main_only(event)
    await send_each_account_reply(event, box(T("mode"), ["**MODE** : **PARALLEL**"], T("tag")))

async def cmd_sequential(event):
    if not await is_authorized(event): return
    STATE["mode"] = "sequential"; save_state()
    await edit_main_only(event)
    await send_each_account_reply(event, box(T("mode"), ["**MODE** : **SEQUENTIAL**"], T("tag")))

async def cmd_profile_delay(event):
    if not await is_authorized(event): return
    sec = float(normalize_digits(event.pattern_match.group(1)))
    STATE["profile_delay"] = sec; save_state()
    await edit_main_only(event)
    await send_each_account_reply(event, box(T("time"), [f"**PROFILE DELAY** : **{sec:g}s**"], T("tag")))

async def cmd_set_gif(event):
    if not await is_authorized(event): return
    if not event.reply_to_msg_id:
        await send_each_account_reply(event, box("❌ REPLY GIF", ["**REPLY TO GIF**"], T("error")), only_first=True)
        return
    replied = await event.get_reply_message()
    if not replied or not (replied.gif or replied.video or replied.document):
        await send_each_account_reply(event, box("❌ NOT GIF", ["**BAD FILE**"], T("error")), only_first=True)
        return
    try:
        path = await download_client_for_event(event).download_media(replied, file=GIF_FILE)
        await edit_main_only(event)
        await send_each_account_reply(event, box("GIF SAVED", [f"**FILE** : `{os.path.basename(path)}`"], T("tag")))
    except Exception as e:
        await send_each_account_reply(event, box("❌ ERROR", [f"**ERR** : **{type(e).__name__}**"], T("error")), only_first=True)

async def cmd_del_gif(event):
    if not await is_authorized(event): return
    try:
        if os.path.exists(GIF_FILE): os.remove(GIF_FILE)
        await edit_main_only(event)
        await send_each_account_reply(event, box("GIF REMOVED", ["**DONE**"], T("tag")))
    except Exception as e:
        await send_each_account_reply(event, box("❌ ERROR", [f"**ERR** : **{type(e).__name__}**"], T("error")), only_first=True)

# ═══════════════════════════════════════════════════════════
# 🔧 PROFILE OPS
# ═══════════════════════════════════════════════════════════
async def run_on_accounts(op, *args, delay=None):
    STATE["cancel_event"] = asyncio.Event()
    STATE["running"] = True
    d = delay if delay is not None else STATE["profile_delay"]
    accounts = active_clients()
    try:
        for i, a in enumerate(accounts, start=1):
            if STATE["cancel_event"].is_set(): break
            try:
                await op(a["client"], *args)
                log(f"✅ {a['phone']} ({i}/{len(accounts)})")
            except FloodWaitError as e:
                log(f"⏳ {a['phone']}: {e.seconds}s")
            except Exception as e:
                log(f"❌ {a['phone']}: {type(e).__name__}: {e}")
            if i < len(accounts) and await interruptible_sleep(d): break
    finally:
        STATE["running"] = False

async def _op_set_name(c, first, last=""):
    await c(UpdateProfileRequest(first_name=first, last_name=last or ""))
async def _op_set_bio(c, text):
    await c(UpdateProfileRequest(about=text))
async def _op_set_photo(c, path):
    try:
        with open(path, "rb") as f:
            up = await c.upload_file(f)
        await c(UploadProfilePhotoRequest(file=up))
    except Exception as e:
        log(f"photo {type(e).__name__}: {e}")
        raise
async def _op_set_username(c, uname):
    try: await c(UpdateProfileRequest(username=uname))
    except UsernameNotModifiedError: pass

async def cmd_set_name(event):
    if not await is_authorized(event): return
    raw = event.pattern_match.group(1).strip()
    first, last = raw, ""
    if "|" in raw:
        a, b = raw.split("|", 1); first, last = a.strip(), b.strip()
    await edit_main_only(event)
    await run_on_accounts(_op_set_name, first, last)
    await send_each_account_reply(event, box(T("name_t"), [f"**NAME** : **{first} {last}**"], T("tag")))

async def cmd_bio(event):
    if not await is_authorized(event): return
    text = event.pattern_match.group(1).strip()
    await edit_main_only(event)
    await run_on_accounts(_op_set_bio, text)
    await send_each_account_reply(event, box(T("bio"), [f"**BIO** : **{text}**"], T("tag")))

async def cmd_photo(event):
    if not await is_authorized(event): return
    if not event.reply_to_msg_id:
        await send_each_account_reply(event, box("❌ REPLY PHOTO", ["**REPLY TO PHOTO**"], T("error")), only_first=True)
        return
    replied = await event.get_reply_message()
    if not replied or not replied.photo:
        await send_each_account_reply(event, box("❌ NOT PHOTO", ["**BAD FILE**"], T("error")), only_first=True)
        return
    accounts = active_clients()
    if not accounts:
        await send_each_account_reply(event, box("❌ NO UNITS", ["**NO ACTIVE ACCOUNTS**"], T("error")), only_first=True)
        return

    await edit_main_only(event)
    tmp = "__tmp_photo.jpg"
    try:
        path = await event.client.download_media(replied, file=tmp)
        if not path:
            raise Exception("download failed")
    except Exception as e:
        log(f"photo dl: {type(e).__name__}: {e}")
        await send_each_account_reply(event, box("❌ DL ERROR", [f"**ERR** : **{type(e).__name__}**"], T("error")), only_first=True)
        return

    await run_on_accounts(_op_set_photo, path)
    try: os.remove(path)
    except Exception: pass
    await send_each_account_reply(event, box(T("photo"), ["**STATUS** : **UPDATED**"], T("tag")))

async def cmd_username(event):
    if not await is_authorized(event): return
    base = event.pattern_match.group(1).strip()
    await edit_main_only(event)
    STATE["cancel_event"] = asyncio.Event()
    STATE["running"] = True
    accs = active_clients()
    try:
        for i, a in enumerate(accs, start=1):
            if STATE["cancel_event"].is_set(): break
            try:
                await _op_set_username(a["client"], f"{base}{i}")
                log(f"✅ {a['phone']} → @{base}{i}")
            except Exception as e:
                log(f"❌ {a['phone']}: {type(e).__name__}")
            if i < len(accs) and await interruptible_sleep(STATE["profile_delay"]): break
    finally:
        STATE["running"] = False
    await send_each_account_reply(event, box(T("username"), [f"**USERNAME** : **@{base}1..N**"], T("tag")))

# ═══════════════════════════════════════════════════════════
# 🚪 JOIN / LEAVE
# ═══════════════════════════════════════════════════════════
async def _op_join_hash(c, h):
    try: await c(ImportChatInviteRequest(h))
    except (UserAlreadyParticipantError, InviteRequestSentError): pass

async def _op_join_public(c, u):
    try: await c(JoinChannelRequest(u))
    except UserAlreadyParticipantError: pass

async def _op_leave(c, chat_id):
    try:
        ent = await c.get_entity(chat_id)
        if isinstance(ent, Channel): await c(LeaveChannelRequest(ent))
        elif isinstance(ent, Chat):
            me = await c.get_me()
            await c(DeleteChatUserRequest(ent.id, me.id))
    except ChannelPrivateError: pass

async def cmd_join(event):
    if not await is_authorized(event): return
    arg = event.pattern_match.group(1) if event.pattern_match else None
    if arg:
        parsed = parse_invite(arg)
        if not parsed:
            await send_each_account_reply(event, box("❌ INVALID LINK", ["**BAD LINK**"], T("error")), only_first=True)
            return
        kind, val = parsed
        await edit_main_only(event)
        op = _op_join_hash if kind == "hash" else _op_join_public
        await run_on_accounts(op, val, delay=STATE["leave_delay"])
        await send_each_account_reply(event, box(T("join"), [f"**GROUP** : **{val}**"], T("tag")))
        return
    chat = await event.get_chat()
    if not isinstance(chat, (Channel, Chat)):
        await send_each_account_reply(event, box("❌ NOT GROUP", ["**RUN IN GROUP**"], T("error")), only_first=True)
        return
    if getattr(chat, "username", None):
        await edit_main_only(event)
        await run_on_accounts(_op_join_public, chat.username, delay=STATE["leave_delay"])
    else:
        try:
            r = await download_client_for_event(event)(ExportChatInviteRequest(chat))
            h = r.link.split("/")[-1].lstrip("+")
        except ChatAdminRequiredError:
            await send_each_account_reply(event, box("❌ NO ADMIN", ["**NEED LINK**"], T("error")), only_first=True)
            return
        await edit_main_only(event)
        await run_on_accounts(_op_join_hash, h, delay=STATE["leave_delay"])
    await send_each_account_reply(event, box(T("join"), ["**STATUS** : **JOINED**"], T("tag")))

async def cmd_leave(event):
    if not await is_authorized(event): return
    chat = await event.get_chat()
    if not isinstance(chat, (Channel, Chat)):
        await send_each_account_reply(event, box("❌ NOT GROUP", ["**RUN IN GROUP**"], T("error")), only_first=True)
        return
    await edit_main_only(event)
    await run_on_accounts(_op_leave, event.chat_id, delay=STATE["leave_delay"])
    await send_each_account_reply(event, box(T("leave"), ["**STATUS** : **LEFT**"], T("tag")))

# ═══════════════════════════════════════════════════════════
# 👑 ADMIN
# ═══════════════════════════════════════════════════════════
async def cmd_add_admin(event):
    if not await is_authorized(event): return
    sender = await get_reply_sender(event)
    if not sender:
        await send_each_account_reply(event, box("❌ REPLY REQUIRED", ["**REPLY TO USER**"], T("error")), only_first=True)
        return
    if sender.id == STATE.get("main_id"):
        await send_each_account_reply(event, box("ℹ️ MAIN", ["**ALREADY MAIN**"], T("tag")))
        return
    if sender.id in authorized_admins:
        await send_each_account_reply(event, box("ℹ️ ADMIN", ["**ALREADY ADMIN**"], T("tag")))
        return
    authorized_admins.add(sender.id); save_admins()
    await edit_main_only(event)
    await send_each_account_reply(event, box(T("admin"), [f"**USER** : **{sender.first_name or sender.id}**"], T("tag")))

async def cmd_del_admin(event):
    if not await is_authorized(event): return
    sender = await get_reply_sender(event)
    if not sender:
        await send_each_account_reply(event, box("❌ REPLY REQUIRED", ["**REPLY TO USER**"], T("error")), only_first=True)
        return
    if sender.id not in authorized_admins:
        await send_each_account_reply(event, box("ℹ️ NOT ADMIN", ["**NOT ADMIN**"], T("tag")))
        return
    authorized_admins.discard(sender.id); save_admins()
    await edit_main_only(event)
    await send_each_account_reply(event, box("ADMIN REMOVED", [f"**USER** : **{sender.first_name or sender.id}**"], T("tag")))

async def cmd_clear_admins(event):
    if not await is_authorized(event): return
    count = len(authorized_admins)
    authorized_admins.clear(); save_admins()
    await edit_main_only(event)
    await send_each_account_reply(event, box("ADMINS CLEARED", [f"**REMOVED** : **{count}**"], T("tag")))

async def cmd_list_admins(event):
    if not await is_authorized(event): return
    if not authorized_admins:
        await send_each_account_reply(event, box("ℹ️ NO ADMINS", ["**EMPTY**"], T("tag")))
        return
    lines = [f"**ID** : `{uid}`" for uid in authorized_admins]
    await edit_main_only(event)
    await send_each_account_reply(event, box("ADMINS", lines, T("tag")))

# ═══════════════════════════════════════════════════════════
# 🎲 RANDOM / ACTIVE
# ═══════════════════════════════════════════════════════════
async def cmd_random(event):
    if not await is_authorized(event): return
    raw = event.pattern_match.group(1).strip()
    try: n = int(normalize_digits(raw))
    except ValueError:
        if raw.lower() == "all":
            STATE["active_accounts"] = []; save_state()
            await edit_main_only(event)
            await send_each_account_reply(event, box(T("random"), ["**SELECTED** : **ALL**"], T("tag")))
            return
        await send_each_account_reply(event, box("❌ BAD NUMBER", ["**INVALID**"], T("error")), only_first=True)
        return
    pool = [a["phone"] for a in account_clients]
    if n <= 0:
        STATE["active_accounts"] = ["__none__"]; save_state()
        await edit_main_only(event)
        await send_each_account_reply(event, box(T("random"), ["**SELECTED** : **0**"], T("tag")))
        return
    if n >= len(pool):
        STATE["active_accounts"] = []; save_state()
        await edit_main_only(event)
        await send_each_account_reply(event, box(T("random"), [f"**SELECTED** : **ALL ({len(pool)})**"], T("tag")))
        return
    chosen = random.sample(pool, n)
    STATE["active_accounts"] = chosen; save_state()
    await edit_main_only(event)
    await send_each_account_reply(event, box(T("random"), [f"**SELECTED** : **{n}**", f"**UNITS** : **{len(chosen)}**"], T("tag")))

async def cmd_active(event):
    if not await is_authorized(event): return
    raw = event.pattern_match.group(1).strip().lower()
    if raw == "all":
        STATE["active_accounts"] = []; save_state()
        await edit_main_only(event)
        await send_each_account_reply(event, box(T("active"), ["**ACTIVE** : **ALL**"], T("tag")))
        return
    if raw == "none":
        STATE["active_accounts"] = ["__none__"]; save_state()
        await edit_main_only(event)
        await send_each_account_reply(event, box(T("active"), ["**ACTIVE** : **NONE**"], T("tag")))
        return
    parts = [p.strip() for p in raw.replace("،", ",").split(",")]
    phones = []
    for p in parts:
        try:
            i = int(normalize_digits(p)) - 1
            if 0 <= i < len(account_clients): phones.append(account_clients[i]["phone"])
        except ValueError:
            if p in [a["phone"] for a in account_clients]: phones.append(p)
    STATE["active_accounts"] = phones; save_state()
    await edit_main_only(event)
    await send_each_account_reply(event, box(T("active"), [f"**ACTIVE** : **{len(phones)}**"], T("tag")))

# ═══════════════════════════════════════════════════════════
# 🎨 REACT / BANNER / FORWARD / REPORT
# ═══════════════════════════════════════════════════════════
async def cmd_react(event):
    if not await is_authorized(event): return
    raw = event.pattern_match.group(1).strip()
    seg = raw.split()
    count, seg = await _parse_count(seg)
    emoji = " ".join(seg) if seg else "👍"
    reply_to = event.reply_to_msg_id
    if not reply_to:
        await send_each_account_reply(event, box("❌ REPLY REQUIRED", ["**REPLY TO MSG**"], T("error")), only_first=True)
        return
    accounts = clients_for_command(count)
    if not accounts:
        await send_each_account_reply(event, box("❌ NO UNITS", ["**NO ACTIVE ACCOUNTS**"], T("error")), only_first=True)
        return
    await edit_main_only(event)
    for a in accounts:
        try:
            await a["client"](SendReactionRequest(
                peer=event.chat_id, msg_id=reply_to,
                reaction=[ReactionEmoji(emoticon=emoji)]
            ))
        except Exception as e:
            log(f"react {a['phone']}: {e}")
    await send_each_account_reply(event, box(T("react"), [f"**EMOJI** : **{emoji}**"], T("tag")))

async def cmd_autoreact(event):
    if not await is_authorized(event): return
    raw = event.pattern_match.group(1).strip() if event.pattern_match else ""
    if raw.lower() == "off":
        autoreact_targets.clear(); save_autoreact()
        STATE["autoreact_enabled"] = False; save_state()
        await send_each_account_reply(event, box("AUTOREACT OFF", ["**DISABLED**"], T("tag")), only_first=True)
        await edit_main_only(event)
        return
    target = None
    if raw:
        if raw.startswith("@"):
            target = raw.lstrip("@")
        else:
            try: target = str(int(normalize_digits(raw)))
            except ValueError: target = raw
    else:
        sender = await get_reply_sender(event)
        if not sender:
            await send_each_account_reply(event, box("❌ REPLY OR ID", ["**REPLY OR @user**"], T("error")), only_first=True)
            return
        target = str(sender.id)
    autoreact_targets[target] = {"enabled": True}
    STATE["autoreact_enabled"] = True
    save_autoreact(); save_state()
    await edit_main_only(event)
    await send_each_account_reply(event, box(T("react"), [f"**TARGET** : **{target}**", "**STOP → /stop**"], T("tag")))

async def cmd_set_banner(event):
    if not await is_authorized(event): return
    if not event.reply_to_msg_id:
        await send_each_account_reply(event, box("❌ REPLY BANNER", ["**REPLY TO BANNER**"], T("error")), only_first=True)
        return
    replied = await event.get_reply_message()
    if not replied or not (replied.photo or replied.video or replied.gif or replied.document):
        await send_each_account_reply(event, box("❌ NOT MEDIA", ["**BAD FILE**"], T("error")), only_first=True)
        return

    accounts = active_clients()
    if not accounts:
        await send_each_account_reply(event, box("❌ NO UNITS", ["**NO ACTIVE ACCOUNTS**"], T("error")), only_first=True)
        return

    STATE["banner_src"] = replied.id
    STATE["banner_chat"] = event.chat_id
    caption = replied.message or ""
    with open(BANNER_CAP_FILE, "w", encoding="utf-8") as f:
        f.write(caption)
    save_state()

    await edit_main_only(event)
    lines = [f"**MSG ID** : `{replied.id}`"]
    if caption:
        lines.append(f"**CAP** : `{caption[:30]}`")
    await send_each_account_reply(event, box("BANNER SAVED", lines, T("tag")))

async def cmd_banner(event):
    if not await is_authorized(event): return
    if not STATE.get("banner_src"):
        await send_each_account_reply(event, box("❌ NO BANNER", ["**NO BANNER**"], T("error")), only_first=True)
        return

    raw = (event.pattern_match.group(1) or "").strip()
    seg = raw.split(); count, seg = await _parse_count(seg)
    link = " ".join(seg) if seg else ""
    chat_id = event.chat_id
    reply_to_id = event.reply_to_msg_id

    if link:
        ent, mid = await resolve_link(download_client_for_event(event), link)
        if ent is None:
            await send_each_account_reply(event, box("❌ INVALID LINK", ["**BAD LINK**"], T("error")), only_first=True)
            return
        chat_id, reply_to_id = ent.id, mid

    accounts = clients_for_command(count)
    if not accounts:
        await send_each_account_reply(event, box("❌ NO UNITS", ["**NO ACTIVE ACCOUNTS**"], T("error")), only_first=True)
        return

    await edit_main_only(event)

    src_chat = STATE.get("banner_chat") or chat_id
    src_msg = STATE.get("banner_src")

    STATE["cancel_event"] = asyncio.Event()
    STATE["running"] = True
    try:
        while not STATE["cancel_event"].is_set():
            for acc in accounts:
                if STATE["cancel_event"].is_set(): break
                try:
                    await acc["client"].forward_messages(chat_id, src_msg, from_peer=src_chat)
                except Exception as e:
                    log(f"banner {acc['phone']}: {e}")
            if await interruptible_sleep(STATE["banner_delay"]):
                break
    finally:
        STATE["running"] = False

async def cmd_del_banner(event):
    if not await is_authorized(event): return
    try:
        for f in (BANNER_FILE, BANNER_CAP_FILE):
            if os.path.exists(f): os.remove(f)
        STATE["banner_src"] = None; STATE["banner_chat"] = None; save_state()
        await edit_main_only(event)
        await send_each_account_reply(event, box("BANNER REMOVED", ["**DONE**"], T("tag")))
    except Exception as e:
        await send_each_account_reply(event, box("❌ ERROR", [f"**ERR** : **{type(e).__name__}**"], T("error")), only_first=True)

async def cmd_set_status_text(event):
    if not await is_authorized(event): return
    text = event.pattern_match.group(1).strip()
    STATE["status_text"] = text; save_state()
    await edit_main_only(event)
    await send_each_account_reply(event, box("STATUS TEXT SET", [f"**TEXT** : **{text}**"], T("tag")))

async def cmd_forward(event):
    if not await is_authorized(event): return
    if not event.reply_to_msg_id:
        await send_each_account_reply(event, box("❌ REPLY MSG", ["**REPLY TO MSG**"], T("error")), only_first=True)
        return
    raw = event.pattern_match.group(1).strip()
    seg = raw.split(); count, seg = await _parse_count(seg)
    msg = await event.get_reply_message()
    accounts = clients_for_command(count)
    if not accounts:
        await send_each_account_reply(event, box("❌ NO UNITS", ["**NO ACTIVE ACCOUNTS**"], T("error")), only_first=True)
        return
    await edit_main_only(event)
    for a in accounts:
        try:
            await a["client"].forward_messages(event.chat_id, msg.id, from_peer=event.chat_id)
        except Exception as e:
            log(f"forward {a['phone']}: {e}")
    await send_each_account_reply(event, box(T("forward"), ["**STATUS** : **FORWARDED**"], T("tag")))

async def cmd_report(event):
    if not await is_authorized(event): return
    if not event.reply_to_msg_id:
        await send_each_account_reply(event, box("❌ REPLY MSG", ["**REPLY TO MSG**"], T("error")), only_first=True)
        return
    raw = (event.pattern_match.group(1) or "spam").strip().lower()
    reason_map = {
        "spam": InputReportReasonSpam(),
        "porn": InputReportReasonPornography(),
        "violence": InputReportReasonViolence(),
        "abuse": InputReportReasonChildAbuse(),
        "other": InputReportReasonOther(),
    }
    reason = reason_map.get(raw, InputReportReasonSpam())
    replied = await event.get_reply_message()
    accounts = active_clients()
    if not accounts:
        await send_each_account_reply(event, box("❌ NO UNITS", ["**NO ACTIVE ACCOUNTS**"], T("error")), only_first=True)
        return
    await edit_main_only(event)
    ok = 0
    for a in accounts:
        try:
            await a["client"](ReportRequest(
                peer=event.chat_id,
                id=[replied.id],
                reason=reason,
                message="Reported by automated system",
            ))
            ok += 1
        except Exception as e:
            log(f"report {a['phone']}: {type(e).__name__}: {e}")
    await send_each_account_reply(event, box(T("report"),
        [f"**REASON** : **{raw.upper()}**", f"**REPORTS** : **{ok}/{len(accounts)}**"], T("tag")))

# ═══════════════════════════════════════════════════════════
# 🎭 SAGE / THEME / AUTOREPLY
# ═══════════════════════════════════════════════════════════
async def cmd_sage(event):
    if not await is_authorized(event): return
    STATE["sage_mode"] = True; save_state()
    await edit_main_only(event)
    await send_each_account_reply(event, status_box())

async def cmd_normal(event):
    if not await is_authorized(event): return
    STATE["sage_mode"] = False; save_state()
    await edit_main_only(event)
    await send_each_account_reply(event, status_box())

async def cmd_set_theme(event):
    if not await is_authorized(event): return
    raw = event.pattern_match.group(1).strip().lower()
    if raw not in THEMES:
        await send_each_account_reply(event, box("❌ UNKNOWN THEME", [f"**AVAILABLE** : **{', '.join(THEMES.keys())}**"], T("error")), only_first=True)
        return
    STATE["theme"] = raw; save_state()
    await edit_main_only(event)
    await send_each_account_reply(event, box("THEME SET", [f"**THEME** : **{THEMES[raw]['name']}**"], THEMES[raw]["tag"]))

async def cmd_themes(event):
    if not await is_authorized(event): return
    lines = [f"**{k}** → {v['emoji']} {v['name']}" for k, v in THEMES.items()]
    await edit_main_only(event)
    await send_each_account_reply(event, box("THEMES", lines, T("tag")))

async def cmd_set_mention(event):
    if not await is_authorized(event): return
    em = event.pattern_match.group(1).strip()
    STATE["mention_emoji"] = em; save_state()
    await edit_main_only(event)
    await send_each_account_reply(event, box("MENTION EMOJI SET", [f"**EMOJI** : **{em}**"], T("tag")))

async def cmd_autoreply(event):
    if not await is_authorized(event): return
    arg = event.pattern_match.group(1) if event.pattern_match else None
    if arg and arg.strip().lower() == "off":
        autoreply_targets.clear(); save_autoreply()
        await edit_main_only(event)
        await send_each_account_reply(event, box("AUTOREPLY OFF", ["**DISABLED**"], T("tag")))
        return
    target = None
    if arg:
        target = arg.strip().lstrip("@")
        autoreply_targets[target] = {"enabled": True, "texts": autoreply_targets.get(target, {}).get("texts", ["سلام"])}
    else:
        sender = await get_reply_sender(event)
        if not sender:
            await send_each_account_reply(event, box("❌ REPLY OR USERNAME", ["**REPLY OR @user**"], T("error")), only_first=True)
            return
        target = str(sender.id)
        autoreply_targets[target] = {"enabled": True, "texts": autoreply_targets.get(target, {}).get("texts", ["سلام"])}
    save_autoreply()
    await edit_main_only(event)
    await send_each_account_reply(event, box("AUTOREPLY ON", [f"**TARGET** : **{target}**"], T("tag")))

async def cmd_set_autoreply(event):
    if not await is_authorized(event): return
    raw = event.pattern_match.group(1).strip()
    texts = [t.strip() for t in raw.split("|") if t.strip()]
    if not texts:
        await send_each_account_reply(event, box("❌ EMPTY", ["**NO TEXTS**"], T("error")), only_first=True)
        return
    for k in list(autoreply_targets.keys()):
        autoreply_targets[k]["texts"] = texts
    save_autoreply()
    await edit_main_only(event)
    await send_each_account_reply(event, box("AUTOREPLY TEXTS", [f"**COUNT** : **{len(texts)}**"], T("tag")))

async def on_group_message_for_autoreply(event):
    if not autoreply_targets: return
    sender = await event.get_sender()
    if not sender or getattr(sender, "bot", False): return
    key = str(sender.id)
    if key not in autoreply_targets:
        if getattr(sender, "username", None) and sender.username in autoreply_targets:
            key = sender.username
        else: return
    cfg = autoreply_targets.get(key)
    if not cfg or not cfg.get("enabled"): return
    texts = cfg.get("texts") or ["سلام"]
    for a in active_clients():
        try: await a["client"].send_message(event.chat_id, random.choice(texts), reply_to=event.id)
        except Exception as e: log(f"autoreply {a['phone']}: {e}")

async def on_group_message_for_autoreact(event):
    if not STATE.get("autoreact_enabled"): return
    if not autoreact_targets: return
    sender = await event.get_sender()
    if not sender or getattr(sender, "bot", False): return
    key = str(sender.id)
    cfg = autoreact_targets.get(key)
    if not cfg:
        if getattr(sender, "username", None) and sender.username in autoreact_targets:
            cfg = autoreact_targets.get(sender.username)
        if not cfg: return
    if not cfg.get("enabled"): return
    emojis = STATE.get("autoreact_emojis") or ["👍","❤️","🔥","🎉","😍","😎","🤯","😢","👏","💯"]
    for a in active_clients():
        try:
            em = random.choice(emojis)
            await a["client"](SendReactionRequest(
                peer=event.chat_id, msg_id=event.id,
                reaction=[ReactionEmoji(emoticon=em)]
            ))
        except Exception as e:
            log(f"autoreact {a['phone']}: {e}")

# ═══════════════════════════════════════════════════════════
# 📖 HELP
# ═══════════════════════════════════════════════════════════
async def cmd_help(event):
    if not await is_authorized(event): return
    em = emoji_T()
    txt = f"""╔═══════════════════════════╗
║  {em} **SHINOBI GUIDE**       ║
╚═══════════════════════════╝

📂 **بخش‌ها (برای دیدن هر بخش کپی کن):**

╭─ ⚡ **MAIN**
│ `/helpp main` → دستورات اصلی
╰──────────────

╭─ 🎭 **PROFILE**
│ `/helpp profile` → پروفایل
╰──────────────

╭─ ⚙️ **SETTINGS**
│ `/helpp settings` → تنظیمات
╰──────────────

╭─ ✨ **NEW**
│ `/helpp new` → دستورات جدید
╰──────────────

╭─ 👑 **ADMIN**
│ `/helpp admin` → ادمین‌ها
╰──────────────

╭─ 📦 **EXTRA**
│ `/helpp extra` → پیشرفته
╰──────────────

➡️ **مثال:** `/helpp profile`"""
    await send_each_account_reply(event, txt)
    await edit_main_only(event)

async def cmd_helpp_section(event):
    if not await is_authorized(event): return
    raw = event.pattern_match.group(1).strip().lower()
    em = emoji_T()
    if raw == "main":
        txt = f"""╔═══════════════════════════╗
║  {em} **MAIN**              ║
╚═══════════════════════════╝

╭─ ⚡ دستورات اصلی
│ `/start <متن> [تعداد]` → زنده
│ `/reply <متن> [تعداد]` → ریپلای
│ `/gif [لینک] [تعداد]` → گیف
│ `/text <متن>` → متن با ریپلای
│ `/stop` → توقف
│ `/status` → وضعیت
│ `/add` `/remove` → منشن
│ `/id` `/stats` → آیدی/آمار
╰──────────────"""
    elif raw == "profile":
        txt = f"""╔═══════════════════════════╗
║  {em} **PROFILE**           ║
╚═══════════════════════════╝

╭─ 🎭 پروفایل
│ `/set name <اسم> [| <فامیل>]`
│ `/bio <متن>`
│ `/set photo` (ریپلای)
│ `/username <پایه>`
╰──────────────"""
    elif raw == "settings":
        txt = f"""╔═══════════════════════════╗
║  {em} **SETTINGS**          ║
╚═══════════════════════════╝

╭─ ⚙️ تنظیمات
│ `/time <ثانیه>` → تایم اصلی
│ `/parallel` `/sequential` → حالت
│ `/time text|gif|reply <ثانیه>`
│ `/time mention|react|banner <ثانیه>`
│ `/profile delay <ثانیه>`
│ `/set gif` `/del gif`
╰──────────────"""
    elif raw == "new":
        txt = f"""╔═══════════════════════════╗
║  {em} **NEW**               ║
╚═══════════════════════════╝

╭─ ✨ دستورات جدید
│ `/random <تعداد>` → انتخاب تصادفی
│ `/active <شماره‌ها>` → انتخاب دستی
│ `/react <ایموجی> [تعداد]` → ری‌اکشن
│ `/autoreact <@user|آیدی>` → ری‌اکشن مداوم تا /stop
│ `/set banner` → ذخیره بنر (ریپلای)
│ `/banner [لینک] [تعداد]` → فوروارد بنر
│ `/del banner` → حذف بنر
│ `/set status <متن>` → متن وضعیت
│ `/forward <متن> <تعداد>` → فوروارد
│ `/report <spam|porn|abuse|violence>` → گزارش
│ `/autoreply [@user]` → ریپلای خودکار
│ `/set autoreply <متن1|متن2>`
│ `/set mention <ایموجی>` → ایموجی منشن
│ `/sage` → حالت Sage (2x)
│ `/normal` → حالت عادی
│ `/set theme <انیمه>` → تغییر قالب
│ `/themes` → لیست قالب‌ها
╰──────────────"""
    elif raw == "admin":
        txt = f"""╔═══════════════════════════╗
║  {em} **ADMIN**             ║
╚═══════════════════════════╝

╭─ 👑 ادمین‌ها
│ `/admin` → ارتقا (ریپلای)
│ `/del admin` → حذف ادمین (ریپلای)
│ `/clear admins` → پاکسازی همه ادمین‌ها
│ `/list admin` → لیست ادمین‌ها
│ `/join [لینک]` → جوین ساب‌ها
│ `/leave` → خروج ساب‌ها
╰──────────────"""
    elif raw == "extra":
        txt = f"""╔═══════════════════════════╗
║  {em} **EXTRA**             ║
╚═══════════════════════════╝

╭─ 📦 دستورات پیشرفته
│ `/export` → بکاپ
│ `/logs` → لاگ
│ `/cleanup` → پاکسازی
│ `/restart` → ری‌استارت
╰──────────────"""
    else:
        txt = box("❌ UNKNOWN", [f"**SECTION** : **{raw}**", "**USE: main | profile | settings | new | admin | extra**"], T("error"))
    await send_each_account_reply(event, txt)
    await edit_main_only(event)

# ═══════════════════════════════════════════════════════════
# 📦 ADVANCED
# ═══════════════════════════════════════════════════════════
async def cmd_export(event):
    if not await is_authorized(event): return
    await edit_main_only(event)
    try:
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            for f in [STATE_FILE, ADMINS_FILE, ACCOUNTS_FILE, AUTOREPLY_FILE, AUTOGIF_FILE, REACT_FILE]:
                if os.path.exists(f): z.write(f)
            for fn in os.listdir(SESSIONS_DIR):
                z.write(os.path.join(SESSIONS_DIR, fn), f"sessions/{fn}")
        buf.seek(0); buf.name = "backup.zip"
        await main_client.send_file(event.chat_id, buf, caption="BACKUP ZIP")
        await send_each_account_reply(event, box(T("export"), ["**DONE**"], T("tag")))
    except Exception as e:
        await send_each_account_reply(event, box("❌ ERROR", [f"**ERR** : **{type(e).__name__}**"], T("error")), only_first=True)

async def cmd_logs(event):
    if not await is_authorized(event): return
    txt = "\n".join(LOG_LINES[-50:]) or "**NO LOGS**"
    await send_each_account_reply(event, txt[:3500], only_first=True)
    await edit_main_only(event)

async def cmd_restart(event):
    if not await is_authorized(event): return
    await edit_main_only(event)
    await send_each_account_reply(event, box("RESTART", ["**RESTARTING...**"], T("tag")), only_first=True)
    await main_client.disconnect()
    os.execl(sys.executable, sys.executable, *sys.argv)

async def cmd_cleanup(event):
    if not await is_authorized(event): return
    removed = 0
    for fn in os.listdir(SESSIONS_DIR):
        p = os.path.join(SESSIONS_DIR, fn)
        try:
            if os.path.getsize(p) < 10: os.remove(p); removed += 1
        except Exception: pass
    await edit_main_only(event)
    await send_each_account_reply(event, box(T("cleanup"), [f"**REMOVED** : **{removed}**"], T("tag")))

# ═══════════════════════════════════════════════════════════
# 🎯 ACCOUNT HANDLERS
# ═══════════════════════════════════════════════════════════
def add_account_handlers(client):
    global _handlers_registered
    if _handlers_registered:
        return
    _handlers_registered = True

    async def _filter_main(e):
        try:
            if e.is_private: return False
            if not e.text or not e.text.startswith("/"): return False
            sender = await e.get_sender()
            return sender and is_authorized_user(sender.id)
        except Exception:
            return False

    client.add_event_handler(cmd_start, events.NewMessage(pattern=r"^/start\s+([\s\S]+)$", func=_filter_main))
    client.add_event_handler(cmd_reply, events.NewMessage(pattern=r"^/reply\s+([\s\S]+)$", func=_filter_main))
    client.add_event_handler(cmd_text, events.NewMessage(pattern=r"^/text\s+([\s\S]+)$", func=_filter_main))
    client.add_event_handler(cmd_gif, events.NewMessage(pattern=r"^/gif(?:\s+(.+))?$", func=_filter_main))
    client.add_event_handler(cmd_stop, events.NewMessage(pattern=r"^/stop$", func=_filter_main))
    client.add_event_handler(cmd_status, events.NewMessage(pattern=r"^/status$", func=_filter_main))
    client.add_event_handler(cmd_add_mention, events.NewMessage(pattern=r"^/add$", func=_filter_main))
    client.add_event_handler(cmd_remove_mention, events.NewMessage(pattern=r"^/remove$", func=_filter_main))
    client.add_event_handler(cmd_id, events.NewMessage(pattern=r"^/id$", func=_filter_main))
    client.add_event_handler(cmd_stats, events.NewMessage(pattern=r"^/stats$", func=_filter_main))
    client.add_event_handler(cmd_time_type, events.NewMessage(pattern=r"^/time\s+(\w+\s+[\d.]+)$", func=_filter_main))
    client.add_event_handler(cmd_time, events.NewMessage(pattern=r"^/time\s+([\d.]+)$", func=_filter_main))
    client.add_event_handler(cmd_parallel, events.NewMessage(pattern=r"^/parallel$", func=_filter_main))
    client.add_event_handler(cmd_sequential, events.NewMessage(pattern=r"^/sequential$", func=_filter_main))
    client.add_event_handler(cmd_profile_delay, events.NewMessage(pattern=r"^/profile delay\s+([\d.]+)$", func=_filter_main))
    client.add_event_handler(cmd_set_gif, events.NewMessage(pattern=r"^/set gif$", func=_filter_main))
    client.add_event_handler(cmd_del_gif, events.NewMessage(pattern=r"^/del gif$", func=_filter_main))
    client.add_event_handler(cmd_set_name, events.NewMessage(pattern=r"^/set name\s+([\s\S]+)$", func=_filter_main))
    client.add_event_handler(cmd_bio, events.NewMessage(pattern=r"^/bio\s+([\s\S]+)$", func=_filter_main))
    client.add_event_handler(cmd_photo, events.NewMessage(pattern=r"^/set photo$", func=_filter_main))
    client.add_event_handler(cmd_username, events.NewMessage(pattern=r"^/username\s+(\w+)$", func=_filter_main))
    client.add_event_handler(cmd_join, events.NewMessage(pattern=r"^/join(?:\s+(\S+))?$", func=_filter_main))
    client.add_event_handler(cmd_leave, events.NewMessage(pattern=r"^/leave$", func=_filter_main))
    client.add_event_handler(cmd_add_admin, events.NewMessage(pattern=r"^/admin$", func=_filter_main))
    client.add_event_handler(cmd_del_admin, events.NewMessage(pattern=r"^/del admin$", func=_filter_main))
    client.add_event_handler(cmd_clear_admins, events.NewMessage(pattern=r"^/clear admins$", func=_filter_main))
    client.add_event_handler(cmd_list_admins, events.NewMessage(pattern=r"^/list admin$", func=_filter_main))
    client.add_event_handler(cmd_random, events.NewMessage(pattern=r"^/random\s+([\s\S]+)$", func=_filter_main))
    client.add_event_handler(cmd_active, events.NewMessage(pattern=r"^/active\s+([\s\S]+)$", func=_filter_main))
    client.add_event_handler(cmd_react, events.NewMessage(pattern=r"^/react(?:\s+([\s\S]+))?$", func=_filter_main))
    client.add_event_handler(cmd_autoreact, events.NewMessage(pattern=r"^/autoreact(?:\s+([\s\S]+))?$", func=_filter_main))
    client.add_event_handler(cmd_set_banner, events.NewMessage(pattern=r"^/set banner$", func=_filter_main))
    client.add_event_handler(cmd_banner, events.NewMessage(pattern=r"^/banner(?:\s+([\s\S]+))?$", func=_filter_main))
    client.add_event_handler(cmd_del_banner, events.NewMessage(pattern=r"^/del banner$", func=_filter_main))
    client.add_event_handler(cmd_set_status_text, events.NewMessage(pattern=r"^/set status\s+([\s\S]+)$", func=_filter_main))
    client.add_event_handler(cmd_forward, events.NewMessage(pattern=r"^/forward\s+([\s\S]+)$", func=_filter_main))
    client.add_event_handler(cmd_report, events.NewMessage(pattern=r"^/report(?:\s+(\S+))?$", func=_filter_main))
    client.add_event_handler(cmd_sage, events.NewMessage(pattern=r"^/sage$", func=_filter_main))
    client.add_event_handler(cmd_normal, events.NewMessage(pattern=r"^/normal$", func=_filter_main))
    client.add_event_handler(cmd_set_theme, events.NewMessage(pattern=r"^/set theme\s+(\S+)$", func=_filter_main))
    client.add_event_handler(cmd_themes, events.NewMessage(pattern=r"^/themes$", func=_filter_main))
    client.add_event_handler(cmd_set_mention, events.NewMessage(pattern=r"^/set mention\s+(.+)$", func=_filter_main))
    client.add_event_handler(cmd_autoreply, events.NewMessage(pattern=r"^/autoreply(?:\s+([\s\S]+))?$", func=_filter_main))
    client.add_event_handler(cmd_set_autoreply, events.NewMessage(pattern=r"^/set autoreply\s+([\s\S]+)$", func=_filter_main))
    client.add_event_handler(cmd_help, events.NewMessage(pattern=r"^/help$", func=_filter_main))
    client.add_event_handler(cmd_helpp_section, events.NewMessage(pattern=r"^/helpp\s+(main|profile|settings|new|admin|extra)$", func=_filter_main))
    client.add_event_handler(cmd_export, events.NewMessage(pattern=r"^/export$", func=_filter_main))
    client.add_event_handler(cmd_logs, events.NewMessage(pattern=r"^/logs$", func=_filter_main))
    client.add_event_handler(cmd_restart, events.NewMessage(pattern=r"^/restart$", func=_filter_main))
    client.add_event_handler(cmd_cleanup, events.NewMessage(pattern=r"^/cleanup$", func=_filter_main))
    client.add_event_handler(on_group_message_for_autoreply,
        events.NewMessage(func=lambda e: not e.is_private and e.text and not e.text.startswith("/")))
    client.add_event_handler(on_group_message_for_autoreact,
        events.NewMessage(func=lambda e: not e.is_private and e.text and not e.text.startswith("/")))

def add_main_handlers(client):
    client.add_event_handler(on_main_pv_message,
        events.NewMessage(func=lambda e: e.is_private and not e.out and e.text and not e.text.startswith("/")))

# ═══════════════════════════════════════════════════════════
# 🔌 MAIN
# ═══════════════════════════════════════════════════════════
async def load_existing_sessions():
    global account_clients, ACCOUNTS, MAIN_ACCOUNT, _handlers_registered
    _handlers_registered = False
    load_accounts()
    load_autoreact()
    log(f"📂 accounts.json: {len(ACCOUNTS)} entries")
    if not ACCOUNTS:
        log("⚠️ accounts.json empty, scanning sessions/...")
        for fn in os.listdir(SESSIONS_DIR):
            if fn.endswith(".session") and fn.startswith("user_"):
                phone = "+" + fn[5:-8]
                ACCOUNTS.append({"phone": phone, "user_id": None, "name": "?", "session": fn})
        log(f"📂 recovered: {len(ACCOUNTS)} from sessions")
    for a in ACCOUNTS:
        phone = a["phone"]
        path = os.path.join(SESSIONS_DIR, f"user_{phone.replace('+','')}")
        try:
            c = TelegramClient(path, API_ID, API_HASH)
            await c.connect()
            if await c.is_user_authorized():
                me = await c.get_me()
                name = a.get("name") or ((me.first_name or "") + (" " + me.last_name if me.last_name else "")).strip() or str(me.id)
                if STATE.get("main_phone") and phone == STATE["main_phone"]:
                    MAIN_ACCOUNT = {"client": c, "phone": phone, "user_id": me.id, "name": name}
                    add_main_handlers(c)
                    log(f"👑 loaded main: {phone}")
                else:
                    account_clients.append({"client": c, "phone": phone, "user_id": me.id, "name": name})
                    add_account_handlers(c)
                    log(f"✅ loaded sub: {phone} → {name}")
            else:
                await c.disconnect()
                log(f"⚠️ not authorized: {phone}")
        except Exception as e:
            log(f"❌ load {phone}: {type(e).__name__}: {e}")

async def main():
    global main_client
    load_state()
    load_admins()
    load_autoreply()
    load_autogif()
    load_autoreact()
    STATE["cancel_event"] = asyncio.Event()

    main_client = TelegramClient("bot", API_ID, API_HASH)
    await main_client.start(bot_token=BOT_TOKEN)
    me = await main_client.get_me()
    log(f"🤖 Bot started: @{me.username}")

    await load_existing_sessions()
    log(f"📦 Subs loaded: {len(account_clients)} | Main: {'yes' if MAIN_ACCOUNT else 'no'}")

    main_client.add_event_handler(cmd_bot_start, events.NewMessage(pattern=r"^/start$"))
    main_client.add_event_handler(cmd_login, events.NewMessage(pattern=r"^/login$"))
    main_client.add_event_handler(cmd_accounts, events.NewMessage(pattern=r"^/accounts$"))
    main_client.add_event_handler(cmd_del_account, events.NewMessage(pattern=r"^/del account\s+(\S+)$"))
    main_client.add_event_handler(cmd_set_main, events.NewMessage(pattern=r"^/set main\s+(\S+)$"))
    main_client.add_event_handler(cmd_set_main_phone, events.NewMessage(pattern=r"^/set main phone\s+(\S+)$"))
    main_client.add_event_handler(cmd_autogif, events.NewMessage(pattern=r"^/autogif\s+(\S+)$"))
    main_client.add_event_handler(cmd_set_autogif, events.NewMessage(pattern=r"^/set autogif$"))
    main_client.add_event_handler(cmd_set_autogif_time, events.NewMessage(pattern=r"^/set autogif time\s+([\d.]+)$"))
    main_client.add_event_handler(cmd_list_autogif, events.NewMessage(pattern=r"^/list autogif$"))
    main_client.add_event_handler(cmd_del_autogif, events.NewMessage(pattern=r"^/del autogif\s+(\S+)$"))
    main_client.add_event_handler(on_login_phone_btn, events.CallbackQuery(data=b"login_phone"))
    main_client.add_event_handler(on_login_code_btn, events.CallbackQuery(data=b"login_code"))

    async def _private_text_handler(ev):
        if not ev.is_private:
            return
        if ev.text and ev.text.startswith("/"):
            return
        handled = await handle_login_text(ev)
        if handled:
            return

    main_client.add_event_handler(_private_text_handler,
        events.NewMessage(func=lambda e: e.is_private and e.text and not e.text.startswith("/")))

    log("✅ Ready.")
    await main_client.run_until_disconnected()

if __name__ == "__main__":
    asyncio.run(main())