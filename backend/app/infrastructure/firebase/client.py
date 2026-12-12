import json

import firebase_admin
from firebase_admin import App, credentials, firestore
from google.cloud.firestore_v1 import Client as FirestoreClient

from app.core.config import get_settings
from app.core.exceptions import ConfigurationException


def get_firebase_app() -> App:
    """Trả về instance Firebase App mặc định (khởi tạo 1 lần duy nhất)."""
    try:
        return firebase_admin.get_app()
    except ValueError:
        pass

    settings = get_settings()

    if settings.firebase_credentials_json:
        try:
            cred_dict = json.loads(settings.firebase_credentials_json)
        except json.JSONDecodeError as exc:
            raise ConfigurationException(
                "FIREBASE_CREDENTIALS_JSON không đúng định dạng JSON."
            ) from exc
        cred = credentials.Certificate(cred_dict)
    else:
        cred_path = settings.resolve_firebase_credentials_path()
        if not cred_path or not cred_path.exists():
            raise ConfigurationException(
                f"Không tìm thấy file Firebase Service Account tại: {cred_path}"
            )
        cred = credentials.Certificate(str(cred_path))

    return firebase_admin.initialize_app(cred)


def get_firestore_client() -> FirestoreClient:
    """Trả về Firestore client dùng chung từ Firebase App."""
    return firestore.client(app=get_firebase_app())