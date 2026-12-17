import streamlit as st
import tensorflow as tf
import numpy as np
import json
import re
from PIL import Image

from utils.database import (
    create_all_tables,
    get_latest_profile,
    save_meal,
    get_today_meals,
    get_today_calories
)

# =========================================================
# CONFIGURATION
# =========================================================

MODEL_PATH = "models/food_model_finetuned.keras"
CLASS_NAMES_PATH = "models/final_class_names.json"
NUTRITION_PATH = "nutrition_data.json"
IMAGE_SIZE = (224, 224)

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="AI Fitness & Nutrition",
    page_icon="🏋️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# DATABASE
# =========================================================

try:
    create_all_tables()
except Exception as e:
    st.error(f"Database connection error: {e}")
    st.stop()

# =========================================================
# LOAD RESOURCES
# =========================================================

@st.cache_resource
def load_model():
    return tf.keras.models.load_model(MODEL_PATH)

@st.cache_data
def load_class_names():
    with open(CLASS_NAMES_PATH, "r") as f:
        return json.load(f)

@st.cache_data
def load_nutrition_data():
    with open(NUTRITION_PATH, "r") as f:
        return json.load(f)

try:
    model = load_model()
    class_names = load_class_names()
    nutrition_data = load_nutrition_data()
except Exception as e:
    st.error("Unable to load the AI model or project data.")
    st.exception(e)
    st.stop()

# =========================================================
# SESSION STATE
# =========================================================

if "prediction_result" not in st.session_state:
    st.session_state.prediction_result = None

# =========================================================
# CSS
# =========================================================

st.markdown("""
<style>
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1200px;
}

.main-title {
    font-size: 42px;
    font-weight: 700;
    margin-bottom: 5px;
}

.subtitle {
    font-size: 18px;
    color: #8b949e;
    margin-bottom: 25px;
}

.feature-card {
    padding: 22px;
    border-radius: 15px;
    border: 1px solid rgba(128,128,128,0.25);
    min-height: 150px;
}

.section-title {
    font-size: 28px;
    font-weight: 650;
}

.prediction-card {
    padding: 25px;
    border-radius: 16px;
    border: 1px solid rgba(128,128,128,0.25);
}

.nutrition-card {
    padding: 20px;
    border-radius: 15px;
    border: 1px solid rgba(128,128,128,0.25);
    text-align: center;
    min-height: 120px;
}

.nutrition-value {
    font-size: 25px;
    font-weight: 700;
}

.nutrition-label {
    font-size: 14px;
    color: #8b949e;
}

.footer {
    text-align: center;
    color: #8b949e;
    padding-top: 25px;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# GET CURRENT PROFILE
# =========================================================

try:
    profile = get_latest_profile()
except Exception as e:
    profile = None
    st.warning(f"Unable to load profile: {e}")

# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:
    st.markdown("## 🏋️ AI Fitness")
    st.caption("Fitness • Nutrition • AI")
    st.divider()

    st.markdown("### 📌 Navigation")
    st.write("🏠 Home")
    st.write("📷 Food Analysis")
    st.write("👤 Profile")
    st.write("📊 Progress")

    st.divider()

    if profile:
        target = float(profile["calorie_target"] or 0)
        consumed = float(get_today_calories(profile["id"]) or 0)
        remaining = max(target - consumed, 0)

        st.markdown("### 🎯 Today's Calories")
        st.metric("Target", f"{target:.0f} kcal")
        st.metric("Consumed", f"{consumed:.0f} kcal")
        st.metric("Remaining", f"{remaining:.0f} kcal")

    st.divider()
    st.caption("Deep Learning powered by MobileNetV2")

# =========================================================
# HEADER
# =========================================================

st.markdown(
    '<div class="main-title">🏋️ AI Fitness, Nutrition & Health System</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">AI-powered food analysis and personalized fitness insights</div>',
    unsafe_allow_html=True
)

# =========================================================
# DAILY CALORIE SUMMARY
# =========================================================

if profile:
    target = float(profile["calorie_target"] or 0)
    consumed = float(get_today_calories(profile["id"]) or 0)
    remaining = max(target - consumed, 0)

    st.markdown(
        '<div class="section-title">🎯 Today\'s Nutrition Goal</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Daily Target", f"{target:.0f} kcal")
    c2.metric("Consumed", f"{consumed:.0f} kcal")
    c3.metric("Remaining", f"{remaining:.0f} kcal")
    c4.metric("Goal", profile["goal"])

    if target > 0:
        st.progress(min(consumed / target, 1.0))

else:
    st.info("👤 Please complete and save your fitness profile first.")

st.divider()

# =========================================================
# FEATURES
# =========================================================

st.markdown(
    '<div class="section-title">🎯 What can this system do?</div>',
    unsafe_allow_html=True
)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="feature-card">
    <h3>🥗 Nutrition Analysis</h3>
    <p>Analyze food images and view nutritional information.</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="feature-card">
    <h3>🏋️ Fitness Recommendation</h3>
    <p>Get personalized fitness and nutrition insights.</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="feature-card">
    <h3>🤖 AI Prediction</h3>
    <p>Use Deep Learning for food classification.</p>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# =========================================================
# FOOD INPUT
# =========================================================

st.markdown(
    '<div class="section-title">📷 Food Image Analysis</div>',
    unsafe_allow_html=True
)

st.write("Capture a food image or upload an existing image.")

input_method = st.radio(
    "Choose input method",
    ["📷 Camera", "📁 Upload Image"],
    horizontal=True
)

image = None

if input_method == "📷 Camera":
    camera_image = st.camera_input("Take a picture of your food")
    if camera_image is not None:
        image = Image.open(camera_image).convert("RGB")
else:
    uploaded_file = st.file_uploader(
        "Upload your food image",
        type=["jpg", "jpeg", "png"]
    )
    if uploaded_file is not None:
        image = Image.open(uploaded_file).convert("RGB")

# =========================================================
# PREDICTION
# =========================================================

if image is not None:

    image_col, info_col = st.columns([1.2, 1])

    with image_col:
        st.image(
            image,
            caption="Selected Food Image",
            use_container_width=True
        )

    with info_col:
        st.markdown("### 🔍 Ready to Analyze?")
        st.write(
            "MobileNetV2 will analyze the image and predict "
            "the food category."
        )

        analyze = st.button(
            "🔍 Analyze Food",
            type="primary",
            use_container_width=True
        )

    if analyze:

        with st.spinner("🤖 AI is analyzing the food image..."):

            resized = image.resize(IMAGE_SIZE)
            image_array = np.array(resized) / 255.0
            image_array = np.expand_dims(image_array, axis=0)

            predictions = model.predict(
                image_array,
                verbose=0
            )[0]

            top_indices = np.argsort(predictions)[-3:][::-1]

            predicted_food = class_names[top_indices[0]]
            confidence = float(predictions[top_indices[0]] * 100)

            st.session_state.prediction_result = {
                "food": predicted_food,
                "confidence": confidence,
                "indices": top_indices.tolist(),
                "probabilities": [
                    float(predictions[i] * 100)
                    for i in top_indices
                ]
            }

# =========================================================
# DISPLAY RESULT
# =========================================================

result = st.session_state.prediction_result

if result:

    predicted_food = result["food"]
    confidence = result["confidence"]
    top_indices = result["indices"]
    probabilities = result["probabilities"]

    st.divider()
    st.markdown("### 🍽️ Prediction Result")

    r1, r2 = st.columns([2, 1])

    with r1:
        st.markdown(
            f"""
            <div class="prediction-card">
            <h2>{predicted_food.replace("_", " ").title()}</h2>
            <p>Predicted Food</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with r2:
        st.metric("🎯 Confidence", f"{confidence:.2f}%")

    st.markdown("### 🏆 Top 3 Predictions")

    for rank, index in enumerate(top_indices):
        food_name = class_names[index].replace("_", " ").title()
        probability = probabilities[rank]

        st.write(
            f"**{rank + 1}. {food_name} — {probability:.2f}%**"
        )
        st.progress(probability / 100)

    # =====================================================
    # NUTRITION
    # =====================================================

    st.divider()
    st.markdown("### 🥗 Nutrition Information")

    nutrition = nutrition_data.get(predicted_food)

    if nutrition:

        serving_text = str(nutrition["serving_size"])

        match = re.search(
            r"([0-9]+(?:\.[0-9]+)?)",
            serving_text
        )

        reference_grams = float(match.group(1)) if match else 100.0

        st.caption(
            f"Reference serving: {reference_grams:.0f} g"
        )

        n1, n2, n3, n4 = st.columns(4)

        n1.metric(
            "🔥 Calories / reference",
            f"{float(nutrition['calories']):.0f} kcal"
        )

        n2.metric(
            "💪 Protein / reference",
            f"{float(nutrition['protein']):.1f} g"
        )

        n3.metric(
            "🍞 Carbs / reference",
            f"{float(nutrition['carbohydrates']):.1f} g"
        )

        n4.metric(
            "🥑 Fat / reference",
            f"{float(nutrition['fat']):.1f} g"
        )

        # =================================================
        # QUANTITY
        # =================================================

        st.markdown("### ⚖️ Your Consumed Quantity")

        grams = st.number_input(
            "How many grams did you eat?",
            min_value=1.0,
            max_value=5000.0,
            value=reference_grams,
            step=10.0
        )

        meal_type = st.selectbox(
            "🍽️ Meal Type",
            ["Breakfast", "Lunch", "Dinner", "Snack"]
        )

        multiplier = grams / reference_grams

        actual_calories = float(nutrition["calories"]) * multiplier
        actual_protein = float(nutrition["protein"]) * multiplier
        actual_carbs = float(nutrition["carbohydrates"]) * multiplier
        actual_fat = float(nutrition["fat"]) * multiplier

        st.markdown("### 🧮 Nutrition for Your Quantity")

        q1, q2, q3, q4 = st.columns(4)

        q1.metric("🔥 Calories", f"{actual_calories:.0f} kcal")
        q2.metric("💪 Protein", f"{actual_protein:.1f} g")
        q3.metric("🍞 Carbs", f"{actual_carbs:.1f} g")
        q4.metric("🥑 Fat", f"{actual_fat:.1f} g")

        st.info(
            f"You consumed approximately **{actual_calories:.0f} kcal** "
            f"from {grams:.0f} g of "
            f"**{predicted_food.replace('_', ' ').title()}**."
        )

        # =================================================
        # AFTER-MEAL PREVIEW
        # =================================================

        if profile:

            current = float(
                get_today_calories(profile["id"]) or 0
            )

            target = float(
                profile["calorie_target"] or 0
            )

            after_consumed = current + actual_calories
            after_remaining = max(
                target - after_consumed,
                0
            )

            st.markdown("### 🎯 After Adding This Meal")

            d1, d2, d3 = st.columns(3)

            d1.metric(
                "Daily Target",
                f"{target:.0f} kcal"
            )

            d2.metric(
                "Consumed",
                f"{after_consumed:.0f} kcal"
            )

            d3.metric(
                "Remaining",
                f"{after_remaining:.0f} kcal"
            )

            # =================================================
            # SAVE MEAL
            # =================================================

            if st.button(
                "✅ Add This Meal to Today's Log",
                type="primary",
                use_container_width=True
            ):

                try:

                    save_meal(
                        profile_id=profile["id"],
                        food_name=predicted_food,
                        meal_type=meal_type,
                        quantity_grams=grams,
                        calories=actual_calories,
                        protein=actual_protein,
                        carbohydrates=actual_carbs,
                        fat=actual_fat
                    )

                    st.success(
                        f"✅ {meal_type} added successfully! "
                        f"{actual_calories:.0f} kcal added."
                    )

                    st.rerun()

                except Exception as e:

                    st.error(
                        f"Unable to save meal: {e}"
                    )

        else:

            st.warning(
                "Please save your fitness profile before adding meals."
            )

    else:

        st.warning(
            "Nutrition information is not available for this food."
        )

# =========================================================
# TODAY'S MEALS
# =========================================================

if profile:

    st.divider()
    st.markdown("### 🍽️ Today's Meal History")

    try:

        meals = get_today_meals(profile["id"])

        if meals:

            for meal in meals:

                food_name = (
                    meal["food_name"]
                    .replace("_", " ")
                    .title()
                )

                st.write(
                    f"**{meal['meal_type']}** • "
                    f"{food_name} • "
                    f"{meal['quantity_grams']:.0f} g • "
                    f"🔥 {meal['calories']:.0f} kcal"
                )

                st.caption(
                    f"Protein: {meal['protein']:.1f} g | "
                    f"Carbs: {meal['carbohydrates']:.1f} g | "
                    f"Fat: {meal['fat']:.1f} g"
                )

        else:

            st.info("No meals have been added today yet.")

    except Exception as e:

        st.warning(f"Unable to load today's meals: {e}")

# =========================================================
# PROJECT MODULES
# =========================================================

st.divider()

st.markdown("### 🚀 Project Modules")

m1, m2 = st.columns(2)

with m1:
    st.write("""
    👤 **Personal Profile**

    📊 **BMI, BMR & TDEE Calculation**

    📷 **Food Image Analysis**

    🥗 **Nutrition Recommendation**

    🎯 **Daily Calorie Tracking**
    """)

with m2:
    st.write("""
    🏋️ **Workout Recommendation**

    📈 **Progress Tracking**

    🤖 **Machine Learning Prediction**

    🧠 **Deep Learning Food Classification**

    🍽️ **Daily Meal Logging**
    """)

# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown(
    """
    <div class="footer">
    AI Fitness & Nutrition System<br>
    Powered by Machine Learning & Deep Learning
    </div>
    """,
    unsafe_allow_html=True
)
