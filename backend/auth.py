
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt
import mysql.connector
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, EmailStr, Field
from pwdlib import PasswordHash

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

router = APIRouter(prefix="/auth", tags=["Authentication"])
bearer = HTTPBearer(auto_error=False)
password_hasher = PasswordHash.recommended()

JWT_ALGORITHM = "HS256"


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "fitness_ai"),
        connection_timeout=5,
    )


def get_secret():
    secret = os.getenv("JWT_SECRET_KEY", "")
    if len(secret) < 32:
        raise HTTPException(
            status_code=503,
            detail="JWT_SECRET_KEY is not configured.",
        )
    return secret


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ProfileUpdate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    age: int | None = Field(default=None, ge=1, le=120)
    gender: str | None = None
    height: float | None = Field(default=None, gt=0, le=300)
    weight: float | None = Field(default=None, gt=0, le=500)
    activity: str | None = None
    goal: str | None = None
    food_preference: str | None = None
    sleep_hours: float | None = Field(default=None, ge=0, le=24)
    water_intake: float | None = Field(default=None, ge=0)
    workout_frequency: int | None = Field(default=None, ge=0)
    bmi: float | None = None
    bmr: float | None = None
    tdee: float | None = None
    calorie_target: float | None = None
    protein_target: float | None = None


def create_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(hours=24),
    }
    return jwt.encode(
        payload,
        get_secret(),
        algorithm=JWT_ALGORITHM,
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Please log in.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = jwt.decode(
            credentials.credentials,
            get_secret(),
            algorithms=[JWT_ALGORITHM],
        )
        user_id = int(payload["sub"])
        if user_id <= 0:
            raise ValueError("Invalid user ID")
    except (jwt.PyJWTError, ValueError, KeyError, TypeError) as exc:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token.",
        ) from exc

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT id, name, email FROM users WHERE id = %s",
            (user_id,),
        )
        user = cursor.fetchone()
    finally:
        cursor.close()
        connection.close()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found.",
        )

    return user


@router.post("/register", status_code=201)
def register(data: RegisterRequest):
    get_secret()

    name = data.name.strip()
    email = str(data.email).lower()

    if len(name) < 2:
        raise HTTPException(
            status_code=422,
            detail="Enter a valid name.",
        )

    hashed_password = password_hasher.hash(data.password)

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO users (name, email, password_hash)
            VALUES (%s, %s, %s)
            """,
            (name, email, hashed_password),
        )
        user_id = cursor.lastrowid

        cursor.execute(
            """
            INSERT INTO profiles (name, user_id)
            VALUES (%s, %s)
            """,
            (name, user_id),
        )

        connection.commit()

        return {
            "message": "Registration successful.",
            "user_id": user_id,
        }

    except mysql.connector.IntegrityError as exc:
        connection.rollback()
        if exc.errno == 1062:
            raise HTTPException(
                status_code=409,
                detail="Email already registered.",
            ) from exc
        raise HTTPException(
            status_code=500,
            detail="Could not create account.",
        ) from exc
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


@router.post("/login")
def login(data: LoginRequest):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT id, name, email, password_hash
            FROM users
            WHERE email = %s
            """,
            (str(data.email).lower(),),
        )
        user = cursor.fetchone()
    finally:
        cursor.close()
        connection.close()

    if user is None or not password_hasher.verify(
        data.password, user["password_hash"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password.",
        )

    return {
        "access_token": create_token(user["id"]),
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
        },
    }


@router.get("/me")
def get_me(user=Depends(get_current_user)):
    return user


@router.get("/profile")
def get_profile(user=Depends(get_current_user)):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT *
            FROM profiles
            WHERE user_id = %s
            ORDER BY id DESC
            LIMIT 1
            """,
            (user["id"],),
        )
        profile = cursor.fetchone()
        if profile is None:
            raise HTTPException(
                status_code=404,
                detail="Profile not found.",
            )
        return profile
    finally:
        cursor.close()
        connection.close()


@router.put("/profile")
def update_profile(
    data: ProfileUpdate,
    user=Depends(get_current_user),
):
    values = data.model_dump()
    columns = list(values.keys())
    assignments = ", ".join(f"`{name}` = %s" for name in columns)

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            f"""
            UPDATE profiles
            SET {assignments}
            WHERE user_id = %s
            """,
            (*[values[name] for name in columns], user["id"]),
        )

        if cursor.rowcount == 0:
            cursor.execute(
                "SELECT id FROM profiles WHERE user_id = %s",
                (user["id"],),
            )
            if cursor.fetchone() is None:
                raise HTTPException(
                    status_code=404,
                    detail="Profile not found.",
                )

        connection.commit()
        return {"message": "Profile saved successfully."}

    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()
