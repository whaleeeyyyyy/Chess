from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta

from ..database import get_db
from ..models import User, Game
from ..schemas import LeaderboardEntry, UserRankResponse
from ..auth import get_current_user
from ..leaderboard import get_leaderboard, get_user_rank, get_total_players

router = APIRouter(prefix="/api/leaderboard", tags=["leaderboard"])

@router.get("/top", response_model=List[LeaderboardEntry])
def get_top_players(
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """Get top players from leaderboard"""
    leaderboard_data = get_leaderboard(limit=limit, offset=offset)
    
    # Enrich with database info
    result = []
    for entry in leaderboard_data:
        user = db.query(User).filter(User.id == entry['user_id']).first()
        if user:
            win_rate = (user.wins / user.games_played * 100) if user.games_played > 0 else 0.0
            result.append(LeaderboardEntry(
                rank=entry['rank'],
                username=user.username,
                rating=user.rating,
                games_played=user.games_played,
                wins=user.wins,
                losses=user.losses,
                draws=user.draws,
                win_rate=round(win_rate, 1)
            ))
    
    return result

@router.get("/my-rank", response_model=UserRankResponse)
def get_my_rank(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's rank"""
    rank = get_user_rank(current_user.id, current_user.username)
    total_players = get_total_players()
    
    if rank is None:
        raise HTTPException(status_code=404, detail="User not found in leaderboard")
    
    return UserRankResponse(
        rank=rank,
        total_players=total_players,
        user=current_user
    )

@router.get("/top-players-report")
def get_top_players_report(
    period_days: int = 30,
    db: Session = Depends(get_db)
):
    """Generate report on top players for a specific period"""
    start_date = datetime.utcnow() - timedelta(days=period_days)
    
    # Get games in period
    games = db.query(Game).filter(Game.played_at >= start_date).all()
    
    # Calculate stats per player
    player_stats = {}
    
    for game in games:
        # White player
        if game.white_player_id not in player_stats:
            player = db.query(User).filter(User.id == game.white_player_id).first()
            player_stats[game.white_player_id] = {
                'username': player.username,
                'games': 0,
                'wins': 0,
                'rating': player.rating
            }
        
        player_stats[game.white_player_id]['games'] += 1
        if game.result == 'white_win':
            player_stats[game.white_player_id]['wins'] += 1
        
        # Black player (if not computer)
        if game.black_player_id:
            if game.black_player_id not in player_stats:
                player = db.query(User).filter(User.id == game.black_player_id).first()
                player_stats[game.black_player_id] = {
                    'username': player.username,
                    'games': 0,
                    'wins': 0,
                    'rating': player.rating
                }
            
            player_stats[game.black_player_id]['games'] += 1
            if game.result == 'black_win':
                player_stats[game.black_player_id]['wins'] += 1
    
    # Sort by rating
    sorted_players = sorted(
        player_stats.items(),
        key=lambda x: x[1]['rating'],
        reverse=True
    )[:20]
    
    return {
        'period_days': period_days,
        'total_games': len(games),
        'top_players': [
            {
                'rank': idx + 1,
                'username': stats['username'],
                'rating': stats['rating'],
                'games_played': stats['games'],
                'wins': stats['wins'],
                'win_rate': round(stats['wins'] / stats['games'] * 100, 1) if stats['games'] > 0 else 0
            }
            for idx, (player_id, stats) in enumerate(sorted_players)
        ]
    }