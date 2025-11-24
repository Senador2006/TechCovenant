import bcrypt
from fastapi import HTTPException
from api.types import UserCreate, UserUpdate
from repositories.database import Database
from services.auth import AuthService
from shared.types import QuestionRequest
from shared.hash import hash_any_string
from services.types import validate_update_fields
from time import time
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class QuestionService():
    def __init__(self, database: Database):
        self.database = database

    async def create_question(self, question_data: QuestionRequest) -> dict:
        # Create question in the database
        inserted_question = await self.database.create_question(question_data)

        # Check if the question was inserted successfully
        if not inserted_question:
            logger.error("Failed to create question in the database")
            raise HTTPException(status_code=500, detail="Failed to create question")
    
        return {"message": "Question created successfully", "id": str(inserted_question["id"])}
    
    async def get_question(self, question_id: str) -> dict:
        retrieved_question = await self.database.get_question_by_id(question_id)

        if not retrieved_question:
            logger.error("Question not found")
            raise HTTPException(status_code=404, detail="Question not found")
        
        question = {
            "id": str(retrieved_question["id"]),
            "difficulty": retrieved_question["difficulty"],
            "subject": retrieved_question["subject"],
            "context": retrieved_question["context"],
            "question": retrieved_question["question"],
            "options": retrieved_question["options"],
            "correct_answer": retrieved_question["correct_answer"],
            "explanation": retrieved_question["explanation"],
            "xp_value": retrieved_question["xp_value"],
            "created_at": retrieved_question["created_at"],
            "updated_at": retrieved_question["updated_at"]
        }

        return question
    
    async def delete_question(self, question_id: str) -> dict:
        retrieved_question = await self.database.get_question_by_id(question_id)

        if not retrieved_question:
            logger.error("Question not found")
            raise HTTPException(status_code=404, detail="Question not found")
        
        deleted = await self.database.delete_question(question_id)

        if not deleted:
            logger.error("Failed to delete question")
            raise HTTPException(status_code=500, detail="Failed to delete question")

        return {"message": "Question deleted successfully", "id": question_id}
    
    async def update_question(self, question_id: str, question_data: QuestionRequest) -> dict:
        fetched_question = await self.database.get_question_by_id(question_id)
        logger.info(f"Fetched question: {fetched_question}")
        if not fetched_question:
            logger.error("Question not found")
            raise HTTPException(status_code=404, detail="Question not found")

        updated_question = await self.database.update_question(question_id, question_data)

        if not updated_question:
            logger.error("Failed to update question")
            raise HTTPException(status_code=500, detail="Failed to update question")

        return {"message": "Question updated successfully", "id": question_id}
    
    async def submit_answer(self, question_id: str, answer: str) -> dict:
        # Buscar a pergunta pelo ID
        retrieved_question = await self.database.get_question_by_id(question_id)

        if not retrieved_question:
            logger.error("Question not found")
            raise HTTPException(status_code=404, detail="Question not found")
        
        # Obter a resposta correta
        correct_answer = retrieved_question["correct_answer"]
        
        # Comparar a resposta fornecida com a resposta correta
        is_correct = answer.strip() == correct_answer.strip()
        
        return {
            "question_id": question_id,
            "is_correct": is_correct,
            "correct_answer": correct_answer,
            "explanation": retrieved_question["explanation"]
        }
    
    async def search_questions(self, subject: str = None, difficulty: str = None) -> dict:
        """
        Busca perguntas por matéria e/ou dificuldade.
        Retorna uma lista de perguntas que correspondem aos critérios.
        """
        questions = await self.database.search_questions(subject=subject, difficulty=difficulty)
        
        questions_list = []
        for question in questions:
            questions_list.append({
                "id": str(question["id"]),
                "difficulty": question["difficulty"],
                "subject": question["subject"],
                "context": question["context"],
                "question": question["question"],
                "options": question["options"],
                "correct_answer": question["correct_answer"],
                "explanation": question["explanation"],
                "xp_value": question["xp_value"],
                "created_at": question["created_at"],
                "updated_at": question["updated_at"]
            })
        
        return {
            "questions": questions_list,
            "count": len(questions_list)
        }