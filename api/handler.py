from fastapi import HTTPException, Request
from api.types import create_user_request_validation, UserUpdate, update_user_request_validation, login_request_validation
from api.types import question_request_validation, question_get_request_validation, question_delete_request_validation, question_id_validation
from shared.types import UserCreate, LoginRequest, QuestionRequest, AnswerRequest
from services.user import UserService
from services.question import QuestionService
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Handler:
    def __init__(self, user_service: UserService, question_service: QuestionService):
        self.user_service = user_service
        self.question_service = question_service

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
    
    async def create_question(self, body: QuestionRequest) -> dict:
        await question_request_validation(body)

        question_created = await self.question_service.create_question(question_data=body)

        return question_created
    
    async def get_questions(self, question_id: str) -> dict:
        
        await question_id_validation(question_id)

        question = await self.question_service.get_question(question_id=question_id)

        return question
    
    async def update_question(self, question_id: str, body: QuestionRequest) -> dict:
        await question_id_validation(question_id)
        await question_request_validation(body)

        question_updated = await self.question_service.update_question(question_id=question_id, question_data=body)

        return question_updated
    
    async def delete_question(self, question_id: str) -> dict:
        await question_id_validation(question_id)

        question_deleted = await self.question_service.delete_question(question_id=question_id)

        return question_deleted
    
    async def submit_answer(self, question_id: str, body: AnswerRequest) -> dict:
        await question_id_validation(question_id)
        
        if not body.answer or not body.answer.strip():
            logger.error("Answer is required")
            raise HTTPException(status_code=400, detail="Answer is required")

        result = await self.question_service.submit_answer(question_id=question_id, answer=body.answer)

        return result
    
    async def search_questions(self, subject: str = None, difficulty: str = None) -> dict:
        """
        Busca perguntas por matéria e/ou dificuldade.
        Valida os parâmetros se fornecidos.
        """
        # Validar dificuldade se fornecida
        if difficulty and difficulty not in ["Easy", "Medium", "Hard"]:
            logger.error(f"Invalid difficulty: {difficulty}")
            raise HTTPException(status_code=400, detail="Difficulty must be one of: Easy, Medium, Hard")
        
        # Validar subject se fornecido
        if subject and not subject.strip():
            logger.error("Subject cannot be empty")
            raise HTTPException(status_code=400, detail="Subject cannot be empty")
        
        result = await self.question_service.search_questions(
            subject=subject.strip() if subject else None,
            difficulty=difficulty
        )

        return result
    
    
