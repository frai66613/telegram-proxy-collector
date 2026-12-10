import os
import time
import urllib.request
import json

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

if not TOKEN or not CHAT_ID:
    print("❌ Ошибка: Не заданы TELEGRAM_BOT_TOKEN или TELEGRAM_CHAT_ID")
    exit(1)

def send_message(text):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    data = json.dumps({"chat_id": CHAT_ID, "text": text, "disable_web_page_preview": True}).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req) as response:
            return True
    except Exception as e:
        print(f"❌ Ошибка отправки: {e}")
        if hasattr(e, 'read'):
            print(f"Детали: {e.read().decode('utf-8')}")
        return False

def get_proxies_from_file(filename, limit=10):
    if not os.path.exists(filename):
        print(f"⚠️ Файл {filename} не найден.")
        return []
    with open(filename, 'r', encoding='utf-8') as f:
        lines = [line.strip() for line in f if line.strip().startswith('tg://')]
    return lines[:limit]

def main():
    print("🤖 Начинаем отправку прокси в Telegram...")
    
    # Берем по 10 прокси из каждого файла
    mt_proxies = get_proxies_from_file("proxy_all_mtproto.txt", limit=10)
    socks_proxies = get_proxies_from_file("socks5.txt", limit=10)
    
    all_to_send = mt_proxies + socks_proxies
    if not all_to_send:
        print("❌ Не найдено ни одной ссылки tg:// в файлах.")
        return

    header = f"📡 Свежие прокси от GitHub Actions\n\nВ этом сообщении: {len(mt_proxies)} MTProto и {len(socks_proxies)} SOCKS5."
    send_message(header)
    time.sleep(1)

    sent = 0
    for link in all_to_send:
        text = f"🔗 {link}"
        if send_message(text):
            sent += 1
        time.sleep(0.5)

    if sent > 0:
        send_message(f"✅ Отправка завершена. Доставлено: {sent} шт.")
        print(f"✅ Успешно отправлено {sent} сообщений.")
    else:
        print("❌ Ни одно сообщение не было отправлено.")

if __name__ == "__main__":
    main()
