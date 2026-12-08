import json
import re
import requests
from bs4 import BeautifulSoup

CHANNEL_URL = "https://t.me" + "/s/bike_nhatrang"

BRANDS = ("honda", "yamaha", "sym", "candy", "vespa", "piaggio", "suzuki", "vinfast", "kawasaki")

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
            
        title = ""
        # Для навигационного поста берем главный заголовок
        if "Актуальные байки в аренду" in raw_text:
            title = "Актуальные байки в аренду в Нячанге"
        else:
            # Ищем строку, которая начинается с названия бренда байка
            for line in lines:
                clean = re.sub(r'^[^\wА-Яа-яA-Za-z]+', '', line).strip()
                if clean.lower().startswith(BRANDS):
                    title = clean
                    break
            # Запасной вариант: первая осмысленная строка без шапки канала
            if not title:
                for line in lines:
                    clean = re.sub(r'^[^\wА-Яа-яA-Za-z]+', '', line).strip()
                    if len(clean) > 3 and "НЯЧАНГ" not in clean.upper() and "ВЬЕТНАМ" not in clean.upper():
                        title = clean
                        break
        if not title:
            title = lines[0]
            
        key = title.lower()
        if key in seen_titles:
            continue
        seen_titles.add(key)
        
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

