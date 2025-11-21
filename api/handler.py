from fastapi import HTTPException, Request
from api.types import create_user_request_validation, UserUpdate, update_user_request_validation, login_request_validation
from api.types import QuestionCreate, question_create_request_validation, Question, question_request_validation, question_get_request_validation,  question_update_request_validation, question_delete_request_validation
from shared.types import UserCreate, LoginRequest, Question, QuestionCreate
from services.user import UserService
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Handler:
    def __init__(self, user_service: UserService):
        self.user_service = user_service

    async def create_user(self, body: UserCreate) -> dict:
        # Validate the request body
        await create_user_request_validation(body)

        user_created = await self.user_service.create_user(user_data=body)

        return user_created
    
    async def get_users(self, request: Request) -> dict:
        email = request.state.user.get("email")

        if email is None:
            raise HTTPException(status_code=400, detail="User ID is required")
        
        if not isinstance(email, str):
            raise HTTPException(status_code=400, detail="User ID must be an integer")

        users = await self.user_service.get_users(email=email)
        return users

    async def update_user(self, request: Request, body: UserUpdate) -> dict:
        email = request.state.user.get("email")
        await update_user_request_validation(email, body)

        user_updated:dict = await self.user_service.update_user(email=email, user_data=body)

        return user_updated
    
    async def delete_user(self, request: Request) -> dict:
        email = request.state.user.get("email")
        
        if not email:
            raise HTTPException(status_code=400, detail="User ID is required")
        
        if not isinstance(email, str):
            raise HTTPException(status_code=400, detail="User ID must be an integer")

        user_deleted = await self.user_service.delete_user(email=email)

        return user_deleted

    async def login_user(self, body: LoginRequest) -> dict:
        await login_request_validation(body)

        user_logged_in = await self.user_service.login_user(body.email, body.password_hash)

        if not user_logged_in:
            raise HTTPException(status_code=401, detail="Invalid credentials")

        return user_logged_in
    
    async def create_question(self, body: QuestionCreate) -> dict:
        await question_create_request_validation(body)

        question_created = await self.user_service.create_question(question_data=body)

        return question_created
    
    async def get_questions(self, request: Request) -> dict:
        params = dict(request.query_params)
        await question_get_request_validation(params)

        questions = await self.user_service.get_questions(params=params)

        return questions
    
    async def update_question(self, body: Question) -> dict:
        await question_update_request_validation(body)

        question_updated = await self.user_service.update_question(question_data=body)

        return question_updated
    
    async def delete_question(self, request: Request) -> dict:
        params = dict(request.query_params)
        await question_delete_request_validation(params)

        question_deleted = await self.user_service.delete_question(params=params)

        return question_deleted
    
    
