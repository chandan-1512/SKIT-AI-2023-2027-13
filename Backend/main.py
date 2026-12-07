
import logging

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Literal
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field, model_validator

from model.predict import predict_loan
from app.database import SessionLocal
from app.models import LoanApplication as LoanApplicationDB


# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("backend.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


app = FastAPI(
    title="AI Powered Loan Approval API",
    description="Loan prediction and application management API",
    version="1.0.0"
)
# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"]
)

# Database session dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Health check
@app.get("/")
def home():
    logger.info("Health check endpoint accessed")

    return {
        "message": "Backend is running successfully"
    }


class LoanPredictionResponse(BaseModel):
    prediction: Literal[0, 1]
    decision: Literal["Loan Approved", "Loan Rejected"]
    probability: float = Field(ge=0, le=1)
    capability_score: int = Field(ge=0, le=9)

    @model_validator(mode="after")
    def validate_decision(self):
        expected = (
            "Loan Approved"
            if self.prediction == 1
            else "Loan Rejected"
        )

        if self.decision != expected:
            raise ValueError("Decision does not match prediction")

        return self


# Loan application request schema
class LoanApplication(BaseModel):

    person_age: float = Field(gt=0)

    person_gender: Literal["Male", "Female"]

    person_education: Literal[
        "Bachelor",
        "Doctorate",
        "High School",
        "Master"
    ]

    person_income: float = Field(gt=0)
    person_emp_exp: int = Field(ge=0)

    person_home_ownership: Literal[
        "OTHER",
        "OWN",
        "RENT"
    ]

    loan_amnt: float = Field(gt=0)

    loan_intent: Literal[
        "EDUCATION",
        "HOMEIMPROVEMENT",
        "MEDICAL",
        "PERSONAL",
        "VENTURE"
    ]

    loan_int_rate: float = Field(gt=0)
    loan_percent_income: float = Field(ge=0, le=1)

    cb_person_cred_hist_length: float = Field(ge=0)
    credit_score: int = Field(ge=300, le=850)

    previous_loan_defaults_on_file: Literal["Yes", "No"]

    @model_validator(mode="after")
    def validate_loan_percent_income(self):
        expected_ratio = self.loan_amnt / self.person_income

        if abs(self.loan_percent_income - expected_ratio) > 0.01:
            raise ValueError(
                "loan_percent_income must match loan_amnt / person_income"
            )

        return self


# Loan prediction API
@app.post("/predict", response_model=LoanPredictionResponse)
def predict(
    application: LoanApplication,
    db: Session = Depends(get_db)
):
    applicant_data = application.model_dump()

    # Run trained ML model
    try:
        prediction, probability, capability_score = predict_loan(
            applicant_data
        )

    except Exception:
        logger.exception("Loan prediction failed")

        raise HTTPException(
            status_code=500,
            detail="Loan prediction failed"
        )

    # Generate decision
    if prediction == 1:
        decision = "Loan Approved"
    else:
        decision = "Loan Rejected"

    # Log prediction result
    logger.info(
        "Prediction completed | Decision: %s | Probability: %.4f | Capability Score: %s",
        decision,
        probability,
        capability_score
    )

    # Prepare database record
    db_application = LoanApplicationDB(
        **applicant_data,
        prediction=int(prediction),
        decision=decision,
        probability=float(probability)
    )

    # Save record with transaction rollback on failure
    try:
        db.add(db_application)
        db.commit()
        db.refresh(db_application)

        logger.info("Loan application saved successfully")

    except Exception:
        logger.exception("Failed to save loan application")

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Failed to save loan application"
        )

    return {
        "prediction": int(prediction),
        "decision": decision,
        "probability": round(float(probability), 4),
        "capability_score": capability_score
    }


# Retrieve a specific loan application's status
@app.get("/loan-status/{application_id}")
# def loan_status(
#     application_id: int,
#     db: Session = Depends(get_db)
# ):
#     application = db.query(LoanApplicationDB).filter(
#         LoanApplicationDB.id == application_id
#     ).first()

#     if application is None:
#         logger.warning(
#             "Loan application not found | ID: %s",
#             application_id
#         )

#         raise HTTPException(
#             status_code=404,
#             detail="Loan application not found"
#         )

#     return {
#         "application_id": application.id,
#         "prediction": application.prediction,
#         "decision": application.decision,
#         "probability": round(float(application.probability), 4)
#     }
# Retrieve a specific loan application's status
@app.get("/loan-status/{application_id}")
def loan_status(
    application_id: int,
    db: Session = Depends(get_db)
):
    try:
        application = db.query(LoanApplicationDB).filter(
            LoanApplicationDB.id == application_id
        ).first()

        if application is None:
            logger.warning(
                "Loan application not found | ID: %s",
                application_id
            )

            raise HTTPException(
                status_code=404,
                detail="Loan application not found"
            )

        return {
            "application_id": application.id,
            "prediction": application.prediction,
            "decision": application.decision,
            "probability": round(float(application.probability), 4)
        }

    except HTTPException:
        raise

    except Exception:
        logger.exception(
            "Failed to fetch loan application | ID: %s",
            application_id
        )
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Failed to fetch loan application"
        )


# Retrieve loan applications with pagination
@app.get("/loan-applications")
# def get_all_applications(
#     page: int = 1,
#     limit: int = 10,
#     db: Session = Depends(get_db)
# ):
#     # Validate pagination parameters
#     if page < 1:
#         raise HTTPException(
#             status_code=400,
#             detail="Page must be greater than or equal to 1"
#         )

#     if limit < 1 or limit > 100:
#         raise HTTPException(
#             status_code=400,
#             detail="Limit must be between 1 and 100"
#         )

#     # Get total number of applications
#     total = db.query(LoanApplicationDB).count()

#     # Fetch only the requested page
#     applications = (
#         db.query(LoanApplicationDB)
#         .order_by(LoanApplicationDB.id.desc())
#         .offset((page - 1) * limit)
#         .limit(limit)
#         .all()
#     )

#     # Calculate total pages
#     total_pages = (total + limit - 1) // limit

#     logger.info(
#         "Loan applications retrieved | Page: %s | Limit: %s | Count: %s",
#         page,
#         limit,
#         len(applications)
#     )

#     return {
#         "page": page,
#         "limit": limit,
#         "total": total,
#         "total_pages": total_pages,
#         "applications": [
#             {
#                 "application_id": application.id,
#                 "prediction": application.prediction,
#                 "decision": application.decision,
#                 "probability": round(float(application.probability), 4)
#             }
#             for application in applications
#         ]
#     }
# Retrieve loan applications with pagination
@app.get("/loan-applications")
def get_all_applications(
    page: int = 1,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    # Validate pagination parameters
    if page < 1:
        raise HTTPException(
            status_code=400,
            detail="Page must be greater than or equal to 1"
        )

    if limit < 1 or limit > 100:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 100"
        )

    try:
        # Get total number of applications
        total = db.query(LoanApplicationDB).count()

        # Fetch only the requested page
        applications = (
            db.query(LoanApplicationDB)
            .order_by(LoanApplicationDB.id.desc())
            .offset((page - 1) * limit)
            .limit(limit)
            .all()
        )

        # Calculate total pages
        total_pages = (total + limit - 1) // limit

        logger.info(
            "Loan applications retrieved | Page: %s | Limit: %s | Count: %s",
            page,
            limit,
            len(applications)
        )

        return {
            "page": page,
            "limit": limit,
            "total": total,
            "total_pages": total_pages,
            "applications": [
                {
                    "application_id": application.id,
                    "prediction": application.prediction,
                    "decision": application.decision,
                    "probability": round(float(application.probability), 4)
                }
                for application in applications
            ]
        }

    except Exception:
        logger.exception("Failed to fetch loan applications")
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Failed to fetch loan applications"
        )