import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()


def create_connection():

    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        
        database="fitness_ai"
    )

    return connection


def create_profile_table():

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS profiles (

            id INT AUTO_INCREMENT PRIMARY KEY,

            name VARCHAR(100) NOT NULL,

            age INT,

            gender VARCHAR(20),

            height FLOAT,

            weight FLOAT,

            activity VARCHAR(50),

            goal VARCHAR(50),

            food_preference VARCHAR(50),

            sleep_hours FLOAT,

            water_intake FLOAT,

            workout_frequency INT,

            bmi FLOAT,

            bmr FLOAT,

            tdee FLOAT,

            calorie_target FLOAT,

            protein_target FLOAT

        )
    """)

    connection.commit()

    cursor.close()
    connection.close()


def save_profile(
    name,
    age,
    gender,
    height,
    weight,
    activity,
    goal,
    food_preference,
    sleep_hours,
    water_intake,
    workout_frequency,
    bmi,
    bmr,
    tdee,
    calorie_target,
    protein_target
):

    connection = create_connection()
    cursor = connection.cursor()

    query = """
        INSERT INTO profiles
        (
            name,
            age,
            gender,
            height,
            weight,
            activity,
            goal,
            food_preference,
            sleep_hours,
            water_intake,
            workout_frequency,
            bmi,
            bmr,
            tdee,
            calorie_target,
            protein_target
        )
        VALUES
        (
            %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s,
            %s
        )
    """

    values = (
        name,
        age,
        gender,
        height,
        weight,
        activity,
        goal,
        food_preference,
        sleep_hours,
        water_intake,
        workout_frequency,
        bmi,
        bmr,
        tdee,
        calorie_target,
        protein_target
    )

    try:

        cursor.execute(query, values)

        connection.commit()

        profile_id = cursor.lastrowid

        return profile_id

    except mysql.connector.Error as error:

        connection.rollback()

        raise error

    finally:

        cursor.close()
        connection.close()


# =========================================
# Get Latest Saved Profile
# =========================================

def get_latest_profile():

    connection = create_connection()

    cursor = connection.cursor(
        dictionary=True
    )

    query = """
        SELECT
            id,
            name,
            age,
            gender,
            height,
            weight,
            activity,
            goal,
            food_preference,
            sleep_hours,
            water_intake,
            workout_frequency,
            bmi,
            bmr,
            tdee,
            calorie_target,
            protein_target

        FROM profiles

        ORDER BY id DESC

        LIMIT 1
    """

    try:

        cursor.execute(query)

        profile = cursor.fetchone()

        return profile

    finally:

        cursor.close()
        connection.close()


# =========================================
# Create Meal Logs Table
# =========================================

def create_meal_logs_table():

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS meal_logs (

            id INT AUTO_INCREMENT PRIMARY KEY,

            profile_id INT NOT NULL,

            food_name VARCHAR(100) NOT NULL,

            meal_type VARCHAR(30) NOT NULL,

            quantity_grams FLOAT NOT NULL,

            calories FLOAT NOT NULL,

            protein FLOAT DEFAULT 0,

            carbohydrates FLOAT DEFAULT 0,

            fat FLOAT DEFAULT 0,

            meal_date DATE NOT NULL,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (profile_id)
                REFERENCES profiles(id)
                ON DELETE CASCADE

        )
    """)

    connection.commit()

    cursor.close()
    connection.close()



def save_meal(
    profile_id,
    food_name,
    meal_type,
    quantity_grams,
    calories,
    protein=0,
    carbohydrates=0,
    fat=0
):

    connection = create_connection()
    cursor = connection.cursor()

    query = """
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
        VALUES
        (
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            CURDATE()
        )
    """

    values = (
        profile_id,
        food_name,
        meal_type,
        quantity_grams,
        calories,
        protein,
        carbohydrates,
        fat
    )

    try:

        # Debug information
        print("\nSaving meal to database...")
        print("Profile ID:", profile_id)
        print("Food:", food_name)
        print("Meal Type:", meal_type)
        print("Quantity:", quantity_grams)
        print("Calories:", calories)
        print("Protein:", protein)
        print("Carbohydrates:", carbohydrates)
        print("Fat:", fat)

        cursor.execute(query, values)

        connection.commit()

        meal_id = cursor.lastrowid

        print("Meal saved successfully!")
        print("Meal ID:", meal_id)

        return meal_id

    except mysql.connector.Error as error:

        connection.rollback()

        print("\nDatabase Error:")
        print(error)

        raise error

    finally:

        cursor.close()
        connection.close()


# =========================================
# Get Today's Meal Logs
# =========================================

def get_today_meals(profile_id):

    connection = create_connection()

    cursor = connection.cursor(
        dictionary=True
    )

    query = """
        SELECT
            id,
            food_name,
            meal_type,
            quantity_grams,
            calories,
            protein,
            carbohydrates,
            fat,
            meal_date,
            created_at

        FROM meal_logs

        WHERE profile_id = %s

        AND meal_date = CURDATE()

        ORDER BY created_at DESC
    """

    try:

        cursor.execute(
            query,
            (profile_id,)
        )

        meals = cursor.fetchall()

        return meals

    finally:

        cursor.close()
        connection.close()


# =========================================
# Get Today's Total Calories
# =========================================

def get_today_calories(profile_id):

    connection = create_connection()
    cursor = connection.cursor()

    query = """
        SELECT
            COALESCE(
                SUM(calories),
                0
            )

        FROM meal_logs

        WHERE profile_id = %s

        AND meal_date = CURDATE()
    """

    try:

        cursor.execute(
            query,
            (profile_id,)
        )

        result = cursor.fetchone()

        return float(result[0])

    finally:

        cursor.close()
        connection.close()


# =========================================
# Get Today's Nutrition Totals
# =========================================

def get_today_nutrition(profile_id):

    connection = create_connection()

    cursor = connection.cursor()

    query = """
        SELECT

            COALESCE(SUM(calories), 0),

            COALESCE(SUM(protein), 0),

            COALESCE(SUM(carbohydrates), 0),

            COALESCE(SUM(fat), 0)

        FROM meal_logs

        WHERE profile_id = %s

        AND meal_date = CURDATE()
    """

    try:

        cursor.execute(
            query,
            (profile_id,)
        )

        result = cursor.fetchone()

        return {
            "calories": float(result[0]),
            "protein": float(result[1]),
            "carbohydrates": float(result[2]),
            "fat": float(result[3])
        }

    finally:

        cursor.close()
        connection.close()


# =========================================
# Create All Required Tables
# =========================================

def create_all_tables():

    create_profile_table()

    create_meal_logs_table()

    print("\n=========================================")
    print("All database tables are ready!")
    print("=========================================")