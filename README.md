# 📊 Credit Risk Intelligence

> An end-to-end credit risk analytics platform that combines data analysis, interactive visualisation, AI-powered insights, and Django-based backend development to understand and assess home loan default risk.

🔗 **Live Dashboard:** [Credit Risk Intelligence](https://creditriskintelligence.streamlit.app/)  
💻 **GitHub Repository:** [Kankita09/credit_risk_intelligence](https://github.com/Kankita09/credit_risk_intelligence)

---

## 📌 Project Overview

**Credit Risk Intelligence** is a data analytics and credit risk assessment project developed using the **Home Credit Default Risk dataset** from Kaggle.

The project focuses on analysing historical loan application data to identify patterns associated with loan defaults and understand the financial and demographic factors that influence credit risk.

It covers the complete data analytics workflow, including data preprocessing, exploratory data analysis (EDA), feature engineering, risk factor analysis, interactive dashboard development, and AI-powered business insights.

The application also incorporates **Django as a backend development layer**, extending the project towards a structured web application architecture with scope for REST APIs, database integration, applicant management, and prediction services.

The overall objective is to transform raw financial data into meaningful insights that can support credit analysts and financial institutions in understanding applicant risk and making informed lending decisions.

## 🎯 Project Objectives

- Analyse historical loan application data to identify default patterns.
- Understand relationships between applicant demographics, income, credit amounts, and repayment behaviour.
- Perform feature engineering to derive meaningful financial indicators.
- Identify important variables associated with loan default.
- Build interactive dashboards for exploring credit risk insights.
- Integrate an AI assistant for answering business questions using natural language.
- Develop backend capabilities using Django for structured application and API management.

---

## 🗂️ Dataset

**Source:** [Home Credit Default Risk – Kaggle](https://www.kaggle.com/competitions/home-credit-default-risk)

The project uses five CSV datasets containing information about loan applicants, previous credit history, instalment payments, and credit card balances.

| Detail | Description |
|---|---|
| Dataset | Home Credit Default Risk |
| Raw files | 5 CSV files |
| Final dataset | `app_final.csv` |
| Total records | 307,511 |
| Features | 75 columns |
| Target variable | `TARGET` |
| Target values | 1 = Default, 0 = Repaid |

### Data Processing Workflow

1. **Data Ingestion:** Load the original CSV datasets.
2. **Data Cleaning:** Handle missing values, inconsistent records, and data types.
3. **Data Integration:** Combine relevant information from multiple datasets.
4. **Exploratory Analysis:** Investigate distributions, relationships, and default patterns.
5. **Feature Engineering:** Create additional financial and demographic indicators.
6. **Analysis:** Identify significant variables and high-risk applicant segments.

---

## 🔧 Technology Stack

| Layer | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Data Visualisation | Plotly |
| Dashboard | Streamlit |
| Backend Development | Django |
| AI Integration | Groq API, LLaMA 3.3 70B |
| API Development | Django REST Framework (planned backend extension) |
| Machine Learning | Scikit-learn |
| Deployment | Streamlit Community Cloud |
| Development Environment | Google Colab, VS Code, Jupyter Notebook |

---

## 🏗️ Application Architecture

The project combines data analytics, dashboard visualisation, AI integration, and backend development.

### 1. Data Analytics Layer

Python, Pandas, and NumPy are used to process the raw datasets, perform data cleaning, engineer features, and identify patterns influencing credit risk.

### 2. Presentation Layer – Streamlit

Streamlit provides an interactive dashboard through which users can explore applicant statistics, financial distributions, default rates, and risk factors.

Plotly is used to create interactive charts and visualisations.

### 3. AI Intelligence Layer

The AI assistant integrates the Groq API with LLaMA 3.3 70B to interpret user questions and generate natural-language explanations based on the project's analytical findings.

### 4. Backend Layer – Django

Django is being introduced to develop a structured backend architecture.

Its intended responsibilities include:

- Managing applicant and loan-related records.
- Creating backend models and database relationships.
- Developing APIs for accessing applicant and credit risk information.
- Managing application workflows and business logic.
- Providing authentication and administrative capabilities.
- Integrating analytical or prediction functionality with the web application.

**Development direction:** The existing Streamlit dashboard remains the deployed interface, while Django is being explored as a separate backend layer rather than an immediate replacement for Streamlit.

---

## 📐 Feature Engineering

Feature engineering helps convert raw financial information into meaningful indicators that provide additional insight into applicant repayment capacity.

| Feature | Formula | Business Interpretation |
|---|---|---|
| `CREDIT_INCOME_RATIO` | `AMT_CREDIT / AMT_INCOME_TOTAL` | Credit amount relative to applicant income |
| `ANNUITY_INCOME_RATIO` | `AMT_ANNUITY / AMT_INCOME_TOTAL` | Monthly repayment burden relative to income |
| `CREDIT_TERM` | `AMT_CREDIT / AMT_ANNUITY` | Approximate repayment duration in months |
| `AGE_YEARS` | `DAYS_BIRTH / -365` | Applicant age in years |

These features help identify financial patterns and understand how repayment obligations relate to applicant characteristics.

---

## 🔍 Key Analytical Findings

The exploratory analysis identified several interesting patterns:

- **Maternity leave applicants:** Showed the highest observed default rate, approximately 40%.
- **Young borrowers:** Applicants aged 20–30 showed a default rate of approximately 11.4%.
- **Education:** Lower secondary education applicants showed a default rate of approximately 10.9%.
- **External credit scores:** `EXT_SOURCE_2` and `EXT_SOURCE_3` showed strong relationships with repayment outcomes.
- **Repayment burden:** Higher annuity-to-income ratios were associated with increased default risk.

These findings highlight the importance of evaluating multiple financial and demographic indicators rather than relying on a single applicant attribute.

---

## 🖥️ Dashboard Features

### 1. 🏠 Executive Summary

Provides an overview of the dataset through key performance indicators, applicant statistics, overall default rates, and important business insights.

### 2. 📊 Exploratory Data Analysis

Enables users to explore applicant characteristics and financial distributions, including income, credit amount, age, education, and occupation.

Interactive charts and filters help investigate patterns across different applicant segments.

### 3. 🤖 Risk Factor Analysis

Examines variables associated with loan defaults using correlation analysis, feature importance, and segment-wise default rate comparisons.

### 4. 💬 AI-Powered Assistant

Integrates Groq API and LLaMA 3.3 70B to provide natural-language explanations of analytical findings.

**Example questions:**

- Which income group has the highest default rate?
- What does `EXT_SOURCE_2` represent?
- How does education level affect credit risk?
- What are the major factors associated with loan defaults?
- Summarise the top three risk factors.

---

## 🛠️ Django Backend Development

Django adds a backend application framework to the existing analytics project.

The planned backend architecture separates business logic and data management from the presentation layer.

Potential backend components include:

| Component | Responsibility |
|---|---|
| Django Models | Define applicant and loan data structures |
| Django ORM | Interact with relational databases |
| Django Views | Handle application requests |
| URL Routing | Map endpoints to backend functionality |
| Django REST Framework | Develop RESTful APIs |
| Django Admin | Manage application records |
| Authentication | Handle user access and permissions |

This architecture provides a foundation for extending the analytics dashboard into a more complete credit risk management application.

---

## 📁 Project Structure

The following represents the current published repository structure, with Django development intended as an additional application layer.

```text
credit_risk_intelligence/
│
├── app.py                  # Streamlit dashboard application
├── app_final.csv           # Processed dataset
├── summary_stats.json      # Analytical summary statistics
├── requirements.txt        # Project dependencies
└── README.md               # Project documentation
```

The Django application structure will be documented here as its implementation develops.

---

## 🚀 Running Locally

### 1. Clone the repository

```bash
git clone https://github.com/Kankita09/credit_risk_intelligence.git

cd credit_risk_intelligence
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file for the required API configuration:

```env
GROQ_API_KEY=your_groq_api_key_here
```

### 5. Run the Streamlit application

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal.

**Note:** Django backend setup and execution instructions will be added once the Django application and its API endpoints are implemented.

---

## 📦 Core Dependencies

```text
streamlit
pandas
numpy
plotly
requests
django
```

Install the dependencies using:

```bash
pip install -r requirements.txt
```

---

## 📋 Project Development Phases

| Phase | Description |
|---|---|
| Phase 1 | Dataset selection and business problem definition |
| Phase 2 | Data preprocessing, cleaning, and integration |
| Phase 3 | Exploratory data analysis and feature engineering |
| Phase 4 | Interactive Streamlit dashboard development |
| Phase 5 | AI assistant integration using Groq and LLaMA |
| Phase 6 | Django backend architecture and application development |

---

## 💡 Business Value

Credit Risk Intelligence demonstrates how data analytics and AI can help financial institutions better understand loan default patterns.

The platform aims to help credit analysts and financial teams:

- Identify applicant segments with elevated default rates.
- Understand the financial factors associated with repayment behaviour.
- Explore large datasets through interactive visualisations.
- Obtain analytical explanations using natural-language queries.
- Establish a foundation for integrating applicant management and credit risk services through a Django backend.

**Disclaimer:** This project is developed for educational and analytical purposes. Its findings are not intended to replace professional credit assessment or institutional lending policies.

---

## 👤 Author

**Ankita Kakade**

B.Tech – Computer Science and Engineering (Artificial Intelligence)

Built using Python, Data Analytics, Streamlit, Django, and Generative AI.

---

## 📄 License

This project is developed for educational and assessment purposes using the publicly available [Home Credit Default Risk dataset](https://www.kaggle.com/competitions/home-credit-default-risk), subject to Kaggle's competition rules.
