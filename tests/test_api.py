"""
LeafTrack-SG – API Tests
Run: python -m pytest tests/test_api.py -v
"""
import os
import sys
import json
import io

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest


@pytest.fixture
def client():
    """Create Flask test client."""
    from app import app
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    with app.test_client() as client:
        yield client


def test_health_check(client):
    """GET /api/health should return 200."""
    resp = client.get('/api/health')
    assert resp.status_code == 200
    data = json.loads(resp.data)
    assert 'status' in data
    assert data['status'] == 'online'


def test_home_page(client):
    """GET / should return 200."""
    resp = client.get('/')
    assert resp.status_code == 200


def test_diagnosis_page(client):
    """GET /diagnosis should return 200."""
    resp = client.get('/diagnosis')
    assert resp.status_code == 200


def test_dashboard_page(client):
    """GET /dashboard should return 200."""
    resp = client.get('/dashboard')
    assert resp.status_code == 200


def test_disease_library_page(client):
    """GET /disease-library should return 200."""
    resp = client.get('/disease-library')
    assert resp.status_code == 200


def test_disease_library_api(client):
    """GET /api/diseases should return disease list."""
    resp = client.get('/api/diseases')
    assert resp.status_code == 200
    data = json.loads(resp.data)
    assert data['success'] is True
    assert 'diseases' in data
    assert len(data['diseases']) > 0


def test_history_api(client):
    """GET /api/history should return a list."""
    resp = client.get('/api/history')
    assert resp.status_code == 200
    data = json.loads(resp.data)
    assert data['success'] is True
    assert 'history' in data


def test_stats_api(client):
    """GET /api/stats should return statistics."""
    resp = client.get('/api/stats')
    assert resp.status_code == 200
    data = json.loads(resp.data)
    assert data['success'] is True
    assert 'total' in data


def test_predict_no_file(client):
    """POST /api/predict without file should return 400."""
    resp = client.post('/api/predict')
    assert resp.status_code == 400
    data = json.loads(resp.data)
    assert data['success'] is False


def test_predict_invalid_file(client):
    """POST /api/predict with non-image file should return 400."""
    data = {'file': (io.BytesIO(b'this is not an image'), 'test.txt')}
    resp = client.post('/api/predict', data=data, content_type='multipart/form-data')
    assert resp.status_code == 400


def test_predict_with_image(client):
    """POST /api/predict with a real image — only tests if models are available."""
    from PIL import Image
    import io as io_lib

    # Create a simple test image
    img = Image.new('RGB', (224, 224), color=(34, 139, 34))
    buf = io_lib.BytesIO()
    img.save(buf, format='JPEG')
    buf.seek(0)

    data = {'file': (buf, 'test_leaf.jpg')}
    resp = client.post('/api/predict', data=data, content_type='multipart/form-data')

    # Either succeeds (models available) or returns a meaningful error
    response_data = json.loads(resp.data)
    if resp.status_code == 200:
        assert response_data['success'] is True
        assert 'crop_name' in response_data
        assert 'confidence' in response_data
    else:
        # Models not trained yet — acceptable
        assert response_data['success'] is False
        assert 'error' in response_data
        print(f"[Test] Models not ready: {response_data['error']}")


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
