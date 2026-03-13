import requests
import time
import datetime
import threading
import os  # Thêm thư viện này để đọc Environment
from flask import Flask

# ==========================================
# HỆ THỐNG GIÁM SÁT MẮT THẦN
# ==========================================

# KHÔNG DÁN LINK TRỰC TIẾP VÀO ĐÂY NỮA
WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK")
MY_DISCORD_ID = os.getenv("MY_DISCORD_ID") 

# Cấu hình ID, Tên và Màu sắc riêng biệt
TARGETS = {
    "4256847258": {"name": "Sara/Thy", "color": 16738740},    # Màu Hồng
    "7475107931": {"name": "nhinrb", "color": 3447003},      # Màu Xanh Dương
    "3606074031": {"name": "Lam", "color": 15105570}         # Màu Cam
}

user_status = {uid: {"state": 0, "start_time": time.time(), "processing": False} for uid in TARGETS}

# --- LỆNH RESET CHO RENDER ---
app = Flask('')

@app.route('/')
def home(): 
    return "Hệ thống Mắt Thần đang Online!"

@app.route('/reset')
def reset_memory():
    global user_status
    for uid in user_status:
        user_status[uid] = {"state": 0, "start_time": time.time(), "processing": False}
    return "✅ Đã reset toàn bộ trạng thái mục tiêu!"

# ==========================================
# HÀM TRỢ NĂNG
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
    # Nếu chưa cài Webhook trên Render, nó sẽ báo lỗi ra Console thay vì làm sập app
    if not WEBHOOK_URL:
        print("LỖI: Chưa cấu hình DISCORD_WEBHOOK trên Render!")
        return

    content = f"<@{MY_DISCORD_ID}> 🔔 **MỤC TIÊU VÀO TRẬN!**" if is_ping else ""
    img_url = get_avatar(uid)
    payload = {
        "content": content,
        "embeds": [{
            "title": title,
            "description": desc,
            "color": color, 
            "thumbnail": {"url": img_url},
            "footer": {"text": f"Mắt Thần V I N H | {datetime.datetime.now().strftime('%H:%M')}"},
            "timestamp": datetime.datetime.utcnow().isoformat()
        }]
    }
    try: requests.post(WEBHOOK_URL, json=payload, timeout=8)
    except: pass

# ==========================================
# LOGIC GIÁM SÁT
# ==========================================
def monitor():
    print("--- MONITORING SYSTEM ACTIVE (7S) ---")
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

if __name__ == "__main__":
    threading.Thread(target=monitor, daemon=True).start()
    # Port 10000 là port mặc định của Render
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)
    
