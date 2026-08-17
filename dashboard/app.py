import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

load_dotenv()


# ==========================================================
# PAGE CONFIG
# ==========================================================

st.set_page_config(
    page_title="Customer Churn BI Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown("""
<style>

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

.main-title {
    font-size: 2.6rem;
    font-weight: 800;
    margin-bottom: 0.2rem;
}

.subtitle {
    color: #94a3b8;
    font-size: 1.05rem;
    margin-bottom: 2rem;
}

.section-title {
    font-size: 1.7rem;
    font-weight: 700;
    margin-top: 1rem;
    margin-bottom: 1rem;
}

/* Metric cards */
[data-testid="stMetric"] {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    padding: 18px;
    border-radius: 14px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}

/* Metric labels */
[data-testid="stMetricLabel"] {
    color: #475569 !important;
    font-weight: 600;
}

/* Metric values */
[data-testid="stMetricValue"] {
    color: #111827 !important;
    font-weight: 800;
}

/* Metric delta */
[data-testid="stMetricDelta"] {
    color: #475569 !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    border-right: 1px solid #334155;
}

.info-box {
    background-color: #1e293b;
    color: #f8fafc;
    border-left: 4px solid #3b82f6;
    padding: 15px;
    border-radius: 8px;
    margin-bottom: 15px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================================
# PROJECT PATHS
# ==========================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

MODEL_PATH = PROJECT_ROOT / "models" / "churn_model.pkl"
DATA_PATH = PROJECT_ROOT / "data" / "raw" / "telco_customer_churn.csv"


# ==========================================================
# MYSQL DATABASE CONNECTION
# ==========================================================

@st.cache_resource
def get_mysql_connection():

    try:
        connection = mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "localhost"),
            port=int(os.getenv("MYSQL_PORT", "3306")),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD"),
            database=os.getenv("MYSQL_DATABASE", "customer_churn")
        )

        if connection.is_connected():
            return connection

        return None

    except Exception:
        return None


# ==========================================================
# LOAD MODEL
# ==========================================================

@st.cache_resource
def load_model():

    if not MODEL_PATH.exists():
        st.error(
            f"Model file not found:\n{MODEL_PATH}"
        )
        st.stop()

    return joblib.load(MODEL_PATH)


# ==========================================================
# LOAD DATA
# ==========================================================

@st.cache_data
def load_data():

    # ------------------------------------------------------
    # TRY MYSQL FIRST
    # ------------------------------------------------------

    connection = get_mysql_connection()

    if connection is not None:

        try:

            query = """
                SELECT *
                FROM telco_customer_churn
            """

            df = pd.read_sql(
                query,
                connection
            )

            connection.close()

        except Exception:

            # If MySQL fails, use CSV
            df = pd.read_csv(DATA_PATH)

    else:

        # --------------------------------------------------
        # STREAMLIT CLOUD FALLBACK
        # --------------------------------------------------

        if not DATA_PATH.exists():

            st.error(
                f"Dataset not found:\n{DATA_PATH}"
            )

            st.stop()

        df = pd.read_csv(DATA_PATH)

    # ======================================================
    # DATA CLEANING
    # ======================================================

    # Convert TotalCharges to numeric
    df["TotalCharges"] = pd.to_numeric(
        df["TotalCharges"],
        errors="coerce"
    )

    # Fill missing TotalCharges
    df["TotalCharges"] = df["TotalCharges"].fillna(
        df["TotalCharges"].median()
    )

    # ======================================================
    # FEATURE ENGINEERING
    # ======================================================

    # Average Monthly Spend
    df["AverageMonthlySpend"] = np.where(
        df["tenure"] > 0,
        df["TotalCharges"] / df["tenure"],
        df["MonthlyCharges"]
    )

    # ------------------------------------------------------
    # Service Count
    # ------------------------------------------------------

    service_columns = [
        "PhoneService",
        "MultipleLines",
        "OnlineSecurity",
        "OnlineBackup",
        "DeviceProtection",
        "TechSupport",
        "StreamingTV",
        "StreamingMovies"
    ]

    df["ServiceCount"] = sum(
        (df[col] == "Yes").astype(int)
        for col in service_columns
        if col in df.columns
    )

    # ------------------------------------------------------
    # Technical Support Flag
    # ------------------------------------------------------

    if "TechSupport" in df.columns:

        df["HasTechSupport"] = (
            df["TechSupport"] == "Yes"
        ).astype(int)

    else:

        df["HasTechSupport"] = 0

    # ------------------------------------------------------
    # Tenure Group
    # ------------------------------------------------------

    df["TenureGroup"] = pd.cut(
        df["tenure"],
        bins=[-1, 12, 24, 48, 72],
        labels=[
            "0-12 Months",
            "13-24 Months",
            "25-48 Months",
            "49-72 Months"
        ]
    )

    return df


# ==========================================================
# LOAD EVERYTHING
# ==========================================================

model = load_model()
df = load_data()


# ==========================================================
# GENERATE PREDICTIONS FOR ALL CUSTOMERS
# ==========================================================

@st.cache_data
def generate_predictions(_model, data):

    prediction_features = data.drop(
        columns=["customerID", "Churn"],
        errors="ignore"
    )

    probabilities = _model.predict_proba(
        prediction_features
    )[:, 1]

    result = data.copy()

    result["ChurnProbability"] = probabilities

    result["RiskLevel"] = pd.cut(
        probabilities,
        bins=[-0.01, 0.40, 0.70, 1.01],
        labels=["LOW", "MEDIUM", "HIGH"]
    )

    return result


try:

    prediction_df = generate_predictions(
        model,
        df
    )

except Exception as e:

    prediction_df = None

    st.warning(
        "Automatic customer risk predictions could not be generated."
    )

    st.caption(
        f"Model/Data compatibility message: {e}"
    )


# ==========================================================
# HEADER
# ==========================================================

st.markdown(
    '<div class="main-title">📊 Customer Churn Prediction & Business Intelligence</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'AI-powered customer retention analytics and churn prediction system'
    '</div>',
    unsafe_allow_html=True
)


# ==========================================================
# SIDEBAR
# ==========================================================

st.sidebar.title("📊 Churn BI")

st.sidebar.markdown(
    "### Navigation"
)

page = st.sidebar.radio(
    "Select Dashboard Section",
    [
        "Executive Overview",
        "Customer Analysis",
        "Churn Analysis",
        "Risk Analysis",
        "Model Performance",
        "Prediction"
    ]
)

st.sidebar.divider()

st.sidebar.info(
    """
    **Project:** Customer Churn Prediction

    **Technology:** Python + Scikit-learn + Streamlit

    **Model:** Gradient Boosting
    """
)


# ==========================================================
# EXECUTIVE OVERVIEW
# ==========================================================

if page == "Executive Overview":

    st.markdown(
        '<div class="section-title">📈 Executive Overview</div>',
        unsafe_allow_html=True
    )

    total_customers = len(df)

    churned_customers = (
        df["Churn"] == "Yes"
    ).sum()

    churn_rate = (
        churned_customers / total_customers
    ) * 100

    monthly_revenue = df[
        "MonthlyCharges"
    ].sum()

    annual_revenue = monthly_revenue * 12

    # ------------------------------------------------------
    # KPI CARDS
    # ------------------------------------------------------

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "👥 Total Customers",
            f"{total_customers:,}"
        )

    with col2:
        st.metric(
            "🚪 Churned Customers",
            f"{churned_customers:,}"
        )

    with col3:
        st.metric(
            "📉 Current Churn Rate",
            f"{churn_rate:.2f}%"
        )

    with col4:
        st.metric(
            "💰 Monthly Revenue",
            f"${monthly_revenue:,.0f}"
        )

    st.divider()

    # ------------------------------------------------------
    # SECONDARY KPIs
    # ------------------------------------------------------

    if prediction_df is not None:

        high_risk = (
            prediction_df["RiskLevel"] == "HIGH"
        ).sum()

        medium_risk = (
            prediction_df["RiskLevel"] == "MEDIUM"
        ).sum()

        low_risk = (
            prediction_df["RiskLevel"] == "LOW"
        ).sum()

        revenue_at_risk = prediction_df.loc[
            prediction_df["RiskLevel"] == "HIGH",
            "MonthlyCharges"
        ].sum()

    else:

        high_risk = 0
        medium_risk = 0
        low_risk = 0
        revenue_at_risk = 0

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "🔴 High Risk",
            f"{high_risk:,}"
        )

    with col2:
        st.metric(
            "🟡 Medium Risk",
            f"{medium_risk:,}"
        )

    with col3:
        st.metric(
            "🟢 Low Risk",
            f"{low_risk:,}"
        )

    with col4:
        st.metric(
            "⚠️ Revenue at Risk",
            f"${revenue_at_risk:,.0f}"
        )

    st.divider()

    # ------------------------------------------------------
    # CHURN DISTRIBUTION
    # ------------------------------------------------------

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Customer Churn Distribution")

        churn_counts = df[
            "Churn"
        ].value_counts()

        st.bar_chart(
            churn_counts
        )

    with col2:

        st.subheader("Customer Contract Distribution")

        contract_counts = df[
            "Contract"
        ].value_counts()

        st.bar_chart(
            contract_counts
        )

    st.divider()

    st.subheader("💡 Business Summary")

    st.markdown(
        f"""
        <div class="info-box">

        The dataset contains <b>{total_customers:,}</b> customers.

        The current historical churn rate is
        <b>{churn_rate:.2f}%</b>.

        Total estimated annual recurring revenue based on current
        monthly charges is approximately
        <b>${annual_revenue:,.0f}</b>.

        </div>
        """,
        unsafe_allow_html=True
    )


# ==========================================================
# CUSTOMER ANALYSIS
# ==========================================================

elif page == "Customer Analysis":

    st.markdown(
        '<div class="section-title">👥 Customer Analysis</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Contract Distribution")

        contract_counts = df[
            "Contract"
        ].value_counts()

        st.bar_chart(
            contract_counts
        )

    with col2:

        st.subheader("Internet Service Distribution")

        internet_counts = df[
            "InternetService"
        ].value_counts()

        st.bar_chart(
            internet_counts
        )

    st.divider()

    # ------------------------------------------------------
    # CUSTOMER FILTER
    # ------------------------------------------------------

    st.subheader("🔎 Customer Explorer")

    selected_contract = st.multiselect(
        "Filter by Contract",
        options=sorted(
            df["Contract"].dropna().unique()
        ),
        default=sorted(
            df["Contract"].dropna().unique()
        )
    )

    filtered_df = df[
        df["Contract"].isin(
            selected_contract
        )
    ]

    st.write(
        f"Showing **{len(filtered_df):,} customers**"
    )

    display_columns = [
        "customerID",
        "gender",
        "SeniorCitizen",
        "tenure",
        "Contract",
        "InternetService",
        "MonthlyCharges",
        "TotalCharges",
        "Churn"
    ]

    st.dataframe(
        filtered_df[display_columns],
        use_container_width=True,
        hide_index=True
    )


# ==========================================================
# CHURN ANALYSIS
# ==========================================================

elif page == "Churn Analysis":

    st.markdown(
        '<div class="section-title">🔍 Churn Analysis</div>',
        unsafe_allow_html=True
    )

    # ------------------------------------------------------
    # Contract
    # ------------------------------------------------------

    contract_churn = pd.crosstab(
        df["Contract"],
        df["Churn"],
        normalize="index"
    ) * 100

    st.subheader("Churn Rate by Contract")

    st.bar_chart(
        contract_churn["Yes"]
    )

    # ------------------------------------------------------
    # Tenure
    # ------------------------------------------------------

    tenure_churn = pd.crosstab(
        df["TenureGroup"],
        df["Churn"],
        normalize="index"
    ) * 100

    st.subheader("Churn Rate by Tenure Group")

    st.bar_chart(
        tenure_churn["Yes"]
    )

    # ------------------------------------------------------
    # Internet Service
    # ------------------------------------------------------

    internet_churn = pd.crosstab(
        df["InternetService"],
        df["Churn"],
        normalize="index"
    ) * 100

    st.subheader("Churn Rate by Internet Service")

    st.bar_chart(
        internet_churn["Yes"]
    )

    # ------------------------------------------------------
    # Payment Method
    # ------------------------------------------------------

    payment_churn = pd.crosstab(
        df["PaymentMethod"],
        df["Churn"],
        normalize="index"
    ) * 100

    st.subheader("Churn Rate by Payment Method")

    st.bar_chart(
        payment_churn["Yes"]
    )

    # ------------------------------------------------------
    # Tech Support
    # ------------------------------------------------------

    tech_churn = pd.crosstab(
        df["TechSupport"],
        df["Churn"],
        normalize="index"
    ) * 100

    st.subheader("Churn Rate by Tech Support")

    st.bar_chart(
        tech_churn["Yes"]
    )

    # ------------------------------------------------------
    # Online Security
    # ------------------------------------------------------

    security_churn = pd.crosstab(
        df["OnlineSecurity"],
        df["Churn"],
        normalize="index"
    ) * 100

    st.subheader("Churn Rate by Online Security")

    st.bar_chart(
        security_churn["Yes"]
    )

    # ------------------------------------------------------
    # Monthly Charges
    # ------------------------------------------------------

    st.subheader("Monthly Charges vs Churn")

    charge_summary = df.groupby(
        "Churn"
    )["MonthlyCharges"].mean()

    st.bar_chart(
        charge_summary
    )


# ==========================================================
# RISK ANALYSIS
# ==========================================================

elif page == "Risk Analysis":

    st.markdown(
        '<div class="section-title">🚦 Customer Risk Analysis</div>',
        unsafe_allow_html=True
    )

    if prediction_df is None:

        st.error(
            "Risk predictions are currently unavailable."
        )

    else:

        # --------------------------------------------------
        # Risk counts
        # --------------------------------------------------

        risk_counts = prediction_df[
            "RiskLevel"
        ].value_counts()

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "🟢 LOW Risk",
                int(risk_counts.get("LOW", 0))
            )

        with col2:
            st.metric(
                "🟡 MEDIUM Risk",
                int(risk_counts.get("MEDIUM", 0))
            )

        with col3:
            st.metric(
                "🔴 HIGH Risk",
                int(risk_counts.get("HIGH", 0))
            )

        st.divider()

        # --------------------------------------------------
        # Risk distribution
        # --------------------------------------------------

        st.subheader("Risk Distribution")

        st.bar_chart(
            risk_counts
        )

        # --------------------------------------------------
        # Revenue at Risk
        # --------------------------------------------------

        high_risk_customers = prediction_df[
            prediction_df["RiskLevel"] == "HIGH"
        ]

        monthly_risk = high_risk_customers[
            "MonthlyCharges"
        ].sum()

        annual_risk = monthly_risk * 12

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Monthly Revenue at Risk",
                f"${monthly_risk:,.2f}"
            )

        with col2:

            st.metric(
                "Estimated Annual Revenue at Risk",
                f"${annual_risk:,.2f}"
            )

        st.divider()

        # --------------------------------------------------
        # Top 20 highest risk customers
        # --------------------------------------------------

        st.subheader(
            "🔴 Highest-Risk Customers"
        )

        top_risk = prediction_df.sort_values(
            "ChurnProbability",
            ascending=False
        ).head(20)

        risk_columns = [
            "customerID",
            "ChurnProbability",
            "RiskLevel",
            "Contract",
            "tenure",
            "MonthlyCharges",
            "InternetService",
            "TechSupport"
        ]

        top_risk_display = top_risk[
            risk_columns
        ].copy()

        top_risk_display[
            "ChurnProbability"
        ] = (
            top_risk_display[
                "ChurnProbability"
            ] * 100
        ).round(2)

        top_risk_display = top_risk_display.rename(
            columns={
                "customerID": "Customer ID",
                "ChurnProbability": "Churn Probability (%)",
                "RiskLevel": "Risk Level",
                "MonthlyCharges": "Monthly Charges",
                "InternetService": "Internet Service",
                "TechSupport": "Tech Support"
            }
        )

        st.dataframe(
            top_risk_display,
            use_container_width=True,
            hide_index=True
        )


# ==========================================================
# MODEL PERFORMANCE
# ==========================================================

elif page == "Model Performance":

    st.markdown(
        '<div class="section-title">🤖 Machine Learning Model Performance</div>',
        unsafe_allow_html=True
    )

    model_results = pd.DataFrame({
        "Model": [
            "Logistic Regression",
            "Decision Tree",
            "Random Forest",
            "Gradient Boosting"
        ],
        "Accuracy": [
            0.8020,
            0.7899,
            0.7942,
            0.8020
        ],
        "Precision": [
            0.6568,
            0.6364,
            0.6382,
            0.6667
        ],
        "Recall": [
            0.5321,
            0.4866,
            0.5187,
            0.5080
        ],
        "F1 Score": [
            0.5879,
            0.5515,
            0.5723,
            0.5766
        ],
        "ROC-AUC": [
            0.8420,
            0.8337,
            0.8388,
            0.8443
        ]
    })

    st.subheader("Model Comparison")

    st.dataframe(
        model_results.style.format({
            "Accuracy": "{:.4f}",
            "Precision": "{:.4f}",
            "Recall": "{:.4f}",
            "F1 Score": "{:.4f}",
            "ROC-AUC": "{:.4f}"
        }),
        use_container_width=True,
        hide_index=True
    )

    st.success(
        "🏆 Best Model: Gradient Boosting "
        "(ROC-AUC = 0.8443)"
    )

    st.divider()

    st.subheader("ROC-AUC Comparison")

    st.bar_chart(
        model_results.set_index("Model")[
            "ROC-AUC"
        ]
    )

    st.info(
        """
        Gradient Boosting achieved the highest ROC-AUC
        among the tested models and was therefore selected
        as the final model.
        """
    )
    st.divider()

    st.subheader("🔎 Top Factors Influencing Customer Churn")

    try:

        # Get final model from pipeline
        if hasattr(model, "named_steps"):
            final_model = list(model.named_steps.values())[-1]
        else:
            final_model = model

        # Get feature importance
        if hasattr(final_model, "feature_importances_"):

            importances = final_model.feature_importances_

            # Get feature names from preprocessing pipeline
            if hasattr(model, "named_steps"):

                feature_names = None

                for step_name, step in model.named_steps.items():

                    if hasattr(step, "get_feature_names_out"):
                        try:
                            feature_names = step.get_feature_names_out()
                        except:
                            pass

                if feature_names is None:
                    feature_names = [
                        f"Feature {i + 1}"
                        for i in range(len(importances))
                    ]

            else:

                feature_names = [
                    f"Feature {i + 1}"
                    for i in range(len(importances))
                ]

            importance_df = pd.DataFrame({
                "Feature": feature_names,
                "Importance": importances
            })

            importance_df = importance_df.sort_values(
                "Importance",
                ascending=False
            ).head(15)

            # Display table
            st.dataframe(
                importance_df,
                use_container_width=True,
                hide_index=True
            )

            # Display graph
            st.bar_chart(
                importance_df.set_index("Feature")[
                    "Importance"
                ]
            )

        else:

            st.warning(
                "Feature importance is not available for this model."
            )

    except Exception as e:

        st.warning(
            "Feature importance could not be displayed."
        )

        st.caption(
            f"Details: {e}"
        )


# ==========================================================
# PREDICTION
# ==========================================================

elif page == "Prediction":

    st.markdown(
        '<div class="section-title">🔮 Customer Churn Prediction</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="info-box">
        Enter customer information below to estimate the probability
        that the customer will churn.
        </div>
        """,
        unsafe_allow_html=True
    )

    customer_id = st.text_input(
        "Customer ID",
        value="NEW-CUSTOMER"
    )

    col1, col2 = st.columns(2)

    # ------------------------------------------------------
    # CUSTOMER / FINANCIAL INFORMATION
    # ------------------------------------------------------

    with col1:

        st.subheader("Customer Information")

        gender = st.selectbox(
            "Gender",
            ["Male", "Female"]
        )

        senior = st.selectbox(
            "Senior Citizen",
            [0, 1]
        )

        partner = st.selectbox(
            "Partner",
            ["Yes", "No"]
        )

        dependents = st.selectbox(
            "Dependents",
            ["Yes", "No"]
        )

        tenure = st.number_input(
            "Tenure (Months)",
            min_value=0,
            max_value=72,
            value=12
        )

        monthly_charges = st.number_input(
            "Monthly Charges",
            min_value=0.0,
            value=70.0,
            step=1.0
        )

        total_charges = st.number_input(
            "Total Charges",
            min_value=0.0,
            value=float(
                monthly_charges * max(tenure, 1)
            ),
            step=10.0
        )

    # ------------------------------------------------------
    # SERVICE INFORMATION
    # ------------------------------------------------------

    with col2:

        st.subheader("Services")

        phone_service = st.selectbox(
            "Phone Service",
            ["Yes", "No"]
        )

        multiple_lines = st.selectbox(
            "Multiple Lines",
            [
                "Yes",
                "No",
                "No phone service"
            ]
        )

        internet_service = st.selectbox(
            "Internet Service",
            [
                "DSL",
                "Fiber optic",
                "No"
            ]
        )

        online_security = st.selectbox(
            "Online Security",
            [
                "Yes",
                "No",
                "No internet service"
            ]
        )

        online_backup = st.selectbox(
            "Online Backup",
            [
                "Yes",
                "No",
                "No internet service"
            ]
        )

        device_protection = st.selectbox(
            "Device Protection",
            [
                "Yes",
                "No",
                "No internet service"
            ]
        )

        tech_support = st.selectbox(
            "Tech Support",
            [
                "Yes",
                "No",
                "No internet service"
            ]
        )

        streaming_tv = st.selectbox(
            "Streaming TV",
            [
                "Yes",
                "No",
                "No internet service"
            ]
        )

        streaming_movies = st.selectbox(
            "Streaming Movies",
            [
                "Yes",
                "No",
                "No internet service"
            ]
        )

        contract = st.selectbox(
            "Contract",
            [
                "Month-to-month",
                "One year",
                "Two year"
            ]
        )

        paperless_billing = st.selectbox(
            "Paperless Billing",
            ["Yes", "No"]
        )

        payment_method = st.selectbox(
            "Payment Method",
            [
                "Electronic check",
                "Mailed check",
                "Bank transfer (automatic)",
                "Credit card (automatic)"
            ]
        )

    st.divider()

    # ------------------------------------------------------
    # PREDICT BUTTON
    # ------------------------------------------------------

    if st.button(
        "🔮 Predict Churn",
        type="primary",
        use_container_width=True
    ):

        # Feature engineering

        service_count = sum([
            phone_service == "Yes",
            multiple_lines == "Yes",
            online_security == "Yes",
            online_backup == "Yes",
            device_protection == "Yes",
            tech_support == "Yes",
            streaming_tv == "Yes",
            streaming_movies == "Yes"
        ])

        has_tech_support = int(
            tech_support == "Yes"
        )

        average_monthly_spend = (
            total_charges / tenure
            if tenure > 0
            else monthly_charges
        )

        if tenure <= 12:
            tenure_group = "0-12 Months"

        elif tenure <= 24:
            tenure_group = "13-24 Months"

        elif tenure <= 48:
            tenure_group = "25-48 Months"

        else:
            tenure_group = "49-72 Months"

        customer = pd.DataFrame([{

            "gender": gender,
            "SeniorCitizen": senior,
            "Partner": partner,
            "Dependents": dependents,
            "tenure": tenure,
            "PhoneService": phone_service,
            "MultipleLines": multiple_lines,
            "InternetService": internet_service,
            "OnlineSecurity": online_security,
            "OnlineBackup": online_backup,
            "DeviceProtection": device_protection,
            "TechSupport": tech_support,
            "StreamingTV": streaming_tv,
            "StreamingMovies": streaming_movies,
            "Contract": contract,
            "PaperlessBilling": paperless_billing,
            "PaymentMethod": payment_method,
            "MonthlyCharges": monthly_charges,
            "TotalCharges": total_charges,
            "AverageMonthlySpend": average_monthly_spend,
            "ServiceCount": service_count,
            "HasTechSupport": has_tech_support,
            "TenureGroup": tenure_group

        }])

        try:

            probability = model.predict_proba(
                customer
            )[0][1]

            probability_percent = (
                probability * 100
            )

            # Risk classification

            if probability >= 0.70:

                risk = "HIGH"

            elif probability >= 0.40:

                risk = "MEDIUM"

            else:

                risk = "LOW"

            st.divider()

            st.subheader(
                f"Prediction Result — {customer_id}"
            )

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Churn Probability",
                    f"{probability_percent:.2f}%"
                )

            with col2:

                if risk == "HIGH":

                    st.error(
                        f"🔴 Risk Level: {risk}"
                    )

                elif risk == "MEDIUM":

                    st.warning(
                        f"🟡 Risk Level: {risk}"
                    )

                else:

                    st.success(
                        f"🟢 Risk Level: {risk}"
                    )

            st.progress(
                float(probability)
            )

            # --------------------------------------------------
            # BUSINESS RECOMMENDATION
            # --------------------------------------------------

            st.subheader(
                "💡 Recommended Action"
            )

            if risk == "HIGH":

                st.error(
                    """
                    **Immediate retention action recommended.**

                    Consider offering a personalized retention
                    campaign, contract upgrade incentive, or
                    proactive customer support.
                    """
                )

            elif risk == "MEDIUM":

                st.warning(
                    """
                    **Customer should be monitored.**

                    Consider targeted offers and proactive
                    engagement before churn risk increases.
                    """
                )

            else:

                st.success(
                    """
                    **Customer currently appears low risk.**

                    Continue normal customer engagement and
                    service quality monitoring.
                    """
                )

        except Exception as e:

            st.error(
                "Prediction failed."
            )

            st.code(
                str(e)
            )


# ==========================================================
# FOOTER
# ==========================================================

st.divider()

st.caption(
    "Customer Churn Prediction & Business Intelligence System "
    "| Python • Pandas • NumPy • Scikit-learn • Streamlit • MySQL"
)