import requests, time, threading, os
from datetime import datetime, timezone
from flask import Flask

# ==========================================
# HỆ THỐNG GIÁM SÁT BY HUUTOANLOVEKHANHLINH
# ==========================================
WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK")
MY_DISCORD_ID = "1476851246630699129" 

TARGETS = {
    "4256847258": {"name": "Sara/Thy", "color": 16738740}, # Hồng
    "7475107931": {"name": "nhinrb", "color": 3447003},   # Xanh Dương
    "3606074031": {"name": "Lam", "color": 15105570}      # Cam
}

user_status = {uid: {"state": 0, "start_time": time.time(), "processing": False} for uid in TARGETS}

def get_avatar(user_id):
    """Lấy ảnh khuôn mặt Roblox chuẩn xác nhất"""
    try:
        res = requests.get(f"https://thumbnails.roblox.com/v1/users/avatar-headshot?userIds={user_id}&size=150x150&format=Png&isCircular=false", timeout=5).json()
        return res['data']['imageUrl']
    except: return "https://i.imgur.com/vHqY7bE.png"

def format_hms(seconds):
    """Định dạng thời gian chơi chuyên nghiệp"""
    h, m, s = int(seconds // 3600), int((seconds % 3600) // 60), int(seconds % 60)
    return f"{h}h {m}m {s}s" if h > 0 else f"{m}m {s}s"

def send_vinh_vip(uid, status_title, desc, color, is_ping=False):
    if not WEBHOOK_URL: return
    cfg = TARGETS[uid]
    content = f"<@{MY_DISCORD_ID}>" if is_ping else ""
    
    # Thiết kế Embed theo chuẩn Aesthetic
    embed = {
        "author": {"name": cfg['name'], "icon_url": get_avatar(uid)},
        "title": f"✨ {status_title}",
        "description": f"**━━━━━━━━━━━━━━━━━━━━━━**\n{desc}\n**━━━━━━━━━━━━━━━━━━━━━━**",
        "color": color,
        "thumbnail": {"url": get_avatar(uid)},
        "footer": {"text": "Monitoring by HuuToanloveKhanhLinh"},
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    try: requests.post(WEBHOOK_URL, json={"content": content, "embeds": [embed]}, timeout=8)
    except: pass

def monitor():
    print("--- SYSTEM AESTHETIC V.3 IS ACTIVE ---")
    time.sleep(5)
    while True:
        try:
            r = requests.post("https://presence.roblox.com/v1/presence/users", json={"userIds":}, timeout=8).json()
            for u in r.get("userPresences",):
                uid, curr = str(u.get("userId")), u.get("userPresenceType")
                old, name = user_status[uid]["state"], TARGETS[uid]["name"]
                
                if curr!= old and not user_status[uid]["processing"]:
                    user_status[uid]["processing"], now = True, time.time()
                    
                    if curr == 2: # IN GAME
                        game = u.get("lastLocation", "Secret Place")
                        link = f"\n> 🔗(https://www.roblox.com/games/{u.get('placeId')})" if u.get('placeId') else ""
                        desc = f"> 🎮 **Status:** Playing\n> 📍 **Place:** `{game}`\n> ⏰ **Started:** <t:{int(now)}:R>{link}"
                        send_vinh_vip(uid, "ĐANG TRONG TRẬN", desc, 5763719, True)
                    
                    elif old == 2: # OUT GAME
                        duration = format_hms(now - user_status[uid]["start_time"])
                        st_now = "Online (Menu)" if curr == 1 else "Offline"
                        desc = f"> 🔙 **Action:** Left Server\n> 📝 **State:** `{st_now}`\n> ⏱️ **Duration:** `{duration}`"
                        send_vinh_vip(uid, "VỪA RỜI GAME", desc, 16705372)
                        
                    elif curr == 1 and old == 0: # ONLINE
                        send_vinh_vip(uid, "TRỰC TUYẾN", f"> 🔓 **Action:** Logged In\n> ⏰ **Time:** <t:{int(now)}:R>", TARGETS[uid]["color"])
                        
                    elif curr == 0: # OFFLINE
                        send_vinh_vip(uid, "NGOẠI TUYẾN", f"> 🌑 **Action:** Disconnected\n> ⏰ **Last seen:** <t:{int(now)}:R>", 15548997)

                    user_status[uid]["state"], user_status[uid]["start_time"], user_status[uid]["processing"] = curr, now, False
        except: pass
        time.sleep(7)

app = Flask('')
@app.route('/')
def h(): return f"System Active - {datetime.now()}"

if __name__ == "__main__":
    threading.Thread(target=monitor, daemon=True).start()
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 10000)))
