-- ==========================================================
-- CUSTOMER CHURN ANALYSIS DATABASE
-- ==========================================================

DROP DATABASE IF EXISTS churn_example;

CREATE DATABASE churn_example;

USE churn_example;


-- ==========================================================
-- CUSTOMER CHURN TABLE
-- ==========================================================

CREATE TABLE telco_customer_churn
(
    customerID VARCHAR(20),
    gender VARCHAR(10),
    SeniorCitizen BOOLEAN,
    Partner VARCHAR(10),
    Dependents VARCHAR(10),
    tenure INT,
    PhoneService VARCHAR(25),
    MultipleLines VARCHAR(30),
    InternetService VARCHAR(30),
    OnlineSecurity VARCHAR(30),
    OnlineBackup VARCHAR(30),
    DeviceProtection VARCHAR(30),
    TechSupport VARCHAR(30),
    StreamingTV VARCHAR(30),
    StreamingMovies VARCHAR(30),
    Contract VARCHAR(30),
    PaperlessBilling VARCHAR(10),
    PaymentMethod VARCHAR(50),
    MonthlyCharges DECIMAL(13,4),
    TotalCharges DECIMAL(13,4),
    Churn VARCHAR(10),

    PRIMARY KEY (customerID)
);


-- ==========================================================
-- BASIC DATA ANALYSIS
-- ==========================================================

-- Total customers

SELECT
    COUNT(*) AS total_customers
FROM telco_customer_churn;


-- Churn distribution

SELECT
    Churn,
    COUNT(*) AS customer_count
FROM telco_customer_churn
GROUP BY Churn;


-- Churn percentage

SELECT
    Churn,
    COUNT(*) AS customer_count,
    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM telco_customer_churn),
        2
    ) AS churn_percentage
FROM telco_customer_churn
GROUP BY Churn;


-- ==========================================================
-- REVENUE ANALYSIS
-- ==========================================================

-- Total monthly revenue

SELECT
    ROUND(SUM(MonthlyCharges), 2) AS total_monthly_revenue
FROM telco_customer_churn;


-- Average monthly charge by churn status

SELECT
    Churn,
    ROUND(AVG(MonthlyCharges), 2) AS average_monthly_charge
FROM telco_customer_churn
GROUP BY Churn;


-- ==========================================================
-- CONTRACT ANALYSIS
-- ==========================================================

SELECT
    Contract,
    COUNT(*) AS total_customers,
    SUM(
        CASE
            WHEN Churn = 'Yes' THEN 1
            ELSE 0
        END
    ) AS churned_customers,

    ROUND(
        SUM(
            CASE
                WHEN Churn = 'Yes' THEN 1
                ELSE 0
            END
        ) * 100.0 / COUNT(*),
        2
    ) AS churn_rate_percentage

FROM telco_customer_churn

GROUP BY Contract

ORDER BY churn_rate_percentage DESC;


-- ==========================================================
-- INTERNET SERVICE ANALYSIS
-- ==========================================================

SELECT
    InternetService,
    COUNT(*) AS total_customers,

    SUM(
        CASE
            WHEN Churn = 'Yes' THEN 1
            ELSE 0
        END
    ) AS churned_customers,

    ROUND(
        SUM(
            CASE
                WHEN Churn = 'Yes' THEN 1
                ELSE 0
            END
        ) * 100.0 / COUNT(*),
        2
    ) AS churn_rate_percentage

FROM telco_customer_churn

GROUP BY InternetService

ORDER BY churn_rate_percentage DESC;


-- ==========================================================
-- PAYMENT METHOD ANALYSIS
-- ==========================================================

SELECT
    PaymentMethod,
    COUNT(*) AS total_customers,

    SUM(
        CASE
            WHEN Churn = 'Yes' THEN 1
            ELSE 0
        END
    ) AS churned_customers,

    ROUND(
        SUM(
            CASE
                WHEN Churn = 'Yes' THEN 1
                ELSE 0
            END
        ) * 100.0 / COUNT(*),
        2
    ) AS churn_rate_percentage

FROM telco_customer_churn

GROUP BY PaymentMethod

ORDER BY churn_rate_percentage DESC;


-- ==========================================================
-- TENURE ANALYSIS
-- ==========================================================

SELECT

    CASE
        WHEN tenure <= 12 THEN '0-12 Months'
        WHEN tenure <= 24 THEN '13-24 Months'
        WHEN tenure <= 48 THEN '25-48 Months'
        ELSE '49-72 Months'
    END AS tenure_group,

    COUNT(*) AS total_customers,

    SUM(
        CASE
            WHEN Churn = 'Yes' THEN 1
            ELSE 0
        END
    ) AS churned_customers,

    ROUND(
        SUM(
            CASE
                WHEN Churn = 'Yes' THEN 1
                ELSE 0
            END
        ) * 100.0 / COUNT(*),
        2
    ) AS churn_rate_percentage

FROM telco_customer_churn

GROUP BY tenure_group

ORDER BY churn_rate_percentage DESC;


-- ==========================================================
-- TECH SUPPORT ANALYSIS
-- ==========================================================

SELECT
    TechSupport,
    COUNT(*) AS total_customers,

    SUM(
        CASE
            WHEN Churn = 'Yes' THEN 1
            ELSE 0
        END
    ) AS churned_customers,

    ROUND(
        SUM(
            CASE
                WHEN Churn = 'Yes' THEN 1
                ELSE 0
            END
        ) * 100.0 / COUNT(*),
        2
    ) AS churn_rate_percentage

FROM telco_customer_churn

GROUP BY TechSupport

ORDER BY churn_rate_percentage DESC;


-- ==========================================================
-- ONLINE SECURITY ANALYSIS
-- ==========================================================

SELECT
    OnlineSecurity,
    COUNT(*) AS total_customers,

    SUM(
        CASE
            WHEN Churn = 'Yes' THEN 1
            ELSE 0
        END
    ) AS churned_customers,

    ROUND(
        SUM(
            CASE
                WHEN Churn = 'Yes' THEN 1
                ELSE 0
            END
        ) * 100.0 / COUNT(*),
        2
    ) AS churn_rate_percentage

FROM telco_customer_churn

GROUP BY OnlineSecurity

ORDER BY churn_rate_percentage DESC;


-- ==========================================================
-- HIGH-VALUE CHURNED CUSTOMERS
-- ==========================================================

SELECT
    customerID,
    Contract,
    tenure,
    MonthlyCharges,
    TotalCharges,
    Churn

FROM telco_customer_churn

WHERE Churn = 'Yes'

ORDER BY MonthlyCharges DESC

LIMIT 20;


-- ==========================================================
-- FINAL BUSINESS SUMMARY
-- ==========================================================

SELECT

    COUNT(*) AS total_customers,

    SUM(
        CASE
            WHEN Churn = 'Yes' THEN 1
            ELSE 0
        END
    ) AS churned_customers,

    ROUND(
        SUM(
            CASE
                WHEN Churn = 'Yes' THEN 1
                ELSE 0
            END
        ) * 100.0 / COUNT(*),
        2
    ) AS churn_rate_percentage,

    ROUND(
        SUM(MonthlyCharges),
        2
    ) AS total_monthly_revenue,

    ROUND(
        SUM(
            CASE
                WHEN Churn = 'Yes'
                THEN MonthlyCharges
                ELSE 0
            END
        ),
        2
    ) AS monthly_revenue_from_churned_customers

FROM telco_customer_churn;