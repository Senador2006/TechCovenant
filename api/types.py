from shared.types import UserCreate, LoginRequest, QuestionRequest
from fastapi import HTTPException
from pydantic import BaseModel
import logging
import json
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class UserUpdate(BaseModel):
    email: str = ""
    password_hash: str = ""
    is_active: bool = False

def validate_email(email: str, field_name="Email"):
    if not email:
        logger.error(f"{field_name} is required")
        raise HTTPException(status_code=400, detail=f"{field_name} is required")
    if "@" not in email or "." not in email.split("@")[-1]:
        logger.error(f"{field_name} is not valid")
        raise HTTPException(status_code=400, detail=f"{field_name} is not valid")

def validate_password(password_hash: str):
    if not password_hash:
        logger.error("password_hash is required")
        raise HTTPException(status_code=400, detail="password_hash is required")

async def create_user_request_validation(body: UserCreate):
    validate_email(body.email)
    validate_password(body.password_hash)

async def update_user_request_validation(email: str, body: UserUpdate):
    validate_email(email, "Email")
    if not (body.email or body.password_hash or body.is_active):
        logger.error("At least one field must be provided for update")
        raise HTTPException(status_code=400, detail="At least one field must be provided in update body")
    if body.email:
        validate_email(body.email, "Email in update body")

async def login_request_validation(body: LoginRequest):
    validate_email(body.email)
    validate_password(body.password_hash)

async def question_id_validation(question_id: str):
    if not question_id:
        logger.error("Question ID is required")
        raise HTTPException(status_code=400, detail="Question ID is required")
    if not isinstance(question_id, str) or not question_id.strip():
        logger.error("Question ID must be a non-empty string")
        raise HTTPException(status_code=400, detail="Question ID must be a non-empty string")

async def question_get_request_validation(params: dict):
    if "id" not in params:
        logger.error("Question ID is required")
        raise HTTPException(status_code=400, detail="Question ID is required")
    question_id_validation(params["id"])

async def question_delete_request_validation(params: dict):
    if "id" not in params:
        logger.error("Question ID is required")
        raise HTTPException(status_code=400, detail="Question ID is required")
    question_id_validation(params["id"])

async def question_request_validation(body: QuestionRequest):
    # Difficulty
    if not body.Difficulty or body.Difficulty not in ["Easy", "Medium", "Hard"]:
        logger.error("Invalid or missing Difficulty")
        raise HTTPException(status_code=400, detail="Invalid or missing Difficulty")

    # Subject
    if not body.Subject or not body.Subject.strip():
        logger.error("Subject is required")
        raise HTTPException(status_code=400, detail="Subject is required")

    # Context
    if not body.Context or not body.Context.strip():
        logger.error("Context is required")
        raise HTTPException(status_code=400, detail="Context is required")

    # Question text
    if not body.Question or not body.Question.strip():
        logger.error("Question text is required")
        raise HTTPException(status_code=400, detail="Question text is required")

    # Options (aceita dict mapping id->text ou lista de objetos com 'id' e 'text')
    if not body.Options or not (isinstance(body.Options, dict) or isinstance(body.Options, list)):
        logger.error("Options are required and must be a dict or a list of objects")
        raise HTTPException(status_code=400, detail="Options are required and must be a dict or a list of objects")

    option_ids = set()

    if isinstance(body.Options, dict):
        if len(body.Options) < 2:
            logger.error("At least two options are required")
            raise HTTPException(status_code=400, detail="At least two options are required")
        for key, val in body.Options.items():
            if not isinstance(key, str) or not key.strip():
                logger.error("Each option id must be a non-empty string")
                raise HTTPException(status_code=400, detail="Each option id must be a non-empty string")
            if not isinstance(val, str) or not val.strip():
                logger.error(f"Option '{key}' must have a non-empty text")
                raise HTTPException(status_code=400, detail=f"Option '{key}' must have a non-empty text")
            option_ids.add(key.strip())
    else: 
        logger.error("Options invalid format, only dict format is supported")
        raise HTTPException(status_code=400, detail="Options invalid format, only dict format is supported")
    
    # CorrectAnswer (agora string referenciando o 'id' de uma opção)
    if body.CorrectAnswer is None:
        logger.error("CorrectAnswer is required")
        raise HTTPException(status_code=400, detail="CorrectAnswer is required")

    if not isinstance(body.CorrectAnswer, str) or not body.CorrectAnswer.strip():
        logger.error("CorrectAnswer must be a non-empty string")
        raise HTTPException(status_code=400, detail="CorrectAnswer must be a non-empty string")

    if body.CorrectAnswer.strip() not in option_ids:
        logger.error("CorrectAnswer must match the 'id' of one of the Options")
        raise HTTPException(status_code=400, detail="CorrectAnswer must match the 'id' of one of the Options")

    # Explanation
    if not body.Explanation or not body.Explanation.strip():
        logger.error("Explanation is required")
        raise HTTPException(status_code=400, detail="Explanation is required")

    # XPValue
    if body.XPValue is None or not isinstance(body.XPValue, int) or body.XPValue < 0:
        logger.error("XPValue must be a non-negative integer")
        raise HTTPException(status_code=400, detail="XPValue must be a non-negative integer")
    
async def question_get_request_validation(question_id: int):
    if question_id <= 0:
        logger.error("Invalid question ID")
        raise HTTPException(status_code=400, detail="Invalid question ID")

async def question_delete_request_validation(question_id: int):
    if question_id <= 0:
        logger.error("Invalid question ID")
        raise HTTPException(status_code=400, detail="Invalid question ID")
