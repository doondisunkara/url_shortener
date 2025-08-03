from datetime import datetime
import threading

url_map = {}
lock = threading.Lock()
counter = 1 

def get_next_id():
    global counter
    with lock:
        result = counter
        counter += 1
    return result

def save_url_mapping(short_code, original_url):
    with lock:
        url_map[short_code] = {
            "url": original_url,
            "created_at": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            "clicks": 0
        }

def get_original_url(short_code):
    return url_map.get(short_code)

def increment_click_count(short_code):
    with lock:
        if short_code in url_map:
            url_map[short_code]["clicks"] += 1

def get_stats(short_code):
    return url_map.get(short_code)
