# FitNourish AI

### AI-Powered Food Recognition and Nutrition Tracking Using MobileNetV2 and CBAM

**A Machine Learning and Deep Learning research project focused on food image classification, nutrition estimation, and meal tracking.**

[Live Application](https://ai-fitness-nutrition-tracker.vercel.app) | [API Documentation](https://ai-fitness-nutrition-tracker-production.up.railway.app/docs) | [GitHub Repository](https://github.com/HARI19092006/AI-Fitness-Nutrition-Tracker)

**Research Paper:** Accepted for Publication in IJIRT | **Manuscript ID:** 209928

---

## 1. Project Overview

FitNourish AI is an academic Machine Learning and Deep Learning project developed to explore the use of computer vision in food recognition and nutritional monitoring.

The main research focus is a food image classification approach based on **MobileNetV2 integrated with the Convolutional Block Attention Module (CBAM)**.

The system uses the Food-101 dataset, containing 101 food categories, to train and evaluate the classification model. Predicted food categories are associated with a local nutritional database to estimate calories, protein, carbohydrates, and fat.

To demonstrate its practical application, the trained model is integrated into a web-based system developed using React, FastAPI, TensorFlow/Keras, and MySQL.

The application provides food image recognition, portion-based nutritional estimation, meal logging, and daily nutrition tracking.

**Primary Research Domain:** Machine Learning, Deep Learning, Computer Vision

**Application Domain:** Food Recognition, Nutrition Estimation, Digital Wellness

**Project Type:** Academic Research and Full-Stack ML Deployment

---

## 2. Research Publication

This project is associated with an academic research paper examining food image classification and its integration into a nutrition tracking application.

### Research Paper Details

**Title:** An AI-Powered Food Recognition and Nutrition Tracking System Using MobileNetV2 and CBAM

**Journal:** International Journal of Innovative Research in Technology (IJIRT)

**Manuscript ID:** 209928

**Publication Status:** Accepted for Publication

**Journal Website:** [https://ijirt.org/](https://ijirt.org/)

### Research Authors

- Deepakram P
- Harish Kumar V
- Srinanthan S

**Research Guide and Co-author:**

Dr. A. Ranjith Kumar
Associate Professor
Department of Computer Science and Engineering
SRM Institute of Science and Technology, Ramapuram, Chennai

### About the Research

The research investigates an end-to-end workflow combining food image classification, portion-based nutritional estimation, and daily meal aggregation.

The study describes:

- MobileNetV2-based feature extraction.
- Integration of CBAM attention mechanisms.
- Food-101 multiclass image classification.
- Transfer learning and image preprocessing.
- Classification evaluation using accuracy, precision, recall, and F1-score.
- Nutrient estimation using a local nutrition mapping.
- Integration of the trained model with a web application.

The paper also discusses experimental limitations, including differences between recorded training and evaluation runs and the need for consistent model checkpoints and preprocessing configurations.

**Publication Note:** The manuscript has been accepted for publishing. The official article link, volume, issue, and other publication details will be added after publication is confirmed.

---

## 3. Research Objectives

The objectives of this research are:

1. Develop a Deep Learning approach for multiclass food image recognition.
2. Use transfer learning with the MobileNetV2 architecture.
3. Integrate CBAM attention for feature refinement.
4. Classify food images across 101 Food-101 categories.
5. Evaluate classification performance using standard metrics.
6. Associate predicted food labels with nutritional information.
7. Estimate nutrient values based on a user-entered portion.
8. Demonstrate model inference through a web-based application.
9. Maintain meal records and aggregate daily nutritional intake.

---

## 4. Proposed Deep Learning Model

### MobileNetV2 + CBAM

The proposed approach combines MobileNetV2 with the Convolutional Block Attention Module.

**MobileNetV2** is a lightweight convolutional neural network architecture that uses inverted residual blocks and linear bottlenecks for efficient feature extraction.

**CBAM** refines feature maps through two sequential attention mechanisms:

- **Channel Attention:** Emphasizes informative feature channels.
- **Spatial Attention:** Highlights relevant spatial regions within feature maps.

This architecture is used for food image classification.

Some project artifacts refer to the model as **AE-MobileNetV2 + CBAM**. The research paper uses **MobileNetV2-CBAM** as a general description of the approach. The available experiments do not establish that all saved checkpoints and runs use identical configurations.

### Model Processing Pipeline

```text
Input Food Image
        |
        v
Image Validation
        |
        v
RGB Conversion and Resizing
(224 x 224)
        |
        v
Model-Compatible Preprocessing
        |
        v
MobileNetV2 Feature Extraction
        |
        v
CBAM Attention
(Channel + Spatial)
        |
        v
101-Class Classification
        |
        v
Softmax Prediction
        |
        v
Predicted Food Category
        |
        v
Nutrition Data Lookup
        |
        v
Portion-Based Nutrient Estimate
```

### Model Configuration

| Parameter           | Configuration            |
| ------------------- | ------------------------ |
| Base Architecture   | MobileNetV2              |
| Attention Mechanism | CBAM                     |
| Project Model Label | AE-MobileNetV2 + CBAM    |
| Learning Approach   | Transfer Learning        |
| Framework           | TensorFlow / Keras       |
| Dataset             | Food-101                 |
| Classes             | 101                      |
| Image Resolution    | 224 × 224                |
| Classification Type | Multiclass               |
| Output              | Food category prediction |

The paper does not report a controlled MobileNetV2-only ablation experiment. Therefore, the recorded results should not be interpreted as proof of an independent accuracy improvement caused by CBAM.

---

## 5. Dataset and Preprocessing

### Food-101 Dataset

Food-101 is a public image classification dataset containing 101 food categories.

**Dataset Details**

| Parameter                  |     Value |
| -------------------------- | --------: |
| Total Images               |   101,000 |
| Food Categories            |       101 |
| Images per Category        |     1,000 |
| Recorded Training Images   |    80,800 |
| Recorded Validation Images |    20,200 |
| Training Split             |       80% |
| Validation Split           |       20% |
| Input Resolution           | 224 × 224 |

**Dataset Source:** [https://data.vision.ee.ethz.ch/cvl/datasets_extra/food-101/](https://data.vision.ee.ethz.ch/cvl/datasets_extra/food-101/)

The project's recorded 80:20 split differs from the original Food-101 benchmark partition. Therefore, the reported validation performance should not be directly compared with published Food-101 benchmark test results.

### Image Preprocessing

The documented image processing workflow includes:

- Input image validation.
- RGB image conversion.
- Resizing images to 224 × 224 pixels.
- Model-compatible preprocessing.
- Training-time image augmentation.
- Class label mapping.
- Neural network inference.

For reproducible results, training and inference must use compatible preprocessing, checkpoint selection, and class ordering.

---

## 6. Experimental Results and Evaluation

The research paper reports one evaluation run on 20,200 validation images.

### Recorded Validation Results

| Metric                  | Recorded Value |
| ----------------------- | -------------: |
| Validation Images       |         20,200 |
| Food Categories         |            101 |
| Classification Accuracy |         61.09% |
| Weighted Precision      |         61.51% |
| Weighted Recall         |         61.09% |
| Weighted F1-Score       |         60.86% |

These are the values documented for one validation experiment. They are not an independently verified benchmark result or a guarantee of real-world classification accuracy.

### Separate Training History

A separate five-epoch training history records:

- Epoch 4 validation accuracy: approximately 48.03%.
- Epoch 5 validation accuracy: approximately 47.78%.

The available project record does not establish that the separate training history and the 61.09% evaluation result used the same checkpoint and preprocessing configuration.

For this reason, they are reported separately rather than combined as a single performance history.

### Evaluation Metrics

The model is assessed using:

- Accuracy
- Precision
- Recall
- F1-score
- Training and validation accuracy
- Training and validation loss

### Evaluation Limitations

The current documented evaluation does not include:

- A controlled comparison isolating CBAM's effect.
- Per-class classification metrics.
- A documented confusion matrix.
- An independently evaluated held-out test set.
- Measured performance on diverse real-world user images.

These areas remain important opportunities for further research.

---

## 7. Nutrition Estimation Method

After classification, the predicted food name is used to retrieve nutritional information from a local JSON mapping.

The application estimates nutritional values based on the portion entered by the user.

### Portion-Based Calculation

```text
Estimated Nutrient =
Reference Nutrient × (User Portion / Reference Portion)
```

For example, if the reference nutritional value is 200 kcal per 100 g, a user-entered portion of 150 g produces an estimated value of 300 kcal.

The nutrition mapping includes:

- Calories
- Protein
- Carbohydrates
- Fat

**Important:** The model predicts a food category, not the actual weight, exact recipe, ingredients, or nutritional composition of an uploaded image.

Nutritional values depend on the selected food label and reference records.

---

## 8. Application Features

The trained ML model is integrated into a full-stack application to demonstrate practical use.

### AI Food Recognition

- Upload a food image.
- Predict a food category using the trained model.
- View predicted class and available confidence scores.
- Retrieve associated nutritional information.

### User Authentication and Profile

- User registration and login.
- JWT-based authentication.
- Individual user accounts.
- Profile information management.

### Nutrition Tracking

- View estimated nutritional values.
- Enter portion quantities.
- Save meal records.
- Monitor daily calorie and macronutrient intake.
- Review meal history.

### Fitness and Wellness Interface

The wider FitNourish AI application also includes fitness-oriented interface modules such as personal profiles, workout planning, and progress tracking.

These application features are separate from the experimentally evaluated food classification model. The research paper does not establish clinical validation of fitness recommendations or personalized exercise planning.

---

## 9. Technology Stack

| Component            | Technology                     |
| -------------------- | ------------------------------ |
| Programming Language | Python                         |
| Deep Learning        | TensorFlow, Keras              |
| Base Model           | MobileNetV2                    |
| Attention Mechanism  | CBAM                           |
| Computer Vision      | CNN-based Image Classification |
| Dataset              | Food-101                       |
| Model Serving        | FastAPI                        |
| Frontend             | React, JavaScript, Vite        |
| Database             | MySQL                          |
| Authentication       | JWT                            |
| Frontend Deployment  | Vercel                         |
| Backend Deployment   | Railway                        |
| Version Control      | Git and GitHub                 |

---

## 10. System Architecture

```text
                 USER
                  |
                  v
           React + Vite
            Web Interface
                  |
                  v
             FastAPI API
                  |
          +-------+-------+
          |               |
          v               v
     Authentication   Food Prediction
          |               |
          v               v
     MySQL Database   TensorFlow/Keras
                          |
                          v
                    MobileNetV2 + CBAM
                          |
                          v
                    Predicted Food
                          |
                          v
                    Nutrition Mapping
                          |
                          v
                    Portion-Based Estimate
                          |
                          v
                    Meal Tracking
                          |
                          v
                    MySQL Database
```

The frontend manages user interactions, while FastAPI provides the model inference, nutrition lookup, and meal tracking services.

MySQL stores application records, and TensorFlow/Keras is used for classifier inference.

---

## 11. Repository Structure

```text
AI-Fitness-Nutrition-Tracker/
|
|-- backend/
|   |-- main.py
|   |-- auth.py
|
|-- frontend/
|   |-- src/
|   |-- public/
|   |-- package.json
|
|-- models/
|   |-- proposed/
|
|-- data/
|
|-- utils/
|
|-- research/
|   |-- training/
|   |   |-- train_proposed.py
|   |   |-- train_proposed_no_lambda.py
|   |
|   |-- evaluation/
|   |   |-- evaluate_model.py
|   |   |-- evaluate_ae_model.py
|   |   |-- compare_models.py
|   |   |-- check_model.py
|   |
|   |-- analysis/
|       |-- dataset_analysis.py
|       |-- plot_ae_history.py
|
|-- nutrition.py
|-- nutrition_data.json
|-- predict.py
|-- requirements.txt
|-- .python-version
|-- .gitignore
|-- README.md
```

### Research Scripts

**Training:** Scripts for preparing and training the proposed Deep Learning model.

**Evaluation:** Scripts for checking trained models, calculating evaluation metrics, and comparing model outputs.

**Analysis:** Scripts related to dataset analysis and visualization of training history.

The research scripts are preserved for academic analysis. Some scripts may require local datasets, model artifacts, or path adjustments when run independently.

---

## 12. Local Setup and Installation

### Prerequisites

- Python compatible with the project dependencies
- Node.js and npm
- MySQL Server
- Git
- TensorFlow-compatible environment

### Clone the Repository

```bash
git clone https://github.com/HARI19092006/AI-Fitness-Nutrition-Tracker.git
cd AI-Fitness-Nutrition-Tracker
```

### Create Python Virtual Environment

For Windows PowerShell:

```powershell
py -m venv venv
```

### Install Python Dependencies

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Configure Environment Variables

Create a `.env` file in the project root with the appropriate local values.

```dotenv
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=your_mysql_user
DB_PASSWORD=your_mysql_password
DB_NAME=fitness_ai
JWT_SECRET_KEY=your_secure_random_secret
FRONTEND_ORIGINS=http://localhost:5173
```

Configure the required MySQL tables and model files for your environment.

**Security:** Do not commit `.env`, real database passwords, authentication secrets, or personal user information.

### Start the FastAPI Backend

```powershell
.\venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8001
```

Local API documentation:

[http://127.0.0.1:8001/docs](http://127.0.0.1:8001/docs)

### Start the React Frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

If PowerShell blocks npm scripts, use:

```powershell
npm.cmd run dev
```

Configure the frontend API URL for the local backend as required by the Vite application, then open the URL displayed by the development server.

---

## 13. Live Deployment

The project includes a publicly accessible web implementation.

### Frontend

**Platform:** Vercel

[https://ai-fitness-nutrition-tracker.vercel.app](https://ai-fitness-nutrition-tracker.vercel.app)

### Backend

**Platform:** Railway

[https://ai-fitness-nutrition-tracker-production.up.railway.app](https://ai-fitness-nutrition-tracker-production.up.railway.app)

### API Documentation

[https://ai-fitness-nutrition-tracker-production.up.railway.app/docs](https://ai-fitness-nutrition-tracker-production.up.railway.app/docs)

### Cloud Database

**Platform:** Railway MySQL

The cloud database supports application records such as user accounts, profiles, and logged meals.

Deployment availability and performance depend on the hosting environment and service limits.

---

## 14. Research Limitations

The research presents a functional prototype, but several limitations remain:

1. Similar-looking food categories may be misclassified.
2. The recorded validation accuracy does not establish reliable identification across all real-world conditions.
3. Nutritional values depend on a local mapping and user-entered portion quantities.
4. Image classification does not determine exact meal weight.
5. The system does not identify recipe ingredients or cooking methods.
6. A controlled CBAM ablation study has not been reported.
7. Separate training and evaluation runs require standardized checkpoints and preprocessing for reproducibility.
8. The existing research does not include a clinical validation or user acceptance study.

These limitations guide future experimentation and development.

---

## 15. Future Research and Enhancements

Planned research directions include:

- Standardizing final checkpoints and inference preprocessing.
- Performing controlled MobileNetV2 and MobileNetV2-CBAM comparisons.
- Evaluating performance on a held-out test set.
- Generating per-class classification reports and confusion matrices.
- Improving recognition of Indian and regional foods.
- Expanding nutritional mapping coverage.
- Supporting user correction of inaccurate predictions.
- Investigating food portion estimation.
- Evaluating images captured under different real-world conditions.
- Optimizing model size and deployment performance.
- Developing and evaluating additional personalized fitness features.

---

## 16. Academic and Research Acknowledgment

This work was developed in the Department of Computer Science and Engineering at SRM Institute of Science and Technology, Ramapuram, Chennai.

We acknowledge **Dr. A. Ranjith Kumar**, Associate Professor, for his academic guidance and support throughout the project.

The research integrates deep learning-based image classification with a practical nutrition tracking workflow.

---

## 17. Disclaimer

FitNourish AI is intended for educational, academic research, and general wellness purposes.

Classification outputs and nutritional estimates may contain inaccuracies. The application is not intended to replace professional medical, nutritional, or dietary advice.

---
## 18. Project Contributors

### Project Lead & Lead ML Researcher

**Harish Kumar V**  
*Project Lead | Lead ML Researcher | Full-Stack Developer*

Led the end-to-end development and research implementation of FitNourish AI, from model experimentation to deployment of the complete application.

**Key Contributions:**
- Project conceptualization, planning, and technical architecture.
- Food-101 dataset preparation and preprocessing.
- MobileNetV2 + CBAM model development, training, and evaluation.
- Research methodology, experimentation, analysis, and paper preparation.
- Nutrition estimation and food recognition integration.
- FastAPI backend development and MySQL database integration.
- React frontend development and user authentication.
- Deployment and integration using Railway, Vercel, and GitHub.

### Research Team Members

- **Deepakram P** — Research Team Member
- **Srinanthan S** — Research Team Member

### Academic Guide & Research Co-author

**Dr. A. Ranjith Kumar**  
Associate Professor  
Department of Computer Science and Engineering  
SRM Institute of Science and Technology, Ramapuram, Chennai

### Research Paper Authors

Deepakram P · A. Ranjith Kumar · Harish Kumar V · Srinanthan S

---

**Project Repository:** https://github.com/HARI19092006/AI-Fitness-Nutrition-Tracker

**Live Application:** https://ai-fitness-nutrition-tracker.vercel.app
