import requests, time, datetime, threading
from flask import Flask

# ==========================================
# HỆ THỐNG GIÁM SÁT BY HUUTOANLOVEKHANHLINH
# ==========================================
WEBHOOK_URL = "https://discord.com/api/webhooks/1476834014491967548/NKBuFeoj4_4HFodhrq9YCAopYrl7hDfVq0-HmI2hsMF_SaT3mYBKkSyTsaz5YymFI-0V"
MY_DISCORD_ID = "1476851246630699129" 

# Cấu hình ID, Tên và Màu sắc riêng biệt
TARGETS = {
    "4256847258": {"name": "Sara/Thy", "color": 16738740},    # Màu Hồng
    "7475107931": {"name": "nhinrb", "color": 3447003},      # Màu Xanh Dương
    "3606074031": {"name": "Lam", "color": 15105570}         # Màu Cam
}

user_status = {uid: {"state": 0, "start_time": time.time(), "processing": False} for uid in TARGETS}

# ==========================================
# HÀM TRỢ NĂNG THÔNG MINH
# ==========================================
def format_duration(seconds):
    seconds = int(seconds)
    h, m, s = seconds // 3600, (seconds % 3600) // 60, seconds % 60
    res = ""
    if h > 0: res += f"{h} giờ "
    if m > 0 or h > 0: res += f"{m} phút "
    res += f"{s} giây"
    return res

def get_avatar(user_id):
    try:
        res = requests.get(f"https://thumbnails.roblox.com/v1/users/avatar-headshot?userIds={user_id}&size=150x150&format=Png&isCircular=false", timeout=5).json()
        return res['data'][0]['imageUrl']
    except: return "https://i.imgur.com/vHqY7bE.png"

def send_to_discord(title, desc, color, uid, is_ping=False):
    content = f"<@{MY_DISCORD_ID}> 🔔 **MỤC TIÊU VÀO TRẬN!**" if is_ping else ""
    img_url = get_avatar(uid)
    payload = {
        "content": content,
        "embeds": [{
            "title": title,
            "description": desc,
            "color": color, 
            "thumbnail": {"url": img_url},
            "footer": {"text": f"System by HuuToanloveKhanhLinh | {datetime.datetime.now().strftime('%H:%M')}"},
            "timestamp": datetime.datetime.utcnow().isoformat()
        }]
    }
    try: requests.post(WEBHOOK_URL, json=payload, timeout=8)
    except: pass

# ==========================================
# LOGIC GIÁM SÁT SIÊU TỐC (7 GIÂY)
# ==========================================
def monitor():
    print("--- MONITORING SYSTEM ACTIVE (7S) ---")
    time.sleep(5)
    while True:
        try:
            r = requests.post("https://presence.roblox.com/v1/presence/users", 
                              json={"userIds": [int(k) for k in TARGETS.keys()]}, timeout=8).json()
            
            for u in r.get("userPresences", []):
                uid = str(u.get("userId"))
                curr = u.get("userPresenceType")
                old = user_status[uid]["state"]
                info = TARGETS[uid]
                name = info["name"]
                p_color = info["color"] 
                
                if curr != old and not user_status[uid]["processing"]:
                    user_status[uid]["processing"] = True
                    now = time.time()
                    
                    if curr == 2: # VÀO GAME
                        game = u.get("lastLocation", "Trò chơi ẩn danh")
                        send_to_discord(f"🎮 {name} - VÀO GAME", f"Phát hiện **{name}** đang chơi:\n🕹️ `{game}`", p_color, uid, True)
                    
                    elif old == 2 and curr != 2: # THOÁT GAME
                        time_str = format_duration(now - user_status[uid]["start_time"])
                        msg = f"**{name}** vừa rời game.\n⏱ Thời gian đã chơi: `{time_str}`"
                        send_to_discord(f"🔙 {name} - THOÁT GAME", msg, p_color, uid)
                        
                    elif curr == 1 and old == 0: # ONLINE
                        send_to_discord(f"🟢 {name} - ONLINE", f"**{name}** vừa xuất hiện trên Roblox.", p_color, uid)
                        
                    elif curr == 0: # OFFLINE
                        send_to_discord(f"🌑 {name} - OFFLINE", f"**{name}** đã thoát hẳn hệ thống.", p_color, uid)
                    
                    user_status[uid]["state"], user_status[uid]["start_time"], user_status[uid]["processing"] = curr, now, False
        except:
            for uid in user_status: user_status[uid]["processing"] = False
        time.sleep(7)

app = Flask('')
@app.route('/')
def home(): return "System by HuuToanloveKhanhLinh is Online!"

if __name__ == "__main__":
    threading.Thread(target=monitor, daemon=True).start()
    app.run(host='0.0.0.0', port=10000)
