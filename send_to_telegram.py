import json
import os
import time
import requests

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
PROXY_FILE = "verified/proxy_all_verified.json"
MAX_PROXIES_TO_SEND = 15  # Ограничение, чтобы не заспамить чат

def send_message(text):
    if not TOKEN or not CHAT_ID:
        print("Ошибка: не заданы TELEGRAM_BOT_TOKEN или TELEGRAM_CHAT_ID")
        return False
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": text, "disable_web_page_preview": True}
    try:
        resp = requests.post(url, json=payload, timeout=15)
        resp.raise_for_status()
        return True
    except Exception as e:
        print(f"Ошибка отправки: {e}")
        return False

def main():
    if not os.path.exists(PROXY_FILE):
        print(f"Файл {PROXY_FILE} не найден, отправка отменена.")
        return

    with open(PROXY_FILE, "r", encoding="utf-8") as f:
        proxies = json.load(f)

    if not proxies:
        print("Список прокси пуст.")
        return

    # Берем первые N прокси (можно отфильтровать по региону/типу при желании)
    selected = proxies[:MAX_PROXIES_TO_SEND]

    header = f"📡 Свежие прокси ({len(selected)} из {len(proxies)}):\n\n"
    if not send_message(header.strip()):
        return

    sent = 0
    for p in selected:
        link = p.get("link")
        if not link:
            host = p.get("host")
            port = p.get("port")
            secret = p.get("secret")
            if host and port and secret:
                link = f"https://t.me/proxy?server={host}&port={port}&secret={secret}"
        if not link:
            continue

        text = f"🔗 {link}\n🌍 Регион: {p.get('region', '?')} | Пинг: {p.get('ping', '?')} мс"
        if send_message(text):
            sent += 1
        time.sleep(0.5)  # пауза, чтобы не превысить лимиты Telegram

    print(f"Успешно отправлено {sent} прокси.")
    send_message(f"✅ Отправка завершена. Доставлено: {sent}.")

if __name__ == "__main__":
    main()
