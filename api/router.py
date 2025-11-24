from fastapi import APIRouter, Depends, Request, Query
from fastapi.security import HTTPBearer
from api.types import UserCreate, UserUpdate
from shared.types import LoginRequest, QuestionRequest, AnswerRequest
from repositories.database import Database
from services.user import UserService
from services.auth import AuthService
from services.question import QuestionService
from api.handler import Handler
from repositories.connection import connect_to_postgres, test_connection_db
from dotenv import load_dotenv
from typing import Optional
import os
import logging

# Carregar variáveis de ambiente do arquivo .env
load_dotenv()

logger = logging.getLogger(__name__)

router = APIRouter()


@router.on_event("startup")
async def startup_events():
    global connection, database_instance, user_service, handler, auth, question_service

    try:
        # Carregar variáveis de ambiente
        db_admin = os.getenv("DB_ADMIN", "")
        db_password = os.getenv("DB_PASSWORD", "")
        db_name = os.getenv("DB_NAME", "")
        db_host = os.getenv("DB_HOST", "")
        db_port = os.getenv("DB_PORT", "5432")
        
        # Log para debug (sem mostrar a senha completa)
        logger.info(f"Connecting to database: {db_name} at {db_host}:{db_port} as user {db_admin}")
        
        connection = await connect_to_postgres(
            admin=db_admin,
            password=db_password,
            database=db_name,
            host=db_host,
            port=int(db_port) if db_port else 5432,
        )

        database_instance = Database(connection)
        await database_instance.initialize_database()
        auth_service = AuthService(
            secret_key=os.getenv("SECRET_KEY", ""),
            expiration_time_in_seconds=int(os.getenv("EXPIRATION_TIME", ""))
        )
        user_service = UserService(database_instance, auth_service)
        question_service = QuestionService(database_instance)

        handler = Handler(user_service, question_service)
        
        # Teste de conexão já foi feito na função connect_to_postgres
        logger.info("Application startup completed successfully")
    except Exception as e:
        logger.error(f"Application startup failed: {e}")
        raise

@router.on_event("shutdown")
async def shutdown_event():
    if connection:
        await connection.close()

# CRUD Users
@router.post("/users", tags=["users"], status_code=201)
async def create_user(body: UserCreate) -> dict:
    user_created = await handler.create_user(body)

    return user_created

@router.get("/users/get", tags=["users"], dependencies=[Depends(HTTPBearer())])
async def get_users(request: Request) -> dict:
    user_returned = await handler.get_users(request)

    return user_returned

@router.put("/users/update", tags=["users"], dependencies=[Depends(HTTPBearer())])
async def update_user(request: Request, body: UserUpdate) -> dict:
    user_updated = await handler.update_user(request, body)
    
    return user_updated

@router.delete("/users/delete", tags=["users"], dependencies=[Depends(HTTPBearer())])
async def delete_user(request: Request) -> dict:
    user_deleted = await handler.delete_user(request)

    return user_deleted

# Login
@router.post("/login", tags=["auth"])
async def login(body: LoginRequest) -> dict:
    user_logged_in = await handler.login_user(body)

    return user_logged_in

# CRUD Questions
@router.post("/questions", tags=["questions"], dependencies=[Depends(HTTPBearer())])
async def create_question(body: QuestionRequest) -> dict:
    question_created = await handler.create_question(body)

    return question_created

@router.get("/questions", tags=["questions"], dependencies=[Depends(HTTPBearer())])
async def search_questions(
    request: Request,
    subject: Optional[str] = Query(None, description="Filtrar por matéria"),
    difficulty: Optional[str] = Query(None, description="Filtrar por dificuldade (Easy, Medium, Hard)")
) -> dict:
    """
    Busca perguntas por matéria e/ou dificuldade.
    Pode ser usado sem parâmetros para retornar todas as perguntas,
    ou com um ou ambos os parâmetros para filtrar.
    """
    questions_result = await handler.search_questions(subject=subject, difficulty=difficulty)
    
    return questions_result

@router.get("/questions/{question_id}", tags=["questions"], dependencies=[Depends(HTTPBearer())])
async def get_questions(question_id: str, request: Request) -> dict:
    question_returned = await handler.get_questions(question_id)

    return question_returned

@router.put("/questions/{question_id}", tags=["questions"], dependencies=[Depends(HTTPBearer())])
async def update_question(question_id: str, request: Request, body: QuestionRequest) -> dict:
    question_updated = await handler.update_question(question_id, body)
    
    return question_updated

@router.delete("/questions/{question_id}", tags=["questions"], dependencies=[Depends(HTTPBearer())])
async def delete_question(question_id: str, request: Request) -> dict:
    question_deleted = await handler.delete_question(question_id)

    return question_deleted

@router.post("/questions/{question_id}/answer", tags=["questions"], dependencies=[Depends(HTTPBearer())])
async def submit_answer(question_id: str, request: Request, body: AnswerRequest) -> dict:
    answer_result = await handler.submit_answer(question_id, body)

    return answer_result


