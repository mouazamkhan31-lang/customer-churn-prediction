# Customer Churn Prediction & Business Intelligence

An end-to-end Machine Learning project for predicting customer churn, identifying high-risk customers, analyzing churn patterns, and providing business intelligence through an interactive Streamlit dashboard.

## 📌 Project Overview

Customer churn is an important business problem because losing existing customers can directly affect revenue and business growth.

This project uses the Telco Customer Churn dataset to:

* Analyze customer behavior
* Clean and preprocess customer data
* Create meaningful customer features
* Train multiple Machine Learning models
* Compare model performance
* Select the best-performing model
* Predict individual customer churn probability
* Classify customers into LOW, MEDIUM, and HIGH risk
* Identify high-risk customers
* Estimate revenue at risk
* Display important churn-influencing features
* Provide an interactive Business Intelligence dashboard

## 🎯 Objectives

The main objectives of this project are:

1. Understand customer characteristics and churn patterns.
2. Prepare the dataset for Machine Learning.
3. Engineer useful business-oriented features.
4. Train and compare multiple classification models.
5. Select the best model using evaluation metrics.
6. Predict the probability of customer churn.
7. Identify customers requiring retention attention.
8. Present results through an interactive Streamlit dashboard.

## 📊 Dataset

The project uses the Telco Customer Churn dataset.

### Dataset Size

* Customers: 7,043
* Original Features: 21
* Final Dataset Features: 26

### Target Variable

`Churn`

* `No` → Customer stayed
* `Yes` → Customer churned

### Churn Distribution

* No Churn: 5,174 customers
* Churn: 1,869 customers
* Churn Rate: 26.54%

## 🧹 Data Preprocessing

The following preprocessing steps were performed:

* Loaded the dataset using Pandas
* Checked data types
* Checked missing values
* Checked duplicate rows
* Converted `TotalCharges` to numeric
* Handled missing values created during conversion
* Encoded the target variable
* Separated numerical and categorical features
* Applied appropriate preprocessing using a Scikit-learn pipeline
* Split the data into training and testing sets

### Train/Test Split

* Training samples: 5,634
* Testing samples: 1,409

## ⚙️ Feature Engineering

Several additional features were created to improve the analysis and prediction process.

### AverageMonthlySpend

Estimates the customer's average monthly spending using total charges and tenure.

### ServiceCount

Counts the number of subscribed services for each customer.

### HasTechSupport

Binary feature indicating whether the customer has technical support.

### TenureGroup

Customers are grouped into:

* 0–12 Months
* 13–24 Months
* 25–48 Months
* 49–72 Months

### ChurnTarget

The original Churn variable was converted into a numerical target:

* `No` → 0
* `Yes` → 1

## 🤖 Machine Learning Models

Four classification models were trained and evaluated:

1. Logistic Regression
2. Decision Tree
3. Random Forest
4. Gradient Boosting

## 📈 Model Performance

| Model               | Accuracy | Precision | Recall | F1 Score | ROC-AUC |
| ------------------- | -------: | --------: | -----: | -------: | ------: |
| Logistic Regression |   0.8020 |    0.6568 | 0.5321 |   0.5879 |  0.8420 |
| Decision Tree       |   0.7899 |    0.6364 | 0.4866 |   0.5515 |  0.8337 |
| Random Forest       |   0.7942 |    0.6382 | 0.5187 |   0.5723 |  0.8388 |
| Gradient Boosting   |   0.8020 |    0.6667 | 0.5080 |   0.5766 |  0.8443 |

## 🏆 Selected Model

Gradient Boosting was selected as the final model because it achieved the highest ROC-AUC score among the tested models.

**ROC-AUC: 0.8443**

The trained model is saved as:

`models/churn_model.pkl`

## 🔎 Feature Importance

The model identified several important factors associated with customer churn.

The most influential features included:

1. Month-to-month Contract
2. Tenure
3. Fiber optic Internet Service
4. Total Charges
5. Online Security
6. Tech Support
7. Monthly Charges
8. Average Monthly Spend
9. Electronic Check Payment Method
10. Multiple Lines

The feature importance analysis is included in the Streamlit dashboard.

## 🚦 Customer Risk Prediction

The final system generates a churn probability for customers and assigns a risk category.

### Risk Levels

* **LOW:** Churn probability below 40%
* **MEDIUM:** Churn probability from 40% to below 70%
* **HIGH:** Churn probability of 70% or above

The dashboard also identifies the highest-risk customers and estimates the monthly and annual revenue associated with high-risk customers.

## 📊 Streamlit Dashboard

The project includes an interactive Streamlit dashboard with the following sections:

### Executive Overview

Displays:

* Total customers
* Churned customers
* Current churn rate
* Monthly revenue
* High-risk customers
* Medium-risk customers
* Low-risk customers
* Revenue at risk

### Customer Analysis

Provides:

* Contract distribution
* Internet service distribution
* Customer filtering
* Customer data explorer

### Churn Analysis

Analyzes churn according to:

* Contract type
* Tenure group
* Internet service
* Payment method
* Technical support
* Online security
* Monthly charges

### Risk Analysis

Displays:

* Risk distribution
* High-risk customers
* Revenue at risk
* Highest-risk customer table

### Model Performance

Displays:

* Model comparison
* Accuracy
* Precision
* Recall
* F1 Score
* ROC-AUC
* Best model

### Prediction

Allows users to enter customer information and receive:

* Churn probability
* Risk level
* Visual probability indicator
* Recommended business action

## 🛠️ Technologies Used

* Python
* Pandas
* NumPy
* Scikit-learn
* Streamlit
* Matplotlib
* Joblib

## 📁 Project Structure

```text
customer-churn-project/
│
├── data/
│   ├── raw/
│   │   └── telco_customer_churn.csv
│   │
│   └── processed/
│
├── models/
│   └── churn_model.pkl
│
├── notebooks/
│   └── data_cleaning.ipynb
│
├── dashboard/
│   └── app.py
│
├── README.md
│
└── requirements.txt
```

## ▶️ How to Run the Project

### 1. Clone or download the project

Open the project folder in VS Code.

### 2. Install dependencies

Run:

```bash
pip install -r requirements.txt
```

### 3. Start the Streamlit dashboard

Open the terminal inside the project folder and run:

```bash
streamlit run dashboard/app.py
```

### 4. Open the dashboard

Streamlit will provide a local browser address. Open that address in your browser.

## 💾 Model File

The trained Gradient Boosting model is stored at:

```text
models/churn_model.pkl
```

The model is used by the Streamlit dashboard for customer churn prediction.

## 📌 Business Insights

The analysis indicates that customer contract type is an important factor associated with churn.

Customers with month-to-month contracts represent an important churn-risk segment.

Other important factors include:

* Customer tenure
* Internet service type
* Monthly charges
* Total charges
* Online security
* Technical support
* Payment method

These insights can help businesses design targeted customer retention strategies.

## 🚀 Future Improvements

Possible future improvements include:

* Hyperparameter tuning
* Cross-validation
* Advanced ensemble models
* Model explainability using SHAP
* Automated retention recommendations
* Database integration
* Customer-level alerts
* Cloud deployment
* Automated model retraining
* Real-time prediction API

## 👨‍💻 Project Summary

This project demonstrates a complete Machine Learning workflow from data cleaning and exploratory analysis to feature engineering, model training, evaluation, prediction, and deployment through an interactive Streamlit Business Intelligence dashboard.

The final system can help businesses identify customers who are more likely to churn and prioritize retention efforts accordingly.

## 👨‍💻 Author

**Mouazzam Raza**

Machine Learning & AI Project
Customer Churn Prediction & Business Intelligence
