from app.services.firebase_auth_service import register_farmer, authenticate_google_user


def test_register_and_authenticate_with_google(tmp_path, monkeypatch):
    import app.services.firebase_auth_service as firebase_auth_service

    monkeypatch.setattr(firebase_auth_service, 'STORE_PATH', tmp_path / 'firebase_users.json')

    farmer = register_farmer(
        {
            'name': 'Google Farmer',
            'email': 'google@example.com',
            'phone': '9876543210',
            'password': '',
            'preferred_language': 'en',
            'location': {'latitude': 20.59, 'longitude': 78.96, 'state': 'Odisha', 'district': 'Cuttack'},
            'total_land_hectares': 2.0,
            'farming_practice': 'organic',
            'plots': [],
            'google_id': 'google-123',
            'provider': 'google',
        }
    )

    assert farmer['id'] == 'google-123'
    authenticated = authenticate_google_user('google@example.com', 'google-123')
    assert authenticated is not None
    assert authenticated['email'] == 'google@example.com'
