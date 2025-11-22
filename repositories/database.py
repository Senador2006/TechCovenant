from shared.types import User
from datetime import datetime
from pydantic import BaseModel, Field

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
            title VARCHAR(255) NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            user_email VARCHAR(255) REFERENCES users(email) ON DELETE CASCADE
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
        INSERT INTO question (title, content, user_email) 
        VALUES ($1, $2, $3) 
        RETURNING id, title, content, created_at, updated_at, user_email
        """
        return await self.connection.fetchrow(
            query,
            question_data.title,
            question_data.content,
            question_data.user_email
        )
    
    async def get_question_by_id(self, question_id: str):
        query = "SELECT * FROM question WHERE id = $1"
        return await self.connection.fetchrow(query, question_id)
    
    async def update_question(self, question_id: str, question_data):
        query = """
        UPDATE question 
        SET title = $1, content = $2, updated_at = $3
        WHERE id = $4
        RETURNING id, title, content, created_at, updated_at, user_email
        """
        return await self.connection.fetchrow(
            query,
            question_data.title,
            question_data.content,
            datetime.utcnow(),
            question_id
        )
    
    async def delete_question(self, question_id: str, question_data):
        query = "DELETE FROM question WHERE id = $1 RETURNING id"
        return await self.connection.fetchrow(query, question_id)
    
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
    
    