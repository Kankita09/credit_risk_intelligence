
import os
from pathlib import Path

import numpy as np
import pandas as pd

from django.conf import settings

# ---------------- DJANGO CONFIGURATION ----------------

BASE_DIR = Path(__file__).resolve().parent

if not settings.configured:
    settings.configure(
        DEBUG=True,
        SECRET_KEY="credit-risk-local-development-key",
        ROOT_URLCONF=__name__,
        ALLOWED_HOSTS=["*"],
        INSTALLED_APPS=[],
        MIDDLEWARE=[],
        DEFAULT_CHARSET="utf-8"
    )

import django
django.setup()

from django.http import JsonResponse
from django.urls import path
from django.views.decorators.http import require_GET


# ---------------- DATA LOADING ----------------

def load_data():
    file_path = BASE_DIR / "app_final.csv"

    if not file_path.exists():
        raise FileNotFoundError(
            "app_final.csv not found in project root."
        )

    df = pd.read_csv(file_path)

    if "AGE_GROUP" not in df.columns:
        df["AGE_YEARS"] = df["DAYS_BIRTH"] / -365
        df["AGE_GROUP"] = pd.cut(
            df["AGE_YEARS"],
            bins=[20, 30, 40, 50, 60, 70],
            labels=["20-30", "30-40", "40-50",
                    "50-60", "60-70"]
        )

    if "CREDIT_INCOME_RATIO" not in df.columns:
        df["CREDIT_INCOME_RATIO"] = (
            df["AMT_CREDIT"] / df["AMT_INCOME_TOTAL"]
        )

    if "ANNUITY_INCOME_RATIO" not in df.columns:
        df["ANNUITY_INCOME_RATIO"] = (
            df["AMT_ANNUITY"] / df["AMT_INCOME_TOTAL"]
        )

    return df


# Load dataset once when the API starts
try:
    df = load_data()
    DATA_ERROR = None
except Exception as e:
    df = None
    DATA_ERROR = str(e)


def check_data():
    if df is None:
        return JsonResponse(
            {"error": DATA_ERROR},
            status=500
        )
    return None


# ---------------- API 1: SUMMARY ----------------

@require_GET
def summary(request):

    error = check_data()
    if error:
        return error

    total = len(df)
    defaults = int(df["TARGET"].sum())

    response = {
        "project": "Credit Risk Intelligence",
        "total_applicants": total,
        "defaulted_applicants": defaults,
        "repaid_applicants": total - defaults,
        "default_rate": round(
            defaults / total * 100, 2
        ) if total else 0,
        "average_income": round(
            float(df["AMT_INCOME_TOTAL"].mean()), 2
        ),
        "average_credit": round(
            float(df["AMT_CREDIT"].mean()), 2
        ),
        "average_age": round(
            float(df["AGE_YEARS"].mean()), 2
        )
    }

    return JsonResponse(response)


# ---------------- API 2: RISK ANALYSIS ----------------

@require_GET
def risk_analysis(request):

    error = check_data()
    if error:
        return error

    results = {}

    columns = [
        "NAME_INCOME_TYPE",
        "NAME_EDUCATION_TYPE",
        "NAME_FAMILY_STATUS",
        "AGE_GROUP"
    ]

    for column in columns:

        if column not in df.columns:
            continue

        grouped = (
            df.groupby(column, observed=True)["TARGET"]
            .agg(["count", "mean"])
            .reset_index()
        )

        grouped["default_rate"] = (
            grouped["mean"] * 100
        ).round(2)

        results[column] = (
            grouped.drop(columns=["mean"])
            .replace({np.nan: None})
            .to_dict(orient="records")
        )

    return JsonResponse(results)


# ---------------- API 3: APPLICANT RISK ANALYSIS ----------------

@require_GET
def applicant_risk(request):

    error = check_data()
    if error:
        return error

    try:
        income = float(request.GET.get("income"))
        credit = float(request.GET.get("credit"))

        if not np.isfinite(income) or not np.isfinite(credit):
            raise ValueError("Values must be finite.")

        if income <= 0 or credit <= 0:
            raise ValueError(
                "Income and credit must be greater than zero."
            )

        ratio = credit / income

        historical = df[
            ["CREDIT_INCOME_RATIO", "TARGET"]
        ].replace([np.inf, -np.inf], np.nan).dropna()

        # Compare against historical dataset segments
        edges = np.unique(
            historical["CREDIT_INCOME_RATIO"].quantile(
                np.linspace(0, 1, 11)
            ).values
        )

        if len(edges) < 2:
            raise ValueError(
                "Not enough data to calculate risk segments."
            )

        segment = np.searchsorted(
            edges[1:-1], ratio, side="right"
        )

        historical_segment = historical[
            pd.cut(
                historical["CREDIT_INCOME_RATIO"],
                bins=edges,
                labels=False,
                include_lowest=True
            ) == segment
        ]

        historical_rate = (
            historical_segment["TARGET"].mean() * 100
            if len(historical_segment) else None
        )

        return JsonResponse({
            "credit_amount": credit,
            "annual_income": income,
            "credit_income_ratio": round(ratio, 3),
            "historical_segment": int(segment + 1),
            "similar_segment_applicants": len(
                historical_segment
            ),
            "historical_default_rate": (
                round(float(historical_rate), 2)
                if historical_rate is not None else None
            ),
            "note": (
                "This is a historical segment comparison, "
                "not an individual ML prediction or loan decision."
            )
        })

    except (TypeError, ValueError) as e:
        return JsonResponse(
            {"error": str(e)},
            status=400
        )


# ---------------- API 4: HEALTH CHECK ----------------

@require_GET
def home(request):

    return JsonResponse({
        "message": "Credit Risk Intelligence Django API",
        "status": "running",
        "dataset_loaded": df is not None,
        "endpoints": [
            "/api/summary/",
            "/api/risk-analysis/",
            "/api/applicant-risk/?income=50000&credit=200000"
        ]
    })


# ---------------- URL ROUTING ----------------

urlpatterns = [
    path("", home),
    path("api/summary/", summary),
    path("api/risk-analysis/", risk_analysis),
    path("api/applicant-risk/", applicant_risk),
]


# ---------------- RUN DJANGO SERVER ----------------

if __name__ == "__main__":

    from django.core.management import execute_from_command_line

    execute_from_command_line([
        "django_api.py",
        "runserver",
        "127.0.0.1:8000"
    ])
