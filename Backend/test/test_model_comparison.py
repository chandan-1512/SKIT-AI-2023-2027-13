
# from pathlib import Path

# import pandas as pd
# import pytest


# BASE_DIR = Path(__file__).resolve().parent.parent
# CSV_PATH = BASE_DIR / "results" / "model_comparison.csv"

# REQUIRED_COLUMNS = {
#     "Model",
#     "CV F1",
#     "Train F1",
#     "Accuracy",
#     "Precision",
#     "Recall",
#     "F1 Score",
#     "Overfitting Gap",
# }

# METRIC_COLUMNS = [
#     "CV F1",
#     "Train F1",
#     "Accuracy",
#     "Precision",
#     "Recall",
#     "F1 Score",
# ]


# @pytest.fixture
# def comparison_df():
#     assert CSV_PATH.exists(), f"Comparison CSV not found: {CSV_PATH}"
#     return pd.read_csv(CSV_PATH)


# def test_required_columns_exist(comparison_df):
#     assert REQUIRED_COLUMNS.issubset(comparison_df.columns)


# def test_model_names_are_unique(comparison_df):
#     assert comparison_df["Model"].notna().all()
#     assert comparison_df["Model"].is_unique


# @pytest.mark.parametrize("column", METRIC_COLUMNS)
# def test_metrics_are_within_valid_range(comparison_df, column):
#     assert comparison_df[column].notna().all()
#     assert comparison_df[column].between(0, 1).all()


# def test_overfitting_gap_calculation(comparison_df):
#     expected_gap = (
#         comparison_df["Train F1"] - comparison_df["F1 Score"]
#     )

#     assert (
#         (comparison_df["Overfitting Gap"] - expected_gap).abs() < 1e-6
#     ).all()


# def test_models_are_sorted_by_test_f1(comparison_df):
#     scores = comparison_df["F1 Score"].tolist()
#     assert scores == sorted(scores, reverse=True)


# def test_comparison_contains_four_models(comparison_df):
#     assert len(comparison_df) == 4
from pathlib import Path
import pandas as pd
import pytest

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "results" / "model_comparison.csv"

REQUIRED_COLUMNS = {
    "Model", "CV F1",
    "Train Accuracy", "Train Precision", "Train Recall", "Train F1",
    "Test Accuracy", "Test Precision", "Test Recall", "Test F1",
    "Accuracy Gap", "Precision Gap", "Recall Gap", "F1 Gap"
}

METRIC_COLUMNS = [
    "CV F1",
    "Train Accuracy", "Train Precision", "Train Recall", "Train F1",
    "Test Accuracy", "Test Precision", "Test Recall", "Test F1"
]

GAP_COLUMNS = {
    "Accuracy Gap": ("Train Accuracy", "Test Accuracy"),
    "Precision Gap": ("Train Precision", "Test Precision"),
    "Recall Gap": ("Train Recall", "Test Recall"),
    "F1 Gap": ("Train F1", "Test F1")
}


@pytest.fixture
def comparison_df():
    assert CSV_PATH.exists(), f"Comparison CSV not found: {CSV_PATH}"
    return pd.read_csv(CSV_PATH)


def test_required_columns_exist(comparison_df):
    assert REQUIRED_COLUMNS.issubset(comparison_df.columns)


def test_model_names_are_unique(comparison_df):
    assert comparison_df["Model"].notna().all()
    assert comparison_df["Model"].is_unique


@pytest.mark.parametrize("column", METRIC_COLUMNS)
def test_metrics_are_within_valid_range(comparison_df, column):
    assert comparison_df[column].notna().all()
    assert comparison_df[column].between(0, 1).all()


@pytest.mark.parametrize("gap_column", GAP_COLUMNS)
def test_generalization_gap_calculation(comparison_df, gap_column):
    train_column, test_column = GAP_COLUMNS[gap_column]
    expected_gap = comparison_df[train_column] - comparison_df[test_column]

    assert (
        (comparison_df[gap_column] - expected_gap).abs() < 1e-6
    ).all()


def test_models_are_sorted_by_test_f1(comparison_df):
    scores = comparison_df["Test F1"].tolist()
    assert scores == sorted(scores, reverse=True)


def test_comparison_contains_four_models(comparison_df):
    assert len(comparison_df) == 4
    # Random Forest evaluation tests

def test_random_forest_model_exists(comparison_df):
    assert "Random Forest" in comparison_df["Model"].values


def test_random_forest_metrics(comparison_df):
    rf = comparison_df[
        comparison_df["Model"] == "Random Forest"
    ].iloc[0]

    assert rf["Test Accuracy"] == pytest.approx(0.9465676, abs=1e-4)
    assert rf["Test Precision"] == pytest.approx(0.9426427, abs=1e-4)
    assert rf["Test Recall"] == pytest.approx(0.9509930, abs=1e-4)
    assert rf["Test F1"] == pytest.approx(0.9467994, abs=1e-4)


def test_random_forest_train_performance(comparison_df):
    rf = comparison_df[
        comparison_df["Model"] == "Random Forest"
    ].iloc[0]

    assert rf["Train F1"] == pytest.approx(1.0, abs=1e-6)


def test_random_forest_generalization_gap(comparison_df):
    rf = comparison_df[
        comparison_df["Model"] == "Random Forest"
    ].iloc[0]

    expected_gap = rf["Train F1"] - rf["Test F1"]

    assert rf["F1 Gap"] == pytest.approx(expected_gap, abs=1e-6)
