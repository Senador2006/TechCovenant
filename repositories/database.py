from shared.types import User
from datetime import datetime
from pydantic import BaseModel, Field
import json

class Database:
    def __init__(self, connection):
        self.connection = connection

    async def initialize_database(self):
        query = """
        CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

        CREATE TABLE IF NOT EXISTS users (
            email VARCHAR(255) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            is_active BOOLEAN DEFAULT TRUE
        );

        CREATE TABLE IF NOT EXISTS question(
            id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
            difficulty VARCHAR(50) NOT NULL,
            subject VARCHAR(255) NOT NULL,
            context TEXT NOT NULL,
            question TEXT NOT NULL,
            options JSONB NOT NULL,
            correct_answer VARCHAR(255) NOT NULL,
            explanation TEXT NOT NULL,
            xp_value INT NOT NULL,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );

        CREATE TABLE IF NOT EXISTS missions(
            id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
            title VARCHAR(255) NOT NULL,
            description TEXT NOT NULL,
            type VARCHAR(100) NOT NULL,
            xpreward INT NOT NULL,
            requirements TEXT,
            expiresat TIMESTAMP WITH TIME ZONE
        );

        CREATE TABLE IF NOT EXISTS level(
            id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
            number INT NOT NULL,
            name VARCHAR(255) NOT NULL,
            difficulty VARCHAR(100) NOT NULL,
            subject VARCHAR(100) NOT NULL,
            questions TEXT,
            requiredxp INT NOT NULL,
            unlocked BOOLEAN DEFAULT FALSE
        );

        CREATE TABLE IF NOT EXISTS achievment(
            id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
            title VARCHAR(255) NOT NULL,
            description TEXT NOT NULL,
            icon VARCHAR(255),
            xpreward INT NOT NULL,
            unlockedat TIMESTAMP WITH TIME ZONE
        );
        """
        await self.connection.execute(query)

    async def create_user(self, user_data: User):
        query = """
        INSERT INTO users (email, password_hash, created_at, updated_at, is_active) 
        VALUES ($1, $2, $3, $4, $5) 
        RETURNING email, created_at, updated_at, is_active
        """
        return await self.connection.fetchrow(
            query,
            user_data.email,
            user_data.password_hash,
            user_data.created_at,
            user_data.updated_at,
            user_data.is_active
        )
    
    async def get_user_by_any_field(self, field, value):
        query = f"SELECT * FROM users WHERE {field} = $1"
        return await self.connection.fetchrow(query, value)
    
    async def update_user(self, previous_email: str, user_data: User):
        query = """
        UPDATE users 
        SET email = $1, password_hash = $2, updated_at = $3, is_active = $4
        WHERE email = $5
        RETURNING email, created_at, updated_at, is_active
        """
        return await self.connection.fetchrow(
            query,
            user_data.email,
            user_data.password_hash,
            user_data.updated_at,
            user_data.is_active,
            previous_email
        )
    
    async def delete_user(self, email: str):
        query = "DELETE FROM users WHERE email = $1 RETURNING email"
        return await self.connection.fetchrow(query, email)
    
    async def create_question(self, question_data):
        query = """
        INSERT INTO question (difficulty, subject, context, question, options, correct_answer, explanation, xp_value) 
        VALUES ($1, $2, $3, $4, $5::jsonb, $6, $7, $8)
        RETURNING id, difficulty, subject, context, question, options, correct_answer, explanation, xp_value, created_at, updated_at
        """
        
        options_json = json.dumps(question_data.Options) if not isinstance(question_data.Options, str) else question_data.Options
        return await self.connection.fetchrow(
            query,
            question_data.Difficulty,
            question_data.Subject,
            question_data.Context,
            question_data.Question,
            options_json,
            question_data.CorrectAnswer,
            question_data.Explanation,
            question_data.XPValue,
        )

    async def get_question_by_id(self, question_id: str):
        query = "SELECT * FROM question WHERE id = $1"
        return await self.connection.fetchrow(query, question_id)

    async def update_question(self, question_id: str, question_data):
        query = """
        UPDATE question 
        SET difficulty = $1,
            subject = $2,
            context = $3,
            question = $4,
            options = $5::jsonb,
            correct_answer = $6,
            explanation = $7,
            xp_value = $8,
            updated_at = $9
        WHERE id = $10
        RETURNING id, difficulty, subject, context, question, options, correct_answer, explanation, xp_value, created_at, updated_at
        """
        options_json = json.dumps(question_data.Options) if not isinstance(question_data.Options, str) else question_data.Options
        return await self.connection.fetchrow(
            query,
            question_data.Difficulty,
            question_data.Subject,
            question_data.Context,
            question_data.Question,
            options_json,
            question_data.CorrectAnswer,
            question_data.Explanation,
            question_data.XPValue,
            datetime.utcnow(),
            question_id
        )

    async def delete_question(self, question_id: str):
        query = "DELETE FROM question WHERE id = $1 RETURNING id"
        return await self.connection.fetchrow(query, question_id)
    
    async def search_questions(self, subject: str = None, difficulty: str = None):
        """
        Busca perguntas por matéria e/ou dificuldade.
        Se ambos os parâmetros forem None, retorna todas as perguntas.
        """
        conditions = []
        params = []
        param_index = 1
        
        if subject:
            conditions.append(f"subject = ${param_index}")
            params.append(subject)
            param_index += 1
        
        if difficulty:
            conditions.append(f"difficulty = ${param_index}")
            params.append(difficulty)
            param_index += 1
        
        if conditions:
            where_clause = "WHERE " + " AND ".join(conditions)
        else:
            where_clause = ""
        
        query = f"SELECT * FROM question {where_clause} ORDER BY created_at DESC"
        return await self.connection.fetch(query, *params)
    
    async def get_missions_by_type(self, mission_type: str):
        query = "SELECT * FROM missions WHERE type = $1"
        return await self.connection.fetch(query, mission_type)
    
    async def get_levels_by_difficulty(self, difficulty: str):
        query = "SELECT * FROM level WHERE difficulty = $1"
        return await self.connection.fetch(query, difficulty)
    
    async def get_achievements_unlocked_after(self, date: datetime):
        query = "SELECT * FROM achievment WHERE unlockedat > $1"
        return await self.connection.fetch(query, date)
    
    async def close(self):
        await self.connection.close()
    
    