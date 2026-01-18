import requests
import time
import re
import os
import sys
import datetime
import random
import pyfiglet

# --- BANNER CỐ ĐỊNH ---
CUSTOM_BANNER = r"""
╭━━━╮╱╱╱╱╱╱╱╱╱╱╭╮╱╭╮╱╭╮╱╱╱╭╮╱╱╭╮╱╱╱╱╱╱╭╮╱╭╮
╰╮╭╮┃╱╱╱╱╱╱╱╱╱╭╯╰╮┃┃╭╯╰╮╱╱┃┃╱╱┃┃╱╱╱╱╱╱┃┃╱┃┃
╱┃┃┃┣━━┳╮╭┳━━╮╰╮╭╋┫┃┣╮╭╋━━┫┃╭╮┃╰━┳╮╱╭╮┃┃╭┫╰━┳━━┳━╮╭━━╮
╱┃┃┃┃╭╮┃╰╯┃┃━┫╱┃┃┣┫╰╯┫┃┃╭╮┃╰╯╯┃╭╮┃┃╱┃┃┃╰╯┫╭╮┃╭╮┫╭╮┃
╭╯╰╯┃╭╮┃┃┃┃┃━┫╱┃╰┫┃╭╮┫╰┫╰╯┃╭╮╮┃╰╯┃╰━╯┃┃╭╮┫┃┃┃╭╮┃┃┃┃╰╯┃
╰━━━┻╯╰┻┻┻┻━━╯╱╰━┻┻╯╰┻━┻━━┻╯╰╯╰━━┻━╮╭╯╰╯╰┻╯╰┻╯╰┻╯╰┻━╮┃
╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╭━╯┃╱╱╱╱╱╱╱╱╱╱╱╱╱╭━╯┃
╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╱╰━━╯╱╱╱╱╱╱╱╱╱╱╱╱╱╰━━╯
"""

# --- CẤU HÌNH MÀU SẮC ---
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    WHITE = '\033[1;37m'
    GRAY = '\033[1;30m'

# --- HÀM HỖ TRỢ MỚI (HELPER FUNCTIONS) ---

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def typewriter(text, color=Colors.OKCYAN, delay=0.003):
    for char in text:
        sys.stdout.write(color + char + Colors.ENDC)
        sys.stdout.flush()
        time.sleep(delay)
    print()

def print_line(text, color=Colors.WHITE):
    print(f"{color}{text}{Colors.ENDC}")

def loading_bar(text="Loading", length=30):
    """Hiệu ứng loading fake"""
    for i in range(length + 1):
        time.sleep(0.02)
        percent = 100 * i // length
        bar = '█' * i + '-' * (length - i)
        sys.stdout.write(f'\r{Colors.OKGREEN}[{text}] {bar} {percent}%{Colors.ENDC}')
        sys.stdout.flush()
    sys.stdout.write('\n')

def check_internet():
    """Kiểm tra kết nối mạng giả lập"""
    print(Colors.OKCYAN + "[SYSTEM] Đang kiểm tra kết nối mạng..." + Colors.ENDC)
    loading_bar("Checking Connection")
    try:
        requests.get('https://www.google.com', timeout=5)
        print(Colors.OKGREEN + "[SUCCESS] Đã kết nối Internet!" + Colors.ENDC)
        return True
    except:
        print(Colors.FAIL + "[ERROR] Không có kết nối Internet!" + Colors.ENDC)
        return False

def save_log(message):
    """Lưu log ra file"""
    try:
        with open("tiktok_report_log.txt", "a", encoding="utf-8") as f:
            f.write(f"[{datetime.datetime.now()}] {message}\n")
    except:
        pass

# --- LOGIC XỬ LÝ PROXY ---

def load_proxies():
    """Nhập danh sách proxy"""
    clear_screen()
    print(Colors.WARNING + pyfiglet.figlet_format("PROXY SETTING", font="digital") + Colors.ENDC)
    print(Colors.GRAY + "Nhập danh sách proxy (Format: ip:port:user:pass hoặc ip:port)" + Colors.ENDC)
    print(Colors.GRAY + "Nhập 'skip' để bỏ qua." + Colors.ENDC)
    
    proxies_input = input(Colors.WHITE + "Nhập proxies (mỗi dòng 1 proxy, nhập xong nhấn Enter 2 lần):\n" + Colors.ENDC)
    
    proxies = []
    if proxies_input.lower() != 'skip':
        lines = proxies_input.strip().split('\n')
        for line in lines:
            if ':' in line:
                proxies.append(line.strip())
    
    return proxies

def get_random_proxy(proxies_list):
    """Lấy ngẫu nhiên 1 proxy"""
    if not proxies_list:
        return None
    proxy = random.choice(proxies_list)
    # Format proxy cho requests
    if proxy.count(':') == 3: # user:pass:ip:port
        parts = proxy.split(':')
        return {
            'http': f"http://{parts[2]}:{parts[3]}@{parts[0]}:{parts[1]}",
            'https': f"http://{parts[2]}:{parts[3]}@{parts[0]}:{parts[1]}"
        }
    elif proxy.count(':') == 1: # ip:port
        return {
            'http': f"http://{proxy}",
            'https': f"http://{proxy}"
        }
    return None

# --- LOGIC XỬ LÝ TIKTOK ---

def verify_cookie(config):
    """Kiểm tra xem cookie còn live không"""
    print(Colors.OKCYAN + "[AUTH] Đang xác minh Cookie & Token..." + Colors.ENDC)
    loading_bar("Validating Token")
    
    # Gửi request dummy để kiểm tra
    url = 'https://www.tiktok.com/passport/'
    headers = {
        'cookie': config['cookie'],
        'user-agent': config['ua']
    }
    try:
        r = requests.get(url, headers=headers, timeout=10)
        if r.status_code == 200 or 'sid_guard' in r.text.lower() or 'sessionid' in config['cookie']:
            print(Colors.OKGREEN + "[SUCCESS] Cookie hợp lệ! Đã sẵn sàng tấn công." + Colors.ENDC)
            return True
        else:
            print(Colors.FAIL + "[FAILED] Cookie đã hết hạn hoặc không hợp lệ." + Colors.ENDC)
            return False
    except:
        print(Colors.FAIL + "[ERROR] Lỗi kết nối khi kiểm tra cookie." + Colors.ENDC)
        return False

def get_user_id(username, user_agent, proxies=None):
    try:
        url = f'https://www.tiktok.com/@{username}?'
        headers = {'User-Agent': user_agent}
        req = requests.get(url, headers=headers, proxies=proxies, timeout=10).text
        match = re.findall('"pageId":"(.*?)"', req)
        if match:
            return match[0]
        return None
    except:
        return None

def send_report_request(user_id, reason_code, username, config, proxies=None):
    url = 'https://www.tiktok.com/node/report/reasons_put?aid=1988&app_name=tiktok_web&device_platform=web'
    
    headers = {
        'accept': 'application/json, text/plain, */*',
        'content-type': 'application/json',
        'cookie': config['cookie'],
        'referer': f'https://www.tiktok.com/@{username}',
        'user-agent': config['ua'],
        'x-secsdk-csrf-token': config['token']
    }

    data = {
        'object_id': user_id,
        'owner_id': user_id,
        'reason': reason_code,
        'report_type': "user"
    }

    try:
        response = requests.post(url, json=data, headers=headers, proxies=proxies, timeout=10)
        return response.text
    except Exception as e:
        return None

# --- GIAO DIỆN CẤU HÌNH ---

def configuration_phase():
    while True:
        clear_screen()
        print(Colors.FAIL + CUSTOM_BANNER + Colors.ENDC)
        print(Colors.OKCYAN + pyfiglet.figlet_format("CONFIGURATION", font="digital") + Colors.ENDC)
        
        draw_line()
        print_line("[1] NHẬP COOKIE TikTok", Colors.WARNING)
        cookie = input(Colors.WHITE + ">>> " + Colors.ENDC)
        
        if not ('tt_webid' in cookie or 'sessionid' in cookie):
            print_line("[!] Cookie không hợp lệ!", Colors.FAIL)
            time.sleep(1)
            continue

        print_line("[2] NHẬP X-SecSDK-Csrf-Token", Colors.WARNING)
        token = input(Colors.WHITE + ">>> " + Colors.ENDC)

        if len(token) < 10:
            print_line("[!] Token quá ngắn!", Colors.FAIL)
            time.sleep(1)
            continue

        print_line("[3] NHẬP USER AGENT (Enter để mặc định)", Colors.WARNING)
        ua = input(Colors.WHITE + ">>> " + Colors.ENDC)
        if not ua:
            ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        
        draw_line()
        confirm = input(Colors.OKGREEN + "[?] Lưu và tiếp tục? (y/n): " + Colors.ENDC)
        if confirm.lower() == 'y':
            config = {'cookie': cookie, 'token': token, 'ua': ua}
            # Kiểm tra cookie luôn
            if verify_cookie(config):
                return config
            else:
                input("Nhấn Enter để thử lại...")
                continue

# --- MAIN MENU & ATTACK ---

def draw_line():
    print(Colors.GRAY + "-" * 65 + Colors.ENDC)

def main_menu(config, proxies):
    clear_screen()
    print(Colors.OKCYAN + CUSTOM_BANNER + Colors.ENDC)
    print(Colors.FAIL + pyfiglet.figlet_format("MAIN MENU", font="small") + Colors.ENDC)
    
    # Info Box
    proxy_status = f"{len(proxies)} Proxy" if proxies else "Direct IP"
    info = [
        f"Time: {datetime.datetime.now().strftime('%H:%M:%S')}",
        f"Cookie Status: {Colors.OKGREEN}LIVE{Colors.ENDC}",
        f"Proxy Mode: {Colors.WARNING}{proxy_status}{Colors.ENDC}"
    ]
    
    print(Colors.OKBLUE + "╔════════════════════════════════════════════════════════════════╗" + Colors.ENDC)
    for line in info:
        print(f"║  {line.ljust(60)}  ║")
    print(Colors.OKBLUE + "╚════════════════════════════════════════════════════════════════╝" + Colors.ENDC)
    draw_line()
    
    print(f"  {Colors.FAIL}[1]{Colors.ENDC} FULL ATTACK (Spam Report - All Reasons)")
    print(f"  {Colors.WARNING}[2]{Colors.ENDC} SELECT MODE (Chọn lý do cụ thể)")
    print(f"  {Colors.OKBLUE}[3]{Colors.ENDC} CHANGE CONFIG (Đổi Cookie/Token)")
    print(f"  {Colors.OKGREEN}[4]{Colors.ENDC} MANAGE PROXY (Quản lý Proxy)")
    print(f"  {Colors.GRAY}[0]{Colors.ENDC} EXIT")
    draw_line()
    
    return input(f"{Colors.OKCYAN}[INPUT] Choice: {Colors.ENDC}")

def attack_loop(username, mode, config, proxies):
    clear_screen()
    print(Colors.FAIL + pyfiglet.figlet_format("ATTACK STARTED", font="slant") + Colors.ENDC)
    typewriter(f"Target: @{username} | Mode: {mode}", Colors.FAIL)
    draw_line()
    
    user_id = get_user_id(username, config['ua'], get_random_proxy(proxies))
    if not user_id:
        typewriter("[ERROR] Không tìm thấy User ID. Kiểm tra username!", Colors.FAIL)
        input("Enter...")
        return

    typewriter(f"[SUCCESS] Target ID: {user_id}", Colors.OKGREEN)
    save_log(f"Start attack on @{username} ({user_id})")
    print("")

    count = 1
    try:
        while True:
            # Chọn proxy ngẫu nhiên cho mỗi request
            current_proxy = get_random_proxy(proxies) if proxies else None
            proxy_info = f"[Proxy: {current_proxy['http'][:20]}...]" if current_proxy else "[Direct IP]"
            
            success_count = 0
            
            if mode == "FULL":
                reasons = ['310', '306', '3051']
                for code in reasons:
                    res = send_report_request(user_id, code, username, config, current_proxy)
                    if res and ('نشكرك على ملاحظاتك' in res or 'Thank you for your feedback' in res):
                        success_count += 1
                
                if success_count == 3:
                    msg = f"[{count}] SUCCESS FULL REPORT SENT {proxy_info}"
                    print(Colors.OKGREEN + msg + Colors.ENDC)
                    save_log(f"SUCCESS: {count} - {username}")
                else:
                    msg = f"[{count}] FAILED {proxy_info}"
                    print(Colors.FAIL + msg + Colors.ENDC)
            
            elif mode.startswith("CODE:"):
                code = mode.split(":")[1]
                res = send_report_request(user_id, code, username, config, current_proxy)
                if res and ('نشكرك على ملاحظاتك' in res or 'Thank you' in res):
                    msg = f"[{count}] SUCCESS SENT ({code}) {proxy_info}"
                    print(Colors.OKGREEN + msg + Colors.ENDC)
                else:
                    msg = f"[{count}] FAILED {proxy_info}"
                    print(Colors.FAIL + msg + Colors.ENDC)

            count += 1
            time.sleep(2) # Delay để tránh bị block quá nhanh

    except KeyboardInterrupt:
        print(Colors.WARNING + "\n[!] PAUSED BY USER" + Colors.ENDC)
        save_log(f"Paused attack on @{username}")
        input("Enter to menu...")

# --- CHƯƠNG TRÌNH CHÍNH ---

if __name__ == "__main__":
    # 1. Check Internet
    if not check_internet():
        input("Nhấn Enter để thoát...")
        sys.exit()

    # 2. Load Proxy (Có thể bỏ qua)
    proxy_list = load_proxies()
    
    # 3. Config
    current_config = configuration_phase()

    # 4. Main Loop
    while True:
        choice = main_menu(current_config, proxy_list)
        
        if choice == '1':
            target = input(Colors.WARNING + '[TARGET] Nhập username: ' + Colors.ENDC)
            attack_loop(target, "FULL", current_config, proxy_list)
        
        elif choice == '2':
            print("\n[1] Giả mạo (310) | [2] Thù ghét (306) | [3] Tự hại (3051)")
            sub = input("Select: ")
            map_code = {'1': '310', '2': '306', '3': '3051'}
            if sub in map_code:
                target = input(Colors.WARNING + '[TARGET] Nhập username: ' + Colors.ENDC)
                attack_loop(target, f"CODE:{map_code[sub]}", current_config, proxy_list)
        
        elif choice == '3':
            current_config = configuration_phase()
        
        elif choice == '4':
            proxy_list = load_proxies()
        
        elif choice == '0':
            clear_screen()
            typewriter("EXITING... GOODBYE!", Colors.FAIL)
            sys.exit()