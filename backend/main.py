
import json
import os
import re
from contextlib import asynccontextmanager
from datetime import date, timedelta
from io import BytesIO
from pathlib import Path

import mysql.connector
import numpy as np
import tensorflow as tf
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from PIL import Image
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

from . import cbam_layer
from .auth import get_current_user, router as auth_router

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

MODEL_PATH = BASE_DIR / "models" / "proposed" / "ae_mobilenetv2.keras"
CLASS_NAMES_PATH = BASE_DIR / "models" / "proposed" / "ae_class_names.json"

NUTRITION_PATHS = [
    BASE_DIR / "data" / "nutrition" / "nutrition_data.json",
    BASE_DIR / "nutrition_data.json",
]

IMAGE_SIZE = (224, 224)

model = None
class_names = []


def get_db_connection():
    try:
        return mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "fitness_ai"),
            connection_timeout=5,
        )
    except mysql.connector.Error as exc:
        raise HTTPException(
            status_code=503,
            detail="Database connection unavailable.",
        ) from exc


def get_user_profile_id(cursor, user_id: int) -> int:
    cursor.execute(
        """
        SELECT id
        FROM profiles
        WHERE user_id = %s
        ORDER BY id DESC
        LIMIT 1
        """,
        (user_id,),
    )
    row = cursor.fetchone()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Fitness profile not found.",
        )

    return int(row["id"] if isinstance(row, dict) else row[0])


def get_user_date_offset(user_id: int) -> int:
    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT date_offset_days FROM users WHERE id = %s",
            (user_id,),
        )
        row = cursor.fetchone()
        if row is None:
            raise HTTPException(
                status_code=401,
                detail="User not found.",
            )
        return int(row[0] or 0)
    finally:
        cursor.close()
        connection.close()


def get_app_date(user_id: int) -> date:
    return date.today() + timedelta(
        days=get_user_date_offset(user_id)
    )


def app_date_payload(user_id: int) -> dict:
    offset = get_user_date_offset(user_id)
    real_today = date.today()

    return {
        "date": str(real_today + timedelta(days=offset)),
        "real_date": str(real_today),
        "offset_days": offset,
        "is_simulated": offset != 0,
    }


def set_user_date_offset(user_id: int, reset: bool = False):
    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        if reset:
            cursor.execute(
                """
                UPDATE users
                SET date_offset_days = 0
                WHERE id = %s
                """,
                (user_id,),
            )
        else:
            cursor.execute(
                """
                UPDATE users
                SET date_offset_days = LEAST(
                    date_offset_days + 1, 365
                )
                WHERE id = %s
                """,
                (user_id,),
            )

        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def load_nutrition_data():
    path = next(
        (p for p in NUTRITION_PATHS if p.is_file()),
        None,
    )

    if path is None:
        raise HTTPException(
            status_code=500,
            detail="Nutrition database file was not found.",
        )

    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError) as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not load nutrition database.",
        ) from exc


class MealEntry(BaseModel):
    food_name: str = Field(min_length=1, max_length=100)
    meal_type: str = Field(min_length=1, max_length=30)
    quantity_grams: float = Field(gt=0, le=5000)
    calories: float = Field(ge=0)
    protein: float = Field(ge=0)
    carbohydrates: float = Field(ge=0)
    fat: float = Field(ge=0)


@asynccontextmanager
async def lifespan(app: FastAPI):
    global model, class_names

    if MODEL_PATH.is_file() and CLASS_NAMES_PATH.is_file():
        try:
            loaded_model = tf.keras.models.load_model(
                MODEL_PATH,
                compile=False,
            )

            with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as file:
                loaded_classes = json.load(file)

            if len(loaded_classes) != loaded_model.output_shape[-1]:
                raise ValueError(
                    "Class names count does not match model output."
                )

            model = loaded_model
            class_names = loaded_classes

            print("AE-MobileNetV2 + CBAM loaded successfully.")
            print(f"Food classes: {len(class_names)}")

        except Exception as exc:
            model = None
            class_names = []
            print(f"Model loading failed: {exc}")
    else:
        print("Model or class names file is missing.")

    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("SHOW TABLES LIKE 'meal_logs'")

        if cursor.fetchone() is None:
            print("WARNING: meal_logs table was not found.")
        else:
            print("MySQL meal_logs table is ready.")

        cursor.close()
        connection.close()
    except Exception as exc:
        print(f"MySQL startup check failed: {exc}")

    yield


app = FastAPI(
    title="AI Fitness & Nutrition API",
    version="2.0.0",
    lifespan=lifespan,
)

app.include_router(auth_router)

allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5174",
    
]

allowed_origins.extend(
    origin.strip().rstrip("/")
    for origin in os.getenv("FRONTEND_ORIGINS", "").split(",")
    if origin.strip()
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "AI Fitness & Nutrition API is running!",
        "model": "AE-MobileNetV2 + CBAM",
        "status": "ready" if model is not None else "model_not_loaded",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "food_classes": len(class_names),
    }


@app.get("/app-date")
def current_app_date(
    user: dict = Depends(get_current_user),
):
    return app_date_payload(user["id"])


@app.post("/app-date/next")
def move_to_next_day(
    user: dict = Depends(get_current_user),
):
    set_user_date_offset(user["id"])
    return app_date_payload(user["id"])


@app.post("/app-date/reset")
def reset_app_date(
    user: dict = Depends(get_current_user),
):
    set_user_date_offset(user["id"], reset=True)
    return app_date_payload(user["id"])


@app.get("/nutrition/{food_name}")
def get_food_nutrition(food_name: str):
    nutrition_data = load_nutrition_data()
    food_key = food_name.strip().lower()
    nutrition = nutrition_data.get(food_key)

    if nutrition is None:
        raise HTTPException(
            status_code=404,
            detail=f"Nutrition data not available for '{food_key}'.",
        )

    serving_text = str(nutrition.get("serving_size", "100 g"))
    match = re.search(r"([0-9]+(?:\.[0-9]+)?)", serving_text)
    reference_grams = float(match.group(1)) if match else 100.0

    if reference_grams <= 0:
        reference_grams = 100.0

    return {
        "food": food_key,
        "serving_size": serving_text,
        "reference_grams": reference_grams,
        "calories": float(nutrition["calories"]),
        "protein": float(nutrition["protein"]),
        "carbohydrates": float(nutrition["carbohydrates"]),
        "fat": float(nutrition["fat"]),
    }


@app.post("/predict")
async def predict_food(file: UploadFile = File(...)):
    if model is None:
        raise HTTPException(
            status_code=503,
            detail="AI model is not loaded. Check the backend terminal.",
        )

    if file.content_type not in {
        "image/jpeg",
        "image/png",
        "image/webp",
    }:
        raise HTTPException(
            status_code=400,
            detail="Upload a JPG, PNG, or WEBP image.",
        )

    try:
        image_bytes = await file.read()

        if not image_bytes:
            raise HTTPException(
                status_code=400,
                detail="The uploaded image is empty.",
            )

        if len(image_bytes) > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="Image must be smaller than 10 MB.",
            )

        with Image.open(BytesIO(image_bytes)) as source_image:
            image = source_image.convert("RGB").resize(IMAGE_SIZE)
            image_array = np.asarray(image, dtype=np.float32)

        image_array = preprocess_input(image_array)
        image_array = np.expand_dims(image_array, axis=0)

        predictions = model.predict(image_array, verbose=0)[0]
        top_indices = np.argsort(predictions)[::-1][:3]

        results = [
            {
                "food": class_names[int(index)],
                "confidence": round(
                    float(predictions[index]) * 100, 2
                ),
            }
            for index in top_indices
        ]

        return {
            "predicted_food": results[0]["food"],
            "confidence": results[0]["confidence"],
            "top_predictions": results,
            "model": "AE-MobileNetV2 + CBAM",
        }

    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail="Could not process image.",
        ) from exc
    finally:
        await file.close()


@app.post("/meals")
def save_meal(
    meal: MealEntry,
    user: dict = Depends(get_current_user),
):
    connection = get_db_connection()
    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)
        profile_id = get_user_profile_id(cursor, user["id"])
        app_date = get_app_date(user["id"])

        cursor.execute(
            """
            INSERT INTO meal_logs
            (
                profile_id,
                food_name,
                meal_type,
                quantity_grams,
                calories,
                protein,
                carbohydrates,
                fat,
                meal_date
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                profile_id,
                meal.food_name.strip().lower(),
                meal.meal_type,
                meal.quantity_grams,
                meal.calories,
                meal.protein,
                meal.carbohydrates,
                meal.fat,
                app_date,
            ),
        )

        connection.commit()

        return {
            "message": "Meal saved successfully!",
            "meal_id": cursor.lastrowid,
            "profile_id": profile_id,
            "food_name": meal.food_name.strip().lower(),
            "calories": meal.calories,
            "meal_date": str(app_date),
        }

    except HTTPException:
        connection.rollback()
        raise
    except mysql.connector.Error as exc:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not save meal.",
        ) from exc
    finally:
        if cursor:
            cursor.close()
        connection.close()


@app.get("/meals/today")
def get_today_meals(
    user: dict = Depends(get_current_user),
):
    connection = get_db_connection()
    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)
        profile_id = get_user_profile_id(cursor, user["id"])
        app_date = get_app_date(user["id"])

        cursor.execute(
            """
            SELECT
                COALESCE(SUM(calories), 0) AS calories,
                COALESCE(SUM(protein), 0) AS protein,
                COALESCE(SUM(carbohydrates), 0) AS carbohydrates,
                COALESCE(SUM(fat), 0) AS fat,
                COALESCE(SUM(quantity_grams), 0) AS quantity_grams,
                COUNT(*) AS meal_count
            FROM meal_logs
            WHERE profile_id = %s AND meal_date = %s
            """,
            (profile_id, app_date),
        )

        totals = cursor.fetchone()

        cursor.execute(
            """
            SELECT
                id,
                food_name,
                meal_type,
                quantity_grams,
                calories,
                protein,
                carbohydrates,
                fat,
                DATE_FORMAT(created_at, '%H:%i') AS time
            FROM meal_logs
            WHERE profile_id = %s AND meal_date = %s
            ORDER BY id DESC
            """,
            (profile_id, app_date),
        )

        meals = cursor.fetchall()

        for key in (
            "calories",
            "protein",
            "carbohydrates",
            "fat",
            "quantity_grams",
        ):
            totals[key] = round(float(totals[key] or 0), 2)

        totals["meal_count"] = int(totals["meal_count"])

        for item in meals:
            for key in (
                "quantity_grams",
                "calories",
                "protein",
                "carbohydrates",
                "fat",
            ):
                item[key] = round(float(item[key] or 0), 2)

        return {
            "date": str(app_date),
            "profile_id": profile_id,
            "totals": totals,
            "meals": meals,
        }

    except HTTPException:
        raise
    except mysql.connector.Error as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve today's meals.",
        ) from exc
    finally:
        if cursor:
            cursor.close()
        connection.close()


@app.get("/meals/history")
def get_meal_history(
    days: int = 7,
    user: dict = Depends(get_current_user),
):
    if days not in (7, 14, 30):
        raise HTTPException(
            status_code=400,
            detail="Days must be 7, 14, or 30.",
        )

    connection = get_db_connection()
    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)
        profile_id = get_user_profile_id(cursor, user["id"])

        end_date = get_app_date(user["id"])
        start_date = end_date - timedelta(days=days - 1)

        cursor.execute(
            """
            SELECT
                DATE_FORMAT(meal_date, '%Y-%m-%d') AS date,
                COALESCE(SUM(calories), 0) AS calories,
                COALESCE(SUM(protein), 0) AS protein,
                COALESCE(SUM(carbohydrates), 0) AS carbohydrates,
                COALESCE(SUM(fat), 0) AS fat,
                COUNT(*) AS meal_count
            FROM meal_logs
            WHERE profile_id = %s
              AND meal_date >= %s
              AND meal_date <= %s
            GROUP BY meal_date
            ORDER BY meal_date ASC
            """,
            (profile_id, start_date, end_date),
        )

        rows = cursor.fetchall()
        history = []

        for row in rows:
            history.append(
                {
                    "date": str(row["date"]),
                    "calories": round(
                        float(row["calories"] or 0), 2
                    ),
                    "protein": round(
                        float(row["protein"] or 0), 2
                    ),
                    "carbohydrates": round(
                        float(row["carbohydrates"] or 0), 2
                    ),
                    "fat": round(float(row["fat"] or 0), 2),
                    "meal_count": int(row["meal_count"] or 0),
                }
            )

        return {
            "days": days,
            "end_date": str(end_date),
            "history": history,
        }

    except HTTPException:
        raise
    except mysql.connector.Error as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve meal history.",
        ) from exc
    finally:
        if cursor:
            cursor.close()
        connection.close()
