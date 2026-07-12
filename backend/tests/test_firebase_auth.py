from app.services.firebase_auth_service import register_farmer, authenticate_user


def test_register_and_authenticate_with_firebase_uid(tmp_path, monkeypatch):
    import app.services.firebase_auth_service as firebase_auth_service

    monkeypatch.setattr(firebase_auth_service, 'STORE_PATH', tmp_path / 'firebase_users.json')

    farmer = register_farmer(
        {
            'name': 'Firebase Farmer',
            'email': 'firebase@example.com',
            'phone': '9876543210',
            'password': 'Test1234',
            'preferred_language': 'en',
            'location': {'latitude': 20.59, 'longitude': 78.96, 'state': 'Odisha', 'district': 'Cuttack'},
            'total_land_hectares': 2.0,
            'farming_practice': 'organic',
            'plots': [],
            'firebase_uid': 'demo-firebase-uid'
        }
    )

    assert farmer['id'] == 'demo-firebase-uid'
    authenticated = authenticate_user('firebase@example.com', 'Test1234', 'demo-firebase-uid')
    assert authenticated is not None
    assert authenticated['email'] == 'firebase@example.com'
