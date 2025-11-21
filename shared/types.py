from pydantic import BaseModel, Field
from datetime import datetime

class UserCreate(BaseModel):
    email:         str
    password_hash: str
    
class LoginRequest(BaseModel):
    email: str
    password_hash: str

class UserProgress(BaseModel):
    UserID :           str
    CompletedLevels:   str      
    CurrentLevel:      str 
    CompletedMissions: str     
    Achievements:      str   
    LastActivity:      datetime = Field(default_factory=datetime.utcnow)

class QuestionCreate(BaseModel):
    Difficulty:    str 
    Subject:       str  
    Context:       str   
    Question:      str    
    Options:       str
    CorrectAnswer: int     
    Explanation:   str    
    XPValue:       int

class Question(BaseModel):
    ID:            str
    Difficulty:    str 
    Subject:       str  
    Context:       str   
    Question:      str    
    Options:       str
    CorrectAnswer: int     
    Explanation:   str    
    XPValue:       int       
    CreatedAt:     datetime = Field(default_factory=datetime.utcnow)

class UserAnswer(BaseModel):
    ID:          str
    UserID:      str
    QuestionID:  str
    Answer:      int      
    IsCorrect:   bool
    TimeSpent:   int 
    AnsweredAt:  datetime = Field(default_factory=datetime.utcnow)

class Mission(BaseModel):
    ID:           str
    Title:        str
    Description:  str
    Type:         str
    XPReward:     int
    Requirements: str
    ExpiresAt:    datetime = None

class Level(BaseModel):
    ID:          str
    Number:      int      
    Name:        str
    Difficulty:  str   
    Subject:     str
    Questions:   str
    RequiredXP:  int       
    Unlocked:    bool       

class Achievement(BaseModel):
    ID:          str  
    Title:       str
    Description: str
    Icon:        str
    XPReward:   int 
    UnlockedAt:  datetime = None 
class User(BaseModel):
    email: str
    password_hash: str
    created_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    updated_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    is_active: bool = True