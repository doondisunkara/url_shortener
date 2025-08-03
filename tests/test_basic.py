import pytest
from app.main import app
from app.models import url_map

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_health_check(client):
    response = client.get('/')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'healthy'
    assert data['service'] == 'URL Shortener API'

def test_shorten_flipkart_url(client):
    response = client.post('/api/shorten', json={"url": "https://www.flipkart.com/"})
    data = response.get_json()
    assert response.status_code == 201
    assert "short_code" in data
    assert data["short_code"] == "000001"
    assert data["short_url"].endswith("/000001")

def test_shorten_amazon_url(client):
    response = client.post('/api/shorten', json={"url": "https://www.amazon.in/"})
    data = response.get_json()
    assert response.status_code == 201
    assert "short_code" in data
    assert data["short_code"] == "000002"
    assert data["short_url"].endswith("/000002")

def test_redirect_flipkart(client):
    response = client.get('/000001', follow_redirects=False)
    assert response.status_code == 302  
    assert response.location == "https://www.flipkart.com/"

def test_stats_flipkart(client):
    response = client.get('/api/stats/000001')
    data = response.get_json()
    assert response.status_code == 200
    assert data["url"] == "https://www.flipkart.com/"
    assert "clicks" in data
    assert "created_at" in data
    assert len(data["created_at"]) == 19  

def test_health(client):
    response = client.get('/api/health')
    data = response.get_json()
    assert response.status_code == 200
    assert data["status"] == "ok"
    assert data["message"] == "URL Shortener API is running"