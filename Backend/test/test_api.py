import pytest
from unittest.mock import patch, MagicMock

from fastapi.testclient import TestClient
from pydantic import ValidationError

from main import app, get_db, LoanPredictionResponse


client = TestClient(app)


# --------------------------------------------------
# Common Test Data and Fixtures
# --------------------------------------------------

def valid_payload():
    return {
        "person_age": 30,
        "person_gender": "Male",
        "person_education": "Bachelor",
        "person_income": 72000,
        "person_emp_exp": 6,
        "person_home_ownership": "RENT",
        "loan_amnt": 12000,
        "loan_intent": "PERSONAL",
        "loan_int_rate": 11.5,
        "loan_percent_income": 12000 / 72000,
        "cb_person_cred_hist_length": 6,
        "credit_score": 710,
        "previous_loan_defaults_on_file": "No",
    }


def override_database(mock_db):
    def override_get_db():
        try:
            yield mock_db
        finally:
            mock_db.close()

    app.dependency_overrides[get_db] = override_get_db


# --------------------------------------------------
# Home Route
# --------------------------------------------------

def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == (
        "Backend is running successfully"
    )


# --------------------------------------------------
# Input Validation Tests
# --------------------------------------------------

def test_invalid_credit_score():
    payload = valid_payload()
    payload["credit_score"] = 1000

    response = client.post("/predict", json=payload)

    assert response.status_code == 422


def test_invalid_loan_intent():
    payload = valid_payload()
    payload["loan_intent"] = "INVALID"

    response = client.post("/predict", json=payload)

    assert response.status_code == 422



def test_invalid_loan_percent_income():
    payload = valid_payload()
    payload["loan_percent_income"] = 0.80

    response = client.post("/predict", json=payload)

    assert response.status_code == 422


def test_valid_exact_loan_percent_income():
    mock_db = MagicMock()
    override_database(mock_db)

    payload = valid_payload()

    try:
        with patch(
            "main.predict_loan",
            return_value=(1, 0.95, 8),
        ):
            response = client.post("/predict", json=payload)
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    mock_db.close.assert_called_once()


def test_valid_loan_percent_income_within_tolerance():
    mock_db = MagicMock()
    override_database(mock_db)

    payload = valid_payload()
    payload["loan_percent_income"] = (12000 / 72000) + 0.005

    try:
        with patch(
            "main.predict_loan",
            return_value=(1, 0.95, 8),
        ):
            response = client.post("/predict", json=payload)
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    mock_db.close.assert_called_once()




def test_invalid_gender():
    payload = valid_payload()
    payload["person_gender"] = "Unknown"

    response = client.post("/predict", json=payload)

    assert response.status_code == 422


@pytest.mark.parametrize(
    "field,value",
    [
        ("person_education", "Invalid Education"),
        ("person_home_ownership", "INVALID"),
        ("previous_loan_defaults_on_file", "Maybe"),
    ],
)
def test_invalid_categorical_values(field, value):
    payload = valid_payload()
    payload[field] = value

    response = client.post("/predict", json=payload)

    assert response.status_code == 422



def test_predict_missing_required_fields():
    response = client.post("/predict", json={})

    assert response.status_code == 422


@pytest.mark.parametrize("field", [
    "person_age",
    "person_gender",
    "person_education",
    "person_income",
    "person_emp_exp",
    "person_home_ownership",
    "loan_amnt",
    "loan_intent",
    "loan_int_rate",
    "loan_percent_income",
    "cb_person_cred_hist_length",
    "credit_score",
    "previous_loan_defaults_on_file",
])
def test_predict_individual_missing_fields(field):
    payload = valid_payload()
    payload.pop(field)

    response = client.post("/predict", json=payload)

    assert response.status_code == 422

    errors = response.json()["detail"]
    assert any(error["loc"][-1] == field for error in errors)

@pytest.mark.parametrize("field", [
    "person_age",
    "person_gender",
    "person_education",
    "person_income",
    "person_emp_exp",
    "person_home_ownership",
    "loan_amnt",
    "loan_intent",
    "loan_int_rate",
    "loan_percent_income",
    "cb_person_cred_hist_length",
    "credit_score",
    "previous_loan_defaults_on_file",
])
def test_predict_null_required_fields(field):
    payload = valid_payload()
    payload[field] = None

    response = client.post("/predict", json=payload)

    assert response.status_code == 422

    



def test_credit_score_minimum_boundary():
    mock_db = MagicMock()
    override_database(mock_db)

    payload = valid_payload()
    payload["credit_score"] = 300

    try:
        with patch(
            "main.predict_loan",
            return_value=(1, 0.95, 8),
        ):
            response = client.post("/predict", json=payload)
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["prediction"] == 1
    mock_db.close.assert_called_once()


@pytest.mark.parametrize(
    "field,value",
    [
        ("credit_score", 850),
        ("person_emp_exp", 0),
        ("cb_person_cred_hist_length", 0),
    ],
)
def test_valid_numeric_boundary_values(field, value):
    mock_db = MagicMock()
    override_database(mock_db)

    payload = valid_payload()
    payload[field] = value

    try:
        with patch(
            "main.predict_loan",
            return_value=(1, 0.95, 8),
        ):
            response = client.post("/predict", json=payload)
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    mock_db.close.assert_called_once()


@pytest.mark.parametrize(
    "field,value",
    [
        ("person_age", 0),
        ("person_age", -1),
        ("person_income", 0),
        ("person_income", -1000),
        ("person_emp_exp", -1),
        ("loan_amnt", 0),
        ("loan_amnt", -5000),
        ("loan_int_rate", 0),
        ("loan_int_rate", -2),
        ("loan_percent_income", -0.1),
        ("loan_percent_income", 1.1),
        ("cb_person_cred_hist_length", -1),
        ("credit_score", 299),
        ("credit_score", 851),
    ],
)

def test_invalid_numeric_inputs(field, value):
    payload = valid_payload()
    payload[field] = value

    response = client.post("/predict", json=payload)

    assert response.status_code == 422


@pytest.mark.parametrize(
    "field,value",
    [
        ("person_age", "twenty"),
        ("person_gender", 123),
        ("person_education", 123),
        ("person_income", "high"),
        ("person_emp_exp", "five years"),
        ("person_home_ownership", 123),
        ("loan_amnt", "ten thousand"),
        ("loan_intent", 123),
        ("loan_int_rate", "low"),
        ("loan_percent_income", "fifty percent"),
        ("cb_person_cred_hist_length", "long"),
        ("credit_score", "excellent"),
        ("previous_loan_defaults_on_file", 123),
    ],
)
def test_invalid_data_types(field, value):
    payload = valid_payload()
    payload[field] = value

    response = client.post("/predict", json=payload)

    assert response.status_code == 422


@pytest.mark.parametrize(
    "field,value",
    [
        ("person_age", True),
        ("person_age", False),
        ("person_income", True),
        ("person_income", False),
        ("loan_amnt", True),
        ("loan_amnt", False),
        ("person_emp_exp", True),
        ("person_emp_exp", False),
        ("credit_score", True),
        ("credit_score", False),
    ],
)
def test_boolean_values_in_numeric_fields(field, value):
    payload = valid_payload()
    payload[field] = value

    response = client.post("/predict", json=payload)

    assert response.status_code == 422


# --------------------------------------------------
# Prediction Tests
# --------------------------------------------------

def test_predict_success():
    mock_db = MagicMock()
    override_database(mock_db)

    payload = valid_payload()

    try:
        with patch(
            "main.predict_loan",
            return_value=(1, 0.95, 8),
        ):
            response = client.post("/predict", json=payload)
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200

    data = response.json()
    assert data["prediction"] == 1
    assert data["decision"] == "Loan Approved"
    assert data["probability"] == 0.95
    assert data["capability_score"] == 8

    mock_db.add.assert_called_once()
    mock_db.commit.assert_called_once()
    mock_db.close.assert_called_once()


def test_predict_rejection():
    mock_db = MagicMock()
    override_database(mock_db)

    payload = valid_payload()
    payload.update({
        "person_age": 26,
        "person_education": "High School",
        "person_income": 30000,
        "person_emp_exp": 1,
        "loan_amnt": 12000,
        "loan_int_rate": 18,
        "loan_percent_income": 12000 / 30000,
        "cb_person_cred_hist_length": 2,
        "credit_score": 520,
        "previous_loan_defaults_on_file": "Yes",
    })

    try:
        with patch(
            "main.predict_loan",
            return_value=(0, 0.03, 0),
        ):
            response = client.post("/predict", json=payload)
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200

    data = response.json()
    assert data["prediction"] == 0
    assert data["decision"] == "Loan Rejected"
    assert data["probability"] == 0.03
    assert data["capability_score"] == 0

    mock_db.add.assert_called_once()
    mock_db.commit.assert_called_once()
    mock_db.close.assert_called_once()


def test_predict_borderline_probability():
    mock_db = MagicMock()
    override_database(mock_db)

    payload = valid_payload()

    try:
        with patch(
            "main.predict_loan",
            return_value=(0, 0.19, 8),
        ):
            response = client.post("/predict", json=payload)
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200

    data = response.json()
    assert data["prediction"] == 0
    assert data["decision"] == "Loan Rejected"
    assert data["probability"] == 0.19
    assert data["capability_score"] == 8

    mock_db.add.assert_called_once()
    mock_db.commit.assert_called_once()
    mock_db.close.assert_called_once()


def test_predict_database_failure():
    mock_db = MagicMock()
    mock_db.commit.side_effect = Exception("Database unavailable")
    override_database(mock_db)

    payload = valid_payload()

    try:
        with patch(
            "main.predict_loan",
            return_value=(1, 0.95, 8),
        ):
            response = client.post("/predict", json=payload)
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Failed to save loan application"
    )

    mock_db.rollback.assert_called_once()
    mock_db.close.assert_called_once()


def test_predict_model_failure():
    payload = valid_payload()

    with patch(
        "main.predict_loan",
        side_effect=Exception("Model unavailable"),
    ):
        response = client.post("/predict", json=payload)

    assert response.status_code == 500
    assert response.json()["detail"] == "Loan prediction failed"


def test_predict_database_commit_failure():
    payload = valid_payload()
    mock_db = MagicMock()
    mock_db.commit.side_effect = Exception("Database commit failed")
    override_database(mock_db)

    try:
        with patch(
            "main.predict_loan",
            return_value=(1, 0.95, 8),
        ):
            response = client.post("/predict", json=payload)
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Failed to save loan application"
    )
    mock_db.rollback.assert_called_once()
    mock_db.close.assert_called_once()


# --------------------------------------------------
# Prediction Response Schema Tests
# --------------------------------------------------

def test_predict_response_schema():
    mock_db = MagicMock()
    override_database(mock_db)

    payload = valid_payload()

    try:
        with patch(
            "main.predict_loan",
            return_value=(1, 0.95, 8),
        ):
            response = client.post("/predict", json=payload)
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200

    data = response.json()
    assert set(data.keys()) == {
        "prediction",
        "decision",
        "probability",
        "capability_score",
    }

    assert data["prediction"] == 1
    assert data["decision"] == "Loan Approved"
    assert isinstance(data["probability"], (int, float))
    assert 0 <= data["probability"] <= 1
    assert isinstance(data["capability_score"], int)
    assert 0 <= data["capability_score"] <= 9
    mock_db.close.assert_called_once()


def test_response_schema_rejects_invalid_probability():
    with pytest.raises(ValidationError):
        LoanPredictionResponse(
            prediction=1,
            decision="Loan Approved",
            probability=1.5,
            capability_score=8,
        )


def test_response_schema_rejects_mismatched_decision():
    with pytest.raises(ValidationError):
        LoanPredictionResponse(
            prediction=1,
            decision="Loan Rejected",
            probability=0.5,
            capability_score=5,
        )


# --------------------------------------------------
# Loan Status Tests
# --------------------------------------------------

def test_loan_status_not_found():
    response = client.get("/loan-status/999999999")

    assert response.status_code == 404
    assert response.json()["detail"] == (
        "Loan application not found"
    )


def test_loan_status_found():
    mock_db = MagicMock()
    mock_application = MagicMock()

    mock_application.id = 123
    mock_application.prediction = 1
    mock_application.decision = "Loan Approved"
    mock_application.probability = 0.95

    mock_db.query.return_value.filter.return_value.first.return_value = (
        mock_application
    )

    override_database(mock_db)

    try:
        response = client.get("/loan-status/123")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["application_id"] == 123
    assert response.json()["decision"] == "Loan Approved"
    assert response.json()["probability"] == 0.95
    mock_db.close.assert_called_once()


# --------------------------------------------------
# Loan Applications Pagination Tests
# --------------------------------------------------

def test_loan_applications_default_pagination():
    mock_db = MagicMock()
    mock_db.query.return_value.count.return_value = 0
    (
        mock_db.query.return_value
        .order_by.return_value
        .offset.return_value
        .limit.return_value
        .all.return_value
    ) = []

    override_database(mock_db)

    try:
        response = client.get("/loan-applications")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200

    data = response.json()
    assert data["page"] == 1
    assert data["limit"] == 10
    assert data["total"] == 0
    assert data["total_pages"] == 0
    assert data["applications"] == []

    mock_db.query.return_value.order_by.return_value.offset.assert_called_once_with(0)
    mock_db.query.return_value.order_by.return_value.offset.return_value.limit.assert_called_once_with(10)
    mock_db.close.assert_called_once()


def test_loan_applications_list():
    mock_db = MagicMock()
    mock_db.query.return_value.count.return_value = 1

    mock_application = MagicMock()
    mock_application.id = 1
    mock_application.prediction = 1
    mock_application.decision = "Loan Approved"
    mock_application.probability = 0.95

    (
        mock_db.query.return_value
        .order_by.return_value
        .offset.return_value
        .limit.return_value
        .all.return_value
    ) = [mock_application]

    override_database(mock_db)

    try:
        response = client.get("/loan-applications")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200

    data = response.json()
    assert isinstance(data, dict)
    assert data["page"] == 1
    assert data["limit"] == 10
    assert data["total"] == 1
    assert data["total_pages"] == 1
    assert len(data["applications"]) == 1
    assert data["applications"][0] == {
        "application_id": 1,
        "prediction": 1,
        "decision": "Loan Approved",
        "probability": 0.95,
    }
    mock_db.close.assert_called_once()


def test_loan_applications_empty():
    mock_db = MagicMock()
    mock_db.query.return_value.count.return_value = 0
    (
        mock_db.query.return_value
        .order_by.return_value
        .offset.return_value
        .limit.return_value
        .all.return_value
    ) = []

    override_database(mock_db)

    try:
        response = client.get("/loan-applications")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200

    data = response.json()
    assert data["page"] == 1
    assert data["limit"] == 10
    assert data["total"] == 0
    assert data["total_pages"] == 0
    assert data["applications"] == []
    mock_db.close.assert_called_once()


def test_loan_applications_custom_pagination():
    mock_db = MagicMock()
    mock_db.query.return_value.count.return_value = 25
    (
        mock_db.query.return_value
        .order_by.return_value
        .offset.return_value
        .limit.return_value
        .all.return_value
    ) = []

    override_database(mock_db)

    try:
        response = client.get(
            "/loan-applications?page=2&limit=5"
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200

    data = response.json()
    assert data["page"] == 2
    assert data["limit"] == 5
    assert data["total"] == 25
    assert data["total_pages"] == 5
    assert data["applications"] == []

    query = mock_db.query.return_value.order_by.return_value
    query.offset.assert_called_once_with(5)
    query.offset.return_value.limit.assert_called_once_with(5)
    mock_db.close.assert_called_once()


@pytest.mark.parametrize(
    "params",
    [
        "page=0",
        "page=-1",
        "limit=0",
        "limit=-1",
        "limit=101",
    ],
)
def test_loan_applications_invalid_pagination(params):
    response = client.get(f"/loan-applications?{params}")

    assert response.status_code == 400


def test_loan_applications_database_failure():
    mock_db = MagicMock()
    mock_db.query.return_value.count.side_effect = (
        Exception("Database connection failed")
    )
    override_database(mock_db)

    try:
        response = client.get("/loan-applications")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Failed to fetch loan applications"
    )
    mock_db.rollback.assert_called_once()
    mock_db.close.assert_called_once()


# --------------------------------------------------
# Database Session Lifecycle Tests
# --------------------------------------------------

def test_database_connection_failure():
    app.dependency_overrides.clear()

    with patch(
        "main.SessionLocal",
        side_effect=Exception("Database connection failed"),
    ):
        with pytest.raises(
            Exception,
            match="Database connection failed",
        ):
            next(get_db())


def test_get_db_closes_session():
    mock_db = MagicMock()

    with patch("main.SessionLocal", return_value=mock_db):
        db_generator = get_db()
        db = next(db_generator)

        assert db is mock_db

        db_generator.close()

    mock_db.close.assert_called_once()
