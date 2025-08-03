from flask import Flask, jsonify, request, redirect
from app.utils import is_valid_url, encode_base62
from app.models import get_next_id, save_url_mapping, get_original_url, increment_click_count, get_stats

app = Flask(__name__)

@app.route('/')
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "URL Shortener API"
    })

@app.route('/api/health')
def api_health():
    return jsonify({
        "status": "ok",
        "message": "URL Shortener API is running"
    })

@app.route('/api/shorten', methods=['POST'])
def shorten_url():
    try:
        data = request.get_json()
        original_url = data.get('url')

        if not original_url or not is_valid_url(original_url):
            return jsonify({"status": "failed", "status_code": 400, "error": "Invalid or missing URL"})

        unique_id = get_next_id()
        short_code = encode_base62(unique_id)
        save_url_mapping(short_code, original_url)

        short_url = request.host_url + short_code
        return jsonify({"status": "success", "status_code": 201, "short_code": short_code, "short_url": short_url})
    except Exception as e:
        return jsonify({"status": "failed", "status_code": 500, "error": str(e)})

@app.route('/<short_code>')
def redirect_to_original(short_code):
    try:
        data = get_original_url(short_code)
        if not data:
            return jsonify({"status": "failed", "status_code": 404, "error": "Short URL not found"})

        increment_click_count(short_code)
        return redirect(data["url"])
    except Exception as e:
        return jsonify({"status": "failed", "status_code": 500, "error": str(e)})

@app.route('/api/stats/<short_code>')
def stats(short_code):
    try:
        data = get_stats(short_code)
        if not data:
            return jsonify({"status": "failed", "status_code": 404, "error": "Short code not found"})
        
        url_stats = {
            "url": data["url"],
            "clicks": data["clicks"],
            "created_at": data["created_at"]
        }

        return jsonify({"status": "success", "status_code": 200, "stats": url_stats})
    except Exception as e:
        return jsonify({"status": "failed", "status_code": 500, "error": str(e)})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)