import json
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any

from app.core.security import hash_password, verify_password

STORE_PATH = Path(__file__).resolve().parent.parent.parent / 'firebase_users.json'


def _get_user_key(email: str, provider: Optional[str] = None) -> str:
    return f"{(provider or 'local')}:{email.lower()}"


def _load_store() -> Dict[str, Any]:
    if not STORE_PATH.exists():
        return {'users': {}}
    try:
        return json.loads(STORE_PATH.read_text(encoding='utf-8'))
    except Exception:
        return {'users': {}}


def _save_store(store: Dict[str, Any]) -> None:
    STORE_PATH.write_text(json.dumps(store, indent=2), encoding='utf-8')


def _normalize_user(user: Dict[str, Any]) -> Dict[str, Any]:
    return {
        'id': user.get('id') or user.get('google_id') or user.get('firebase_uid') or 'local-user',
        'name': user.get('name', 'Farmer'),
        'email': user.get('email', ''),
        'phone': user.get('phone', ''),
        'role': user.get('role', 'farmer'),
        'preferred_language': user.get('preferred_language', 'en'),
        'location': user.get('location', {'state': 'India', 'district': 'Unknown'}),
        'total_land_hectares': user.get('total_land_hectares', 1),
        'farming_practice': user.get('farming_practice', 'conventional'),
        'plots': user.get('plots', []),
        'profile_complete': user.get('profile_complete', True),
        'created_at': user.get('created_at') or datetime.utcnow().isoformat(),
        'updated_at': user.get('updated_at') or datetime.utcnow().isoformat(),
        'google_id': user.get('google_id') or user.get('firebase_uid') or user.get('id') or 'local-user',
        'provider': user.get('provider', 'local'),
    }


def register_farmer(payload: Dict[str, Any]) -> Dict[str, Any]:
    store = _load_store()
    email = payload.get('email', '').lower()
    provider = payload.get('provider') or ('google' if payload.get('google_id') else 'local')
    user_key = _get_user_key(email, provider)

    if user_key in store.get('users', {}):
        raise ValueError('User already exists')

    user_payload = {
        **payload,
        'id': payload.get('google_id') or payload.get('firebase_uid') or payload.get('id') or 'local-user',
        'google_id': payload.get('google_id') or payload.get('firebase_uid') or payload.get('id') or 'local-user',
        'provider': provider,
        'password_hash': hash_password(payload.get('password', '')) if payload.get('password') else None,
        'created_at': datetime.utcnow().isoformat(),
        'updated_at': datetime.utcnow().isoformat(),
    }
    user = _normalize_user(user_payload)

    store['users'][user_key] = user_payload
    _save_store(store)
    return user


def authenticate_user(email: str, password: str, firebase_uid: Optional[str] = None) -> Optional[Dict[str, Any]]:
    store = _load_store()
    user = store.get('users', {}).get(_get_user_key(email, 'local'))
    if not user:
        user = store.get('users', {}).get(_get_user_key(email, 'google'))
    if not user:
        return None
    password_hash = user.get('password_hash')
    if password_hash:
        if not verify_password(password, password_hash):
            return None
    elif user.get('password') != password:
        return None
    if firebase_uid and user.get('google_id') and firebase_uid != user.get('google_id'):
        return None
    return _normalize_user(user)


def authenticate_google_user(email: str, google_id: str) -> Optional[Dict[str, Any]]:
    store = _load_store()
    user = store.get('users', {}).get(_get_user_key(email, 'google'))
    if not user:
        return None
    if user.get('google_id') != google_id:
        return None
    return _normalize_user(user)


def get_user_by_id(user_id: str) -> Optional[Dict[str, Any]]:
    store = _load_store()
    for user in store.get('users', {}).values():
        if user.get('id') == user_id or user.get('google_id') == user_id or user.get('firebase_uid') == user_id:
            return _normalize_user(user)
    return None
