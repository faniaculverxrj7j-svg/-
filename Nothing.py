import requests, time, threading, os
from datetime import datetime, timezone, timedelta
from flask import Flask

# ==========================================
# HỆ THỐNG GIÁM SÁT BY V I N H
# ==========================================
WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK")
MY_DISCORD_ID = "1476851246630699129" 

TARGETS = {
    "4256847258": {"name": "Sara/Thy", "color": 16738740}, # Hồng
    "7475107931": {"name": "nhinrb", "color": 3447003},   # Xanh Dương
    "3606074031": {"name": "Lam", "color": 15105570}      # Cam
}

# Khởi tạo trạng thái và bộ đếm tổng thời gian (Daily)
user_status = {
    uid: {
        "state": 0, 
        "start_time": time.time(), 
        "total_daily": 0, # Tổng thời gian chơi trong ngày (giây)
        "processing": False
    } for uid in TARGETS
}

def get_avatar(user_id):
    """Lấy ảnh đại diện chuẩn từ API Roblox"""
    try:
        res = requests.get(f"https://thumbnails.roblox.com/v1/users/avatar-headshot?userIds={user_id}&size=150x150&format=Png&isCircular=false", timeout=5).json()
        return res['data'][0]['imageUrl'] # Đã sửa lỗi index [0]
    except: 
        return "https://i.imgur.com/vHqY7bE.png"

def format_hms(seconds):
    """Định dạng thời gian chơi chuyên nghiệp"""
    seconds = int(seconds)
    h, m, s = seconds // 3600, (seconds % 3600) // 60, seconds % 60
    parts = []
    if h > 0: parts.append(f"{h}h")
    if m > 0: parts.append(f"{m}m")
    parts.append(f"{s}s")
    return " ".join(parts)

def send_vinh_vip(uid, status_title, desc, color, is_ping=False):
    if not WEBHOOK_URL: 
        print("LỖI: Chưa có Webhook URL!")
        return
    
    cfg = TARGETS[uid]
    content = f"<@{MY_DISCORD_ID}>" if is_ping else ""
    avatar = get_avatar(uid)
    
    embed = {
        "author": {"name": f"Hệ Thống Mắt Thần - {cfg['name']}", "icon_url": avatar},
        "title": f"✨ {status_title}",
        "description": f"**━━━━━━━━━━━━━━━━━━━━━━**\n{desc}\n**━━━━━━━━━━━━━━━━━━━━━━**",
        "color": color,
        "thumbnail": {"url": avatar},
        "footer": {"text": "Monitoring by V I N H | Aesthetic V.3"},
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    try: 
        requests.post(WEBHOOK_URL, json={"content": content, "embeds": [embed]}, timeout=8)
    except Exception as e: 
        print(f"Lỗi gửi Discord: {e}")

def monitor():
    print("--- SYSTEM AESTHETIC V.3 IS ACTIVE (BY V I N H) ---")
    # Lấy danh sách ID để gọi API 1 lần duy nhất cho tất cả mục tiêu
    target_ids = [int(uid) for uid in TARGETS.keys()]
    
    while True:
        try:
            r = requests.post("https://presence.roblox.com/v1/presence/users", 
                              json={"userIds": target_ids}, timeout=8).json()
            
            for u in r.get("userPresences", []):
                uid = str(u.get("userId"))
                curr = u.get("userPresenceType")
                old = user_status[uid]["state"]
                name = TARGETS[uid]["name"]
                
                if curr != old and not user_status[uid]["processing"]:
                    user_status[uid]["processing"] = True
                    now = time.time()
                    
                    if curr == 2: # BẮT ĐẦU VÀO GAME
                        user_status[uid]["start_time"] = now
                        game = u.get("lastLocation", "Secret Place")
                        place_id = u.get('placeId')
                        link = f"\n> 🔗 **Link:** [Click để Join](https://www.roblox.com/games/{place_id})" if place_id else ""
                        
                        desc = (f"> 🎮 **Trạng thái:** Đang chơi\n"
                                f"> 📍 **Nơi ở:** `{game}`\n"
                                f"> ⏰ **Bắt đầu:** <t:{int(now)}:R>{link}")
                        send_vinh_vip(uid, "MỤC TIÊU VÀO TRẬN", desc, 5763719, True)
                    
                    elif old == 2: # VỪA RỜI GAME
                        session_time = now - user_status[uid]["start_time"]
                        user_status[uid]["total_daily"] += session_time # Cộng dồn vào tổng thời gian
                        
                        duration = format_hms(session_time)
                        total_today = format_hms(user_status[uid]["total_daily"])
                        
                        st_now = "Trực tuyến (Menu)" if curr == 1 else "Ngoại tuyến"
                        desc = (f"> 🔙 **Hành động:** Đã thoát Game\n"
                                f"> ⏱️ **Thời gian trận này:** `{duration}`\n"
                                f"> 📊 **Tổng chơi hôm nay:** `{total_today}`\n"
                                f"> 📝 **Hiện tại:** `{st_now}`")
                        send_vinh_vip(uid, "MỤC TIÊU RỜI GAME", desc, 16705372)
                        
                    elif curr == 1 and old == 0: # ONLINE
                        desc = f"> 🔓 **Hành động:** Đã đăng nhập\n> ⏰ **Lúc:** <t:{int(now)}:T>"
                        send_vinh_vip(uid, "TRỰC TUYẾN", desc, TARGETS[uid]["color"])
                        
                    elif curr == 0: # OFFLINE
                        desc = f"> 🌑 **Hành động:** Đã đăng xuất\n> ⏰ **Lần cuối:** <t:{int(now)}:R>"
                        send_vinh_vip(uid, "NGOẠI TUYẾN", desc, 15548997)

                    user_status[uid]["state"] = curr
                    user_status[uid]["processing"] = False
        except Exception as e:
            print(f"Lỗi Monitor: {e}")
            for uid in user_status: user_status[uid]["processing"] = False
            
        time.sleep(7)

# --- FLASK SERVER CHO RENDER ---
app = Flask('')
@app.route('/')
def home(): 
    return f"<h3>Hệ thống Mắt Thần đang hoạt động!</h3><p>Server Time: {datetime.now()}</p>"

if __name__ == "__main__":
    # Chạy Monitor trong một luồng riêng
    threading.Thread(target=monitor, daemon=True).start()
    # Chạy Web Server
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)
    
