# import pytest

# from model import predict


# class MockScaler:
#     def transform(self, data):
#         return data


# class MockModel:
#     def __init__(self, probability):
#         self.probability = probability

#     def predict_proba(self, data):
#         return [[1 - self.probability, self.probability]]

#     def predict(self, data):
#         return [0]


# def create_applicant(
#     credit_score=720,
#     income=60000,
#     loan_percent_income=0.15,
#     employment_exp=5,
#     interest_rate=10,
#     previous_default="No"
# ):
#     return {
#         "credit_score": credit_score,
#         "person_income": income,
#         "loan_percent_income": loan_percent_income,
#         "person_emp_exp": employment_exp,
#         "loan_int_rate": interest_rate,
#         "previous_loan_defaults_on_file": previous_default
#     }


# @pytest.mark.parametrize(
#     "probability, applicant, expected_prediction, expected_score",
#     [
#         # Probability below 20%
#         (0.19, create_applicant(), 0, 9),

#         # Exact probability threshold: 20%
#         (0.20, create_applicant(), 1, 9),

#         # Capability score below 5
#         (
#             0.50,
#             create_applicant(
#                 credit_score=700,
#                 income=50000,
#                 loan_percent_income=0.25,
#                 employment_exp=0,
#                 interest_rate=15,
#                 previous_default="Yes"
#             ),
#             0,
#             4
#         ),

#         # Exact capability score threshold: 5
#         (
#             0.50,
#             create_applicant(
#                 credit_score=650,
#                 income=50000,
#                 loan_percent_income=0.20,
#                 employment_exp=5,
#                 interest_rate=15,
#                 previous_default="Yes"
#             ),
#             1,
#             5
#         )
#     ]
# )
# def test_loan_decision_thresholds(
#     monkeypatch,
#     probability,
#     applicant,
#     expected_prediction,
#     expected_score
# ):
#     monkeypatch.setattr(
#         predict,
#         "preprocess_input",
#         lambda data: [[0]]
#     )

#     monkeypatch.setattr(predict, "scaler", MockScaler())
#     monkeypatch.setattr(predict, "model", MockModel(probability))

#     prediction, actual_probability, capability_score = (
#         predict.predict_loan(applicant)
#     )

#     assert prediction == expected_prediction
#     assert actual_probability == probability
#     assert capability_score == expected_score


import pytest

from model import predict


class MockScaler:
    def transform(self, data):
        return data


class MockModel:
    def __init__(self, probability):
        self.probability = probability

    def predict_proba(self, data):
        return [[1 - self.probability, self.probability]]

    def predict(self, data):
        return [0]


def create_applicant(
    credit_score=720,
    income=60000,
    loan_percent_income=0.15,
    employment_exp=5,
    interest_rate=10,
    previous_default="No"
):
    return {
        "credit_score": credit_score,
        "person_income": income,
        "loan_percent_income": loan_percent_income,
        "person_emp_exp": employment_exp,
        "loan_int_rate": interest_rate,
        "previous_loan_defaults_on_file": previous_default
    }


def run_prediction(monkeypatch, applicant, probability):
    monkeypatch.setattr(
        predict,
        "preprocess_input",
        lambda data: [[0]]
    )

    monkeypatch.setattr(predict, "scaler", MockScaler())
    monkeypatch.setattr(predict, "model", MockModel(probability))

    return predict.predict_loan(applicant)


# 1. Probability threshold testing

@pytest.mark.parametrize(
    "probability, expected_prediction",
    [
        (0.00, 0),
        (0.19, 0),
        (0.20, 1),
        (0.21, 1),
        (1.00, 1)
    ]
)
def test_probability_threshold(
    monkeypatch,
    probability,
    expected_prediction
):
    applicant = create_applicant()

    prediction, actual_probability, score = run_prediction(
        monkeypatch, applicant, probability
    )

    assert prediction == expected_prediction
    assert actual_probability == probability
    assert score == 9


# 2. Capability score boundary testing

@pytest.mark.parametrize(
    "applicant, expected_score",
    [
        # Minimum score
        (
            create_applicant(
                credit_score=600,
                income=40000,
                loan_percent_income=0.40,
                employment_exp=0,
                interest_rate=15,
                previous_default="Yes"
            ),
            0
        ),

        # Score exactly 4
        (
            create_applicant(
                credit_score=700,
                income=50000,
                loan_percent_income=0.25,
                employment_exp=0,
                interest_rate=15,
                previous_default="Yes"
            ),
            4
        ),

        # Score exactly 5
        (
            create_applicant(
                credit_score=650,
                income=50000,
                loan_percent_income=0.20,
                employment_exp=5,
                interest_rate=15,
                previous_default="Yes"
            ),
            5
        ),

        # Maximum score
        (
            create_applicant(),
            9
        )
    ]
)
def test_capability_score_boundaries(
    monkeypatch,
    applicant,
    expected_score
):
    prediction, probability, score = run_prediction(
        monkeypatch, applicant, 0.50
    )

    assert score == expected_score
    assert prediction == (1 if expected_score >= 5 else 0)


# 3. Individual feature contribution testing

@pytest.mark.parametrize(
    "applicant, expected_score",
    [
        # Credit score
        (create_applicant(credit_score=649, income=40000,
                          loan_percent_income=0.40,
                          employment_exp=0, interest_rate=15,
                          previous_default="Yes"), 0),

        (create_applicant(credit_score=650, income=40000,
                          loan_percent_income=0.40,
                          employment_exp=0, interest_rate=15,
                          previous_default="Yes"), 1),

        (create_applicant(credit_score=700, income=40000,
                          loan_percent_income=0.40,
                          employment_exp=0, interest_rate=15,
                          previous_default="Yes"), 2),

        # Loan to income ratio
        (create_applicant(credit_score=600, income=40000,
                          loan_percent_income=0.20,
                          employment_exp=0, interest_rate=15,
                          previous_default="Yes"), 2),

        (create_applicant(credit_score=600, income=40000,
                          loan_percent_income=0.25,
                          employment_exp=0, interest_rate=15,
                          previous_default="Yes"), 1),

        (create_applicant(credit_score=600, income=40000,
                          loan_percent_income=0.31,
                          employment_exp=0, interest_rate=15,
                          previous_default="Yes"), 0),

        # Income
        (create_applicant(credit_score=600, income=49999,
                          loan_percent_income=0.40,
                          employment_exp=0, interest_rate=15,
                          previous_default="Yes"), 0),

        (create_applicant(credit_score=600, income=50000,
                          loan_percent_income=0.40,
                          employment_exp=0, interest_rate=15,
                          previous_default="Yes"), 1),

        # Employment experience
        (create_applicant(credit_score=600, income=40000,
                          loan_percent_income=0.40,
                          employment_exp=4, interest_rate=15,
                          previous_default="Yes"), 0),

        (create_applicant(credit_score=600, income=40000,
                          loan_percent_income=0.40,
                          employment_exp=5, interest_rate=15,
                          previous_default="Yes"), 1),

        # Interest rate
        (create_applicant(credit_score=600, income=40000,
                          loan_percent_income=0.40,
                          employment_exp=0, interest_rate=12,
                          previous_default="Yes"), 1),

        (create_applicant(credit_score=600, income=40000,
                          loan_percent_income=0.40,
                          employment_exp=0, interest_rate=12.01,
                          previous_default="Yes"), 0),

        # Previous loan default
        (create_applicant(credit_score=600, income=40000,
                          loan_percent_income=0.40,
                          employment_exp=0, interest_rate=15,
                          previous_default="No"), 2),

        (create_applicant(credit_score=600, income=40000,
                          loan_percent_income=0.40,
                          employment_exp=0, interest_rate=15,
                          previous_default="Yes"), 0)
    ]
)
def test_individual_feature_contributions(
    monkeypatch,
    applicant,
    expected_score
):
    prediction, probability, score = run_prediction(
        monkeypatch, applicant, 0.50
    )

    assert score == expected_score


# 4. Hybrid decision policy testing

@pytest.mark.parametrize(
    "probability, applicant, expected_prediction",
    [
        # High probability but low capability score
        (
            0.90,
            create_applicant(
                credit_score=600,
                income=40000,
                loan_percent_income=0.40,
                employment_exp=0,
                interest_rate=15,
                previous_default="Yes"
            ),
            0
        ),

        # Low probability but high capability score
        (0.19, create_applicant(), 0),

        # Both conditions satisfied
        (0.80, create_applicant(), 1),

        # Both conditions fail
        (
            0.10,
            create_applicant(
                credit_score=600,
                income=40000,
                loan_percent_income=0.40,
                employment_exp=0,
                interest_rate=15,
                previous_default="Yes"
            ),
            0
        )
    ]
)
def test_hybrid_decision_policy(
    monkeypatch,
    probability,
    applicant,
    expected_prediction
):
    prediction, actual_probability, score = run_prediction(
        monkeypatch, applicant, probability
    )

    assert prediction == expected_prediction
