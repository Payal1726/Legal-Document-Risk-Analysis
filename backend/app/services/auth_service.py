import os
import uuid
import hashlib
import secrets
import jwt
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict
from app.database import get_database
from app.models.user import UserRegister, UserResponse

JWT_SECRET = os.getenv("JWT_SECRET", "lexirisk-super-secure-secret-key-2026-nlp-audit")
JWT_ALGORITHM = "HS256"
TOKEN_EXPIRE_DAYS = 7

# In-memory users fallback
_memory_users: Dict[str, dict] = {}

class AuthService:
    @staticmethod
    def hash_password(password: str, salt: str = None) -> tuple[str, str]:
        if not salt:
            salt = secrets.token_hex(16)
        pwd_hash = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode('utf-8'),
            100000
        ).hex()
        return pwd_hash, salt

    @staticmethod
    def verify_password(password: str, salt: str, expected_hash: str) -> bool:
        computed_hash, _ = AuthService.hash_password(password, salt)
        return secrets.compare_digest(computed_hash, expected_hash)

    @staticmethod
    def create_access_token(user_id: str, email: str) -> str:
        expire = datetime.now(timezone.utc) + timedelta(days=TOKEN_EXPIRE_DAYS)
        payload = {
            "sub": user_id,
            "email": email,
            "exp": expire,
            "iat": datetime.now(timezone.utc)
        }
        return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

    @staticmethod
    def decode_token(token: str) -> Optional[dict]:
        try:
            return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        except jwt.PyJWTError:
            return None

    @classmethod
    async def register_user(cls, user_in: UserRegister) -> UserResponse:
        db = get_database()
        user_id = str(uuid.uuid4())
        pwd_hash, salt = cls.hash_password(user_in.password)
        now = datetime.now(timezone.utc)

        # Check existing email
        if db is not None:
            existing = await db["users"].find_one({"email": user_in.email.lower()})
            if existing:
                raise ValueError("An account with this email address already exists.")
        elif any(u["email"].lower() == user_in.email.lower() for u in _memory_users.values()):
            raise ValueError("An account with this email address already exists.")

        user_doc = {
            "_id": user_id,
            "id": user_id,
            "username": user_in.username,
            "email": user_in.email.lower(),
            "full_name": user_in.full_name or "Legal Professional",
            "role": user_in.role or "Legal Analyst",
            "password_hash": pwd_hash,
            "salt": salt,
            "created_at": now.isoformat()
        }

        if db is not None:
            await db["users"].insert_one(user_doc)
        _memory_users[user_id] = user_doc

        return UserResponse(
            id=user_id,
            username=user_in.username,
            email=user_in.email.lower(),
            full_name=user_doc["full_name"],
            role=user_doc["role"],
            created_at=now
        )

    @classmethod
    async def authenticate_user(cls, email: str, password: str) -> Optional[UserResponse]:
        db = get_database()
        user_doc = None

        if db is not None:
            user_doc = await db["users"].find_one({"email": email.lower()})
        if not user_doc:
            user_doc = next((u for u in _memory_users.values() if u["email"].lower() == email.lower()), None)

        if not user_doc:
            return None

        if not cls.verify_password(password, user_doc["salt"], user_doc["password_hash"]):
            return None

        created = user_doc.get("created_at")
        if isinstance(created, str):
            created = datetime.fromisoformat(created)

        return UserResponse(
            id=user_doc["id"],
            username=user_doc["username"],
            email=user_doc["email"],
            full_name=user_doc["full_name"],
            role=user_doc["role"],
            created_at=created or datetime.now(timezone.utc)
        )

    @classmethod
    async def get_user_by_id(cls, user_id: str) -> Optional[UserResponse]:
        db = get_database()
        user_doc = None
        if db is not None:
            user_doc = await db["users"].find_one({"_id": user_id})
        if not user_doc:
            user_doc = _memory_users.get(user_id)
        if not user_doc:
            return None

        created = user_doc.get("created_at")
        if isinstance(created, str):
            created = datetime.fromisoformat(created)

        return UserResponse(
            id=user_doc["id"],
            username=user_doc["username"],
            email=user_doc["email"],
            full_name=user_doc["full_name"],
            role=user_doc["role"],
            created_at=created or datetime.now(timezone.utc)
        )

