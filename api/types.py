from shared.types import UserCreate, LoginRequest
from fastapi import HTTPException
from pydantic import BaseModel
import logging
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

class QuestionCreate(BaseModel):
    text: str = ""
    answer: str = ""

async def question_create_request_validation(body: Question):
    if not body.text:
        logger.error("Question text is required")
        raise HTTPException(status_code=400, detail="Question text is required")
    if not body.answer:
        logger.error("Question answer is required")
        raise HTTPException(status_code=400, detail="Question answer is required")
    
class Question(BaseModel):
    id: int = 0
    text: str = ""
    answer: str = ""

async def question_request_validation(body: Question):
    if not body.text:
        logger.error("Question text is required")
        raise HTTPException(status_code=400, detail="Question text is required")
    if not body.answer:
        logger.error("Question answer is required")
        raise HTTPException(status_code=400, detail="Question answer is required")

async def question_update_request_validation(body: Question):
    if not (body.text or body.answer):
        logger.error("At least one field must be provided for question update")
        raise HTTPException(status_code=400, detail="At least one field must be provided in question update body")
    
async def question_get_request_validation(question_id: int):
    if question_id <= 0:
        logger.error("Invalid question ID")
        raise HTTPException(status_code=400, detail="Invalid question ID")

async def question_delete_request_validation(question_id: int):
    if question_id <= 0:
        logger.error("Invalid question ID")
        raise HTTPException(status_code=400, detail="Invalid question ID")
