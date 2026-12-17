# FitNourish AI
### AI-Powered Personalized Fitness, Nutrition and Health Recommendation System Using Machine Learning & Deep Learning

**An end-to-end Deep Learning research project for food image classification, nutritional analysis, and personalized fitness tracking.**

[**Live Application**](https://ai-fitness-nutrition-tracker.vercel.app) | [**Backend API**](https://ai-fitness-nutrition-tracker-production.up.railway.app/docs) | [**GitHub Repository**](https://github.com/HARI19092006/AI-Fitness-Nutrition-Tracker)

---

## 1. Project Overview

FitNourish AI is a Machine Learning and Deep Learning-based system developed to support personalized fitness, food recognition, and nutritional monitoring.

The primary research contribution focuses on **food image classification using an enhanced MobileNetV2 architecture integrated with the Convolutional Block Attention Module (CBAM)**.

The proposed model is trained on the Food-101 dataset to recognize food images across 101 categories. The predicted food class is mapped to nutritional information, including calories, proteins, carbohydrates, and fats.

To demonstrate its real-world applicability, the trained model is integrated into a full-stack web application that supports user authentication, personalized profiles, food image analysis, meal logging, and fitness progress tracking.

**Primary Domain:** Machine Learning, Deep Learning, Computer Vision

**Application Domain:** Artificial Intelligence in Healthcare, Fitness and Nutrition

---

## 2. Research Objectives

The major objectives of this research are:

- Develop a Deep Learning model for food image classification.
- Enhance feature representation using an attention mechanism.
- Apply transfer learning with MobileNetV2.
- Classify food images into 101 categories.
- Associate predicted food classes with nutritional information.
- Estimate personalized calorie requirements using BMI, BMR, and TDEE.
- Integrate the trained model into a practical web-based nutrition tracking system.
- Evaluate classification performance using standard Machine Learning metrics.

---

## 3. Proposed Deep Learning Model

### AE-MobileNetV2 + CBAM

The proposed architecture combines **MobileNetV2** with the **Convolutional Block Attention Module (CBAM)**.

MobileNetV2 is a lightweight convolutional neural network suitable for efficient image feature extraction.

CBAM enhances the feature representation using two attention mechanisms:

1. **Channel Attention:** Identifies important feature channels.
2. **Spatial Attention:** Highlights important spatial regions in feature maps.

These mechanisms help the network focus on relevant visual information during food image classification.

### Model Processing Pipeline

```text
Input Food Image
        |
        v
Image Preprocessing
(224 x 224 pixels)
        |
        v
MobileNetV2 Feature Extraction
        |
        v
CBAM Attention Mechanism
        |
        v
Feature Classification
        |
        v
Softmax Output
        |
        v
Predicted Food Category
        |
        v
Nutrition Data Lookup
        |
        v
Calories, Protein, Carbs, Fat
```

### Model Configuration

| Parameter | Configuration |
|---|---|
| Base Architecture | MobileNetV2 |
| Proposed Architecture | AE-MobileNetV2 + CBAM |
| Learning Method | Transfer Learning |
| Deep Learning Framework | TensorFlow / Keras |
| Dataset | Food-101 |
| Number of Classes | 101 |
| Input Image Size | 224 × 224 |
| Classification Output | Softmax |
| Task | Multiclass Food Image Classification |

---

## 4. Dataset

### Food-101 Dataset

The research uses the Food-101 dataset, a widely used benchmark for food image classification.

**Dataset Characteristics**

- Total food categories: 101
- Total images: 101,000
- Images per category: 1,000
- Application: Multiclass food image recognition

The dataset is used for model training and performance evaluation.

**Dataset Source:** [Food-101 Dataset](https://data.vision.ee.ethz.ch/cvl/datasets_extra/food-101/)

The trained model predicts food categories from uploaded images.

A separate nutrition database provides estimated nutritional values associated with the predicted category.

**Note:** Nutritional values are estimates and do not directly measure the actual nutritional composition of an uploaded meal.

---

## 5. Model Evaluation

Model performance is evaluated using the following metrics:

- Classification Accuracy
- Precision
- Recall
- F1-Score
- Training Loss
- Validation Loss

### Recorded Validation Results

| Metric | Result |
|---|---:|
| Validation Accuracy | 61.09% |
| Weighted Precision | 61.51% |
| Weighted Recall | 61.09% |
| Weighted F1-Score | 60.86% |
| Validation Images | 20,200 |
| Food Categories | 101 |

These values describe a recorded validation experiment. They are not independent benchmark results or a claim of clinical accuracy.

The repository also includes model evaluation scripts and experimental analysis files.

---

## 6. Key Features

### AI-Powered Food Recognition

- Upload food images.
- Classify food using the trained Deep Learning model.
- Display predicted food category and prediction confidence.
- Retrieve nutrition estimates for recognized foods.

### Personalized Health Profile

- User registration and secure login.
- Store personal fitness information.
- Calculate Body Mass Index (BMI).
- Estimate Basal Metabolic Rate (BMR).
- Estimate Total Daily Energy Expenditure (TDEE).
- Determine estimated daily calorie targets.

### Nutrition Tracking

- Record consumed meals.
- Monitor estimated calories and macronutrients.
- Track daily nutritional intake.
- Review previous meal records.

### Workout and Fitness Support

- Generate personalized workout suggestions.
- View fitness recommendations.
- Track daily progress.
- Monitor nutrition and fitness goals.

### Cloud-Based Application

- React-based web interface.
- FastAPI model inference backend.
- MySQL database.
- JWT-based user authentication.
- Public cloud deployment.

---

## 7. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Deep Learning | TensorFlow, Keras |
| Model Architecture | MobileNetV2 + CBAM |
| Computer Vision | Image preprocessing, CNN-based classification |
| Dataset | Food-101 |
| Backend | FastAPI |
| Frontend | React, JavaScript, Vite |
| Database | MySQL |
| Authentication | JWT |
| Backend Hosting | Railway |
| Frontend Hosting | Vercel |
| Version Control | Git, GitHub |

---

## 8. System Architecture

```text
                  USER
                   |
                   v
           React Web Interface
                   |
                   v
               FastAPI
                   |
          +--------+---------+
          |                  |
          v                  v
   Authentication      AI Prediction
          |                  |
          v                  v
     MySQL Database    AE-MobileNetV2
                             +
                            CBAM
                              |
                              v
                       Food Prediction
                              |
                              v
                       Nutrition Lookup
                              |
                              v
                       Results Dashboard
```

The backend manages user-related operations, prediction requests, and nutrition information.

The trained Deep Learning model is loaded by the backend and used for food image inference.

---

## 9. Project Structure

```text
AI-Fitness-Nutrition-Tracker/
|
|-- backend/
|   |-- main.py
|   |-- auth.py
|   |-- cbam_layer.py
|
|-- frontend/
|   |-- src/
|   |-- public/
|   |-- package.json
|
|-- models/
|   |-- proposed/
|       |-- ae_mobilenetv2.keras
|       |-- ae_class_names.json
|
|-- data/
|
|-- utils/
|   |-- database.py
|
|-- evaluation_results/
|
|-- nutrition_data.json
|-- evaluate_ae_model.py
|-- requirements.txt
|-- .python-version
|-- .gitignore
|-- README.md
```

Additional scripts are included for training, model comparison, dataset analysis, and evaluation.

---

## 10. Local Setup

### Prerequisites

- Python
- Node.js and npm
- MySQL Server
- Git
- A compatible environment for TensorFlow

### Clone Repository

```bash
git clone https://github.com/HARI19092006/AI-Fitness-Nutrition-Tracker.git
cd AI-Fitness-Nutrition-Tracker
```

### Set Up Python Environment

On Windows PowerShell:

```powershell
py -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Configure Backend Environment

Create a `.env` file in the project root.

```dotenv
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=your_mysql_user
DB_PASSWORD=your_mysql_password
DB_NAME=fitness_ai
JWT_SECRET_KEY=your_secure_random_secret
FRONTEND_ORIGINS=http://localhost:5173
```

Create the required MySQL schema using the project's database table definitions before running database-dependent features.

**Security:** Never commit `.env`, actual passwords, or JWT secrets to GitHub.

### Run FastAPI Backend

```powershell
.\venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8001
```

API documentation:

`http://127.0.0.1:8001/docs`

### Run React Frontend

```powershell
cd frontend
npm install
npm run dev
```

For Windows PowerShell systems where npm scripts are restricted, use:

```powershell
npm.cmd run dev
```

Open the local Vite URL displayed in the terminal.

---

## 11. Live Deployment

The project is deployed using a cloud-based architecture.

**Frontend — Vercel**

https://ai-fitness-nutrition-tracker.vercel.app

**Backend — Railway**

https://ai-fitness-nutrition-tracker-production.up.railway.app

**API Documentation**

https://ai-fitness-nutrition-tracker-production.up.railway.app/docs

**Database — Railway MySQL**

Stores user information, fitness profiles, and meal records.

Cloud service availability may depend on hosting limits and account configuration.

---

## 12. Research Publication

### Research Paper

**Title:** AI-Powered Personalized Fitness, Nutrition and Health Recommendation System Using ML/DL

**Journal:** International Journal of Innovative Research in Technology (IJIRT)

**Manuscript ID:** 209928

**Publication Status:** Accepted for Publishing

The research paper associated with this project has received acceptance for publication from IJIRT.

The final published paper URL, volume, issue, and publication details will be added after publication is completed.

**Journal Website:** https://ijirt.org/

---

## 13. Future Enhancements

Potential improvements include:

- Improved food classification accuracy through additional training.
- Better recognition of regional and Indian food categories.
- Food portion-size estimation from images.
- Expanded nutritional databases.
- More advanced personalized fitness recommendation models.
- Mobile application development.
- Improved real-time progress analysis.
- Model optimization for lower-memory deployment.

---

## 14. Disclaimer

This system is intended for educational, research, and general wellness purposes.

Food recognition predictions and nutritional information are estimates. They should not be treated as medical diagnoses, professional dietary prescriptions, or precise laboratory nutritional measurements.

---

## 15. Author

**Harish Kumar V**

B.Tech — Computer Science and Engineering

**Research Areas:** Machine Learning, Deep Learning, Computer Vision, Artificial Intelligence

**GitHub:** https://github.com/HARI19092006

---

**FitNourish AI — Combining Deep Learning Research with Practical Personalized Nutrition and Fitness Tracking.**
