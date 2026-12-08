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
    seen_titles = set()
    messages = soup.find_all("div", class_="tgme_widget_message_wrap")
    
    for msg in reversed(messages):
        text_block = msg.find("div", class_="tgme_widget_message_text")
        if not text_block:
            continue
            
        raw_text = text_block.get_text("\n").strip()
        lines = [line.strip() for line in raw_text.split("\n") if line.strip()]
        if not lines:
            continue
            
        # Ищем строку с названием байка (рядом с 🛵 или пропускаем 'VN')
        title = ""
        for line in lines:
            if "🛵" in line:
                title = line.replace("🛵", "").strip()
                break
        if not title:
            clean_lines = [l for l in lines if l not in ("VN", "🇻🇳") and "НЯЧАНГ" not in l.upper()]
            title = clean_lines[0] if clean_lines else lines[0]
            
        # Убираем дубликаты (если пост выложен альбомом или дважды)
        key = title.lower()
        if key in seen_titles:
            continue
        seen_titles.add(key)
        
        # Делаем все ссылки внутри поста рабочими
        for a in text_block.find_all("a"):
            href = a.get("href", "")
            if href.startswith("/"):
                href = "https://t.me" + href
            if href:
                a["href"] = href
                a["target"] = "_blank"
                a["rel"] = "noopener"
        
        html_content = text_block.decode_contents()
        
        img_url = ""
        photo_wrap = msg.find("a", class_="tgme_widget_message_photo_wrap")
        if photo_wrap and "style" in photo_wrap.attrs:
            match = re.search(r"url\(['\"]?(.*?)['\"]?\)", photo_wrap["style"])
            if match:
                img_url = match.group(1)
                
        link_tag = msg.find("a", class_="tgme_widget_message_date")
        post_url = link_tag["href"] if link_tag else ("https://t.me" + "/bike_nhatrang")
        
        tags = re.findall(r"#\w+", raw_text)
        
        items.append({
            "title": title,
            "text": raw_text,
            "html": html_content,
            "image": img_url,
            "url": post_url,
            "tags": list(set(tags))
        })
        
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    parse_channel()
