# ==========================================
# IMPERIUM PRO MAX - MULTI-SCHOOL FINAL
# ONE Code = ALL Schools
# Owner: +256 749 800 504
# Setup: 500k | Monthly: 100k | Bulk: 50k
# ==========================================
import os, json, requests
from flask import Flask, request, jsonify
from datetime import datetime

app = Flask(__name__)

WHATSAPP_TOKEN = os.environ.get("WHATSAPP_TOKEN", "YOUR_TOKEN_HERE")
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "imperium123")
OWNER_NUMBER = "256749800504"

# ===== ADD NEW SCHOOL HERE ONLY =====
PHONE_TO_SCHOOL = {
    "123456789": "KH",
    "987654321": "GREEN",
    "555555555": "ST_MARY",
}

SCHOOL_DATA = {
    "KH": {
        "name": "Kihanga High School - KH",
        "location": "Kihanga, Rubaare, Ntungamo. Boda 2,000 from Rubaare Town.",
        "fees": "S.1-S.2: 450,000\nS.3-S.4: 500,000\nS.5-S.6: 600,000",
        "admission_fee": "30,000",
        "momo": "077XXXXXXX",
        "bus": "Bus 6:30am Rubaare, 50,000 per term",
    },
    "GREEN": {
        "name": "Green Hill Primary - GREEN",
        "location": "Kampala, Ntinda. Near Ntinda Market.",
        "fees": "P.1-P.3: 600,000\nP.4-P.7: 700,000",
        "admission_fee": "50,000",
        "momo": "078XXXXXXX",
        "bus": "Bus 6:00am Ntinda, 80,000 per term",
    },
    "ST_MARY": {
        "name": "St Mary School - ST_MARY",
        "location": "Ntungamo Town, Near Market.",
        "fees": "S.1-S.2: 350,000\nS.3-S.4: 400,000",
        "admission_fee": "20,000",
        "momo": "070XXXXXXX",
        "bus": "No bus, Day school only",
    },
}

DEFAULT_SCHOOL = "KH"

# ===== FILES =====
SCHOOLS_FILE = "schools.json"
def load_schools():
    if not os.path.exists(SCHOOLS_FILE):
        with open(SCHOOLS_FILE, "w") as f: json.dump({"KH": True, "GREEN": True, "ST_MARY": True}, f)
    try:
        with open(SCHOOLS_FILE, "r") as f: return json.load(f)
    except: return {"KH": True}

def save_schools(d):
    with open(SCHOOLS_FILE, "w") as f: json.dump(d, f, indent=2)

def is_active(code):
    return load_schools().get(code, True)

def load_json(fname):
    if not os.path.exists(fname): return []
    try:
        with open(fname, "r") as f: return json.load(f)
    except: return []
def save_json(fname, data):
    with open(fname, "w") as f: json.dump(data, f, indent=2)

def send_whatsapp(phone_id, to, message):
    url = f"https://graph.facebook.com/v18.0/{phone_id}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    payload = {"messaging_product": "whatsapp", "to": to, "type": "text", "text": {"body": message}}
    try: requests.post(url, headers=headers, json=payload, timeout=10)
    except Exception as e: print("Send Error:", e)

def get_price_msg():
    return """🏫 *IMPERIUM PRO MAX - For Your School*

We do EVERYTHING. You do ZERO technical work.

✅ WhatsApp Bot 24/7
✅ Fees, Admission, Location, Exams, Appointments
✅ Bulk Message to ALL parents
✅ We Host + Update + Fix

💰 *Price:*
- Setup: *500,000 UGX*
- Monthly: *100,000 UGX*

📢 *Bulk Add-on:*
- 50,000 UGX per send (up to 500 parents)
- OR 150,000 / month = Bot + 2 Bulk
- OR 200,000 / month = Bot + 4 Bulk

⚠️ We do NOT sell code. Service like DSTV.
If you stop paying, service pauses.

📞 Owner: +256 749 800 504
Type *BUY*"""

def get_bulk_price_msg():
    return """📢 *BULK MESSAGE - PRICE LIST*

Send ONE message to ALL parents in 5 minutes. Perfect for fees reminders, meetings, closing day.

💰 *Pay Per Send:*
- Up to 500 parents: *50,000 UGX* per send
- 501 - 1000 parents: *80,000 UGX* per send
- 1000+ parents: *100,000 UGX* per send

🔥 *Best Value - Monthly Packages:*
- *100,000 UGX* = Bot Only, NO Bulk
- *150,000 UGX* = Bot + 2 Bulk / Month ⭐ MOST POPULAR
- *200,000 UGX* = Bot + 4 Bulk / Month

How to order:
1. Send money via MoMo
2. Type: *BULK* + your message
Example: BULK Dear parents, meeting tomorrow 9am

📞 Owner: +256 749 800 504"""

@app.route("/", methods=["GET"])
def home(): return "IMPERIUM MULTI-SCHOOL ONLINE 🟢", 200

@app.route("/health", methods=["GET"])
def health(): return jsonify({"status": "online", "schools": list(SCHOOL_DATA.keys())}), 200

@app.route("/webhook", methods=["GET"])
def verify():
    if request.args.get("hub.mode") == "subscribe" and request.args.get("hub.verify_token") == VERIFY_TOKEN:
        return request.args.get("hub.challenge"), 200
    return "fail", 403

@app.route("/webhook", methods=["POST"])
def webhook():
    try:
        data = request.get_json()
        if not data: return "ok", 200
        entry = data.get("entry", [{}])[0]
        changes = entry.get("changes", [{}])[0]
        value = changes.get("value", {})
        messages = value.get("messages", [])
        if not messages: return "ok", 200

        msg = messages[0]
        sender = msg.get("from", "")
        phone_id = value.get("metadata", {}).get("phone_number_id", "")
        school_code = PHONE_TO_SCHOOL.get(phone_id, DEFAULT_SCHOOL)
        school = SCHOOL_DATA.get(school_code, SCHOOL_DATA[DEFAULT_SCHOOL])

        if msg.get("type") != "text": return "ok", 200
        text = msg.get("text", {}).get("body", "").strip()
        if not text: return "ok", 200

        text_lower = text.lower()
        text_upper = text.strip().upper()

        # ===== OWNER COMMANDS =====
        if OWNER_NUMBER in sender:
            schools = load_schools()
            if text_upper.startswith("OFF "):
                s = text_upper.replace("OFF ", "").strip()
                schools[s] = False; save_schools(schools)
                send_whatsapp(phone_id, sender, f"🔴 {s} OFF PERMANENTLY.")
                return "ok", 200
            if text_upper.startswith("ON "):
                s = text_upper.replace("ON ", "").strip()
                schools[s] = True; save_schools(schools)
                send_whatsapp(phone_id, sender, f"🟢 {s} ON.")
                return "ok", 200
            if text_upper == "STATUS":
                reply = "📊 *IMPERIUM - ALL SCHOOLS*\n\n"
                for s, st in schools.items():
                    reply += f"{s}: {'🟢 ON' if st else '🔴 OFF'}\n"
                reply += "\nMonthly: 100k | Bulk: 50k per send"
                send_whatsapp(phone_id, sender, reply); return "ok", 200
            if text_upper.startswith("ADD "):
                s = text_upper.replace("ADD ", "").strip()
                schools[s] = True; save_schools(schools)
                send_whatsapp(phone_id, sender, f"✅ {s} added and ON. Now add its data in SCHOOL_DATA.")
                return "ok", 200
            if text_upper == "REPORT":
                parents = load_json(f"parents_{school_code}.json")
                send_whatsapp(phone_id, sender, f"📊 *{school['name']}*\nParents: {len(parents)}\nStatus: {'🟢 ON' if is_active(school_code) else '🔴 OFF'}")
                return "ok", 200
            # BULK CONFIRM - Safe Bulk with cost warning
            if text_upper.startswith("BULK CONFIRM "):
                real_msg = text[13:].strip()
                parents = load_json(f"parents_{school_code}.json")
                sent = 0
                for p in parents:
                    send_whatsapp(phone_id, p["number"], f"📢 *{school['name']}*\n\n{real_msg}")
                    sent += 1
                est = sent * 180
                send_whatsapp(phone_id, sender, f"✅ Bulk sent to {sent} parents in {school_code}.\nEst Meta cost: ~{est:,} UGX.\nCharge school 50,000 UGX!")
                return "ok", 200
            if text_upper.startswith("BULK "):
                bulk_msg = text[5:].strip()
                parents = load_json(f"parents_{school_code}.json")
                count = len(parents)
                est_cost = count * 180
                send_whatsapp(phone_id, sender, f"⚠️ *BULK CHECK - {school_code}*\n\nParents: {count}\nMessage: {bulk_msg}\n\nEst Meta cost if Marketing: ~{est_cost:,} UGX\nCharge school: 50,000 UGX\n\nIf OK, type:\nBULK CONFIRM {bulk_msg}")
                return "ok", 200

        # ===== KILL SWITCH =====
        if not is_active(school_code):
            send_whatsapp(phone_id, sender, "⚠️ *IMPERIUM Service Paused*\n\nMonthly payment (100,000 UGX) pending.\nContact School Admin to renew.\nOwner: +256 749 800 504")
            return "ok", 200

        # ===== NORMAL BOT =====
        reply = ""
        if text_lower in ["hi", "hello", "hey", "good morning", "good evening"]:
            reply = f"""👋 Welcome to *{school['name']}*!

I am IMPERIUM Bot, 24/7.

Type:
1️⃣ Fees
2️⃣ Admission
3️⃣ Location
4️⃣ Exams
5️⃣ Appointment
6️⃣ Buy IMPERIUM
📢 Bulk Price"""

        elif text_lower == "1" or "fee" in text_lower or "feez" in text_lower:
            reply = f"💰 *FEES - {school['name']}*\n\n{school['fees']}\n\nPay via MoMo: {school['momo']}"

        elif text_lower == "2" or "admission" in text_lower or "join" in text_lower:
            reply = f"📝 *ADMISSION - {school['name']}*\n\nAdmission Fee: {school['admission_fee']} UGX\nRequirements: Report Card + Birth Cert + 2 Photos\nCome Mon-Fri 8am-4pm\nOr type *APPOINTMENT*"

        elif text_lower == "3" or "location" in text_lower or "where" in text_lower:
            reply = f"📍 *LOCATION - {school['name']}*\n\n{school['location']}"

        elif text_lower == "4" or "exam" in text_lower:
            reply = f"📚 *EXAMS - {school['name']}*\n\nS.4 Exams start Monday 8am\nCheck school notice board for full timetable."

        elif text_lower == "5" or "appointment" in text_lower or "meet" in text_lower:
            if "," in text:
                appts = load_json(f"appointments_{school_code}.json")
                appts.append({"from": sender, "text": text, "time": datetime.now().isoformat()})
                save_json(f"appointments_{school_code}.json", appts)
                reply = "✅ Appointment saved! We will confirm."
            else:
                reply = "📅 *BOOK APPOINTMENT*\n\nReply: Name + Child Name + Day\nExample: John, Mary S.2, Friday"

        elif text_lower == "6" or "buy" in text_lower or "price" in text_lower or "cost" in text_lower:
            reply = get_price_msg()

        elif "bulk" in text_lower or "broadcast" in text_lower:
            # If parent/school asks bulk, show price - don't send
            if "price" in text_lower or text_lower.strip() == "bulk":
                reply = get_bulk_price_msg()
            else:
                reply = """📢 *Want BULK to all parents?*

Price: *50,000 UGX* per send (up to 500 parents)

To order:
1. Pay via MoMo
2. Tell Owner: +256 749 800 504
3. Owner sends in 5 mins.

Type *BULK PRICE* for full list."""

        elif "bus" in text_lower:
            reply = f"🚌 *BUS - {school['name']}*\n\n{school['bus']}"

        else:
            parents = load_json(f"parents_{school_code}.json")
            if not any(p["number"] == sender for p in parents):
                parents.append({"number": sender, "name": "Auto"}); save_json(f"parents_{school_code}.json", parents)
            reply = f"Sorry, I didn't understand 😅\n\nType:\n1️⃣ Fees\n2️⃣ Admission\n3️⃣ Location\n4️⃣ Exams\n5️⃣ Appointment\n📢 Bulk Price"

        send_whatsapp(phone_id, sender, reply)
        return "ok", 200
    except Exception as e:
        print("Error:", e)
        return "ok", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
