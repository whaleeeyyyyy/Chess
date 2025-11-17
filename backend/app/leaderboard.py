import redis
import os
from dotenv import load_dotenv
from typing import List, Optional
from .schemas import LeaderboardEntry

load_dotenv()

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
redis_client = redis.from_url(REDIS_URL, decode_responses=True)

LEADERBOARD_KEY = "chess:leaderboard"

def update_leaderboard(user_id: int, username: str, rating: int):
    """Update user's rating in the leaderboard"""
    redis_client.zadd(LEADERBOARD_KEY, {f"{user_id}:{username}": rating})

def get_leaderboard(limit: int = 100, offset: int = 0) -> List[dict]:
    """Get top players from leaderboard"""
    # Get top players in descending order (highest rating first)
    results = redis_client.zrevrange(
        LEADERBOARD_KEY, 
        offset, 
        offset + limit - 1, 
        withscores=True
    )
    
    leaderboard = []
    for idx, (member, score) in enumerate(results, start=offset + 1):
        user_id, username = member.split(':', 1)
        leaderboard.append({
            'rank': idx,
            'user_id': int(user_id),
            'username': username,
            'rating': int(score)
        })
    
    return leaderboard

def get_user_rank(user_id: int, username: str) -> Optional[int]:
    """Get user's rank in the leaderboard"""
    member = f"{user_id}:{username}"
    rank = redis_client.zrevrank(LEADERBOARD_KEY, member)
    return rank + 1 if rank is not None else None

def get_total_players() -> int:
    """Get total number of players in leaderboard"""
    return redis_client.zcard(LEADERBOARD_KEY)

def remove_from_leaderboard(user_id: int, username: str):
    """Remove user from leaderboard"""
    member = f"{user_id}:{username}"
    redis_client.zrem(LEADERBOARD_KEY, member)

def calculate_elo_change(player_rating: int, opponent_rating: int, result: float, k_factor: int = 32) -> int:
    """
    Calculate ELO rating change
    result: 1.0 for win, 0.5 for draw, 0.0 for loss
    """
    expected_score = 1 / (1 + 10 ** ((opponent_rating - player_rating) / 400))
    rating_change = k_factor * (result - expected_score)
    return round(rating_change)