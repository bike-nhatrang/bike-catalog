import json
import re
import requests
from bs4 import BeautifulSoup

CHANNEL_URL = "https://t.me" + "/s/bike_nhatrang"


def parse_channel():
    headers = {"User-Agent": "Mozilla/5.0"}
    resp = requests.get(CHANNEL_URL, headers=headers, timeout=20)
    soup = BeautifulSoup(resp.text, "html.parser")
    
    items = []
    messages = soup.find_all("div", class_="tgme_widget_message_wrap")
    
    for msg in reversed(messages):
        text_block = msg.find("div", class_="tgme_widget_message_text")
        if not text_block:
            continue
            
        raw_text = text_block.get_text("\n").strip()
        lines = [line.strip() for line in raw_text.split("\n") if line.strip()]
        if not lines:
            continue
            
        title = lines[0]
        
        # Ищем картинку в посте
        img_url = ""
        photo_wrap = msg.find("a", class_="tgme_widget_message_photo_wrap")
        if photo_wrap and "style" in photo_wrap.attrs:
            match = re.search(r"url\(['\"]?(.*?)['\"]?\)", photo_wrap["style"])
            if match:
                img_url = match.group(1)
                
        # Ссылка на оригинальный пост
        link_tag = msg.find("a", class_="tgme_widget_message_date")
        post_url = link_tag["href"] if link_tag else "https://t.me/bike_nhatrang"
        
        # Собираем хэштеги для фильтров
        tags = re.findall(r"#\w+", raw_text)
        
        items.append({
            "title": title,
            "text": "\n".join(lines[1:]) if len(lines) > 1 else raw_text,
            "image": img_url,
            "url": post_url,
            "tags": list(set(tags))
        })
        
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    parse_channel()
