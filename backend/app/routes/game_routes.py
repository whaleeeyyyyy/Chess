from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import User, Game
from ..schemas import GameSubmit, GameResponse
from ..auth import get_current_user
from ..leaderboard import update_leaderboard, calculate_elo_change

router = APIRouter(prefix="/api/games", tags=["games"])

COMPUTER_RATING = 1200  # Default computer rating

@router.post("/submit", response_model=GameResponse)
def submit_game(
    game_data: GameSubmit,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit a completed game and update ratings"""
    
    # Determine players
    white_player = current_user
    black_player = None
    
    if game_data.game_type == "friend":
        if not game_data.opponent_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Opponent ID required for friend games"
            )
        black_player = db.query(User).filter(User.id == game_data.opponent_id).first()
        if not black_player:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Opponent not found"
            )
    
    # Store ratings before game
    white_rating_before = white_player.rating
    black_rating_before = black_player.rating if black_player else COMPUTER_RATING
    
    # Calculate rating changes
    if game_data.result == "white_win":
        white_result = 1.0
        black_result = 0.0
        winner_id = white_player.id
        white_player.wins += 1
        if black_player:
            black_player.losses += 1
    elif game_data.result == "black_win":
        white_result = 0.0
        black_result = 1.0
        winner_id = black_player.id if black_player else None
        white_player.losses += 1
        if black_player:
            black_player.wins += 1
    else:  # draw
        white_result = 0.5
        black_result = 0.5
        winner_id = None
        white_player.draws += 1
        if black_player:
            black_player.draws += 1
    
    # Calculate ELO changes
    white_change = calculate_elo_change(white_rating_before, black_rating_before, white_result)
    black_change = calculate_elo_change(black_rating_before, white_rating_before, black_result)
    
    # Update ratings
    white_rating_after = white_rating_before + white_change
    black_rating_after = black_rating_before + black_change if black_player else None
    
    white_player.rating = white_rating_after
    white_player.games_played += 1
    
    if black_player:
        black_player.rating = black_rating_after
        black_player.games_played += 1
    
    # Create game record
    new_game = Game(
        white_player_id=white_player.id,
        black_player_id=black_player.id if black_player else None,
        winner_id=winner_id,
        game_type=game_data.game_type,
        result=game_data.result,
        moves=game_data.moves,
        white_rating_before=white_rating_before,
        black_rating_before=black_rating_before,
        white_rating_after=white_rating_after,
        black_rating_after=black_rating_after
    )
    
    db.add(new_game)
    db.commit()
    db.refresh(new_game)
    
    # Update leaderboard
    update_leaderboard(white_player.id, white_player.username, white_player.rating)
    if black_player:
        update_leaderboard(black_player.id, black_player.username, black_player.rating)
    
    return new_game

@router.get("/history", response_model=List[GameResponse])
def get_game_history(
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's game history"""
    games = db.query(Game).filter(
        (Game.white_player_id == current_user.id) | 
        (Game.black_player_id == current_user.id)
    ).order_by(Game.played_at.desc()).limit(limit).all()
    
    return games

@router.get("/users", response_model=List[dict])
def get_users(
    search: str = "",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get list of users for friend games (excluding current user)"""
    query = db.query(User).filter(User.id != current_user.id)
    
    if search:
        query = query.filter(User.username.ilike(f"%{search}%"))
    
    users = query.limit(50).all()
    
    return [
        {
            "id": user.id,
            "username": user.username,
            "rating": user.rating
        }
        for user in users
    ]