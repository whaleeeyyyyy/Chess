from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    rating: int
    games_played: int
    wins: int
    losses: int
    draws: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class GameSubmit(BaseModel):
    opponent_id: Optional[int] = None  # None for computer games
    game_type: str  # 'friend' or 'computer'
    result: str  # 'white_win', 'black_win', 'draw'
    moves: Optional[str] = None

class GameResponse(BaseModel):
    id: int
    white_player_id: int
    black_player_id: Optional[int]
    winner_id: Optional[int]
    game_type: str
    result: str
    white_rating_before: int
    white_rating_after: int
    black_rating_before: Optional[int]
    black_rating_after: Optional[int]
    played_at: datetime
    
    class Config:
        from_attributes = True

class LeaderboardEntry(BaseModel):
    rank: int
    username: str
    rating: int
    games_played: int
    wins: int
    losses: int
    draws: int
    win_rate: float

class UserRankResponse(BaseModel):
    rank: int
    total_players: int
    user: UserResponse