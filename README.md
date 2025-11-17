# Chess Leaderboard System

A full-stack real-time chess leaderboard application with user authentication, chess gameplay, and ELO rating system. Users can play chess with friends on the same device or against a computer, and compete on a global leaderboard.

## Features

- 🔐 User authentication (Register/Login)
- ♟️ Play chess with friends (local multiplayer)
- 🤖 Play against computer (random move AI)
- 📊 Real-time leaderboard with ELO rating system
- 🏆 User rankings and statistics
- 📈 Game history tracking
- ⚡ Redis-powered fast leaderboard queries

## Tech Stack

### Backend

- **FastAPI** - Modern Python web framework
- **PostgreSQL** - Primary database for user and game data
- **Redis** - Leaderboard storage with sorted sets
- **SQLAlchemy** - ORM for database operations
- **JWT** - Authentication tokens

### Frontend

- **React** - UI library
- **React Router** - Navigation
- **Chess.js** - Chess logic and move validation
- **React Chessboard** - Interactive chess board component
- **Axios** - HTTP client
- **React Toastify** - Notifications

## Prerequisites

- Python 3.8+
- Node.js 14+
- PostgreSQL 12+
- Redis 6+

## Installation

### 1. Database Setup

#### PostgreSQL

```bash
# Create database
createdb chess_leaderboard

# Or using psql
psql -U postgres
CREATE DATABASE chess_leaderboard;
```

#### Redis

```bash
# Install Redis (Ubuntu/Debian)
sudo apt-get install redis-server

# Start Redis
redis-server

# Or using Docker
docker run -d -p 6379:6379 redis:alpine
```

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env with your credentials
# DATABASE_URL=postgresql://postgres:password@localhost:5432/chess_leaderboard
# REDIS_URL=redis://localhost:6379
# SECRET_KEY=your-secret-key-here

# Run database migrations (tables will be created automatically)
# Start the server
uvicorn app.main:app --reload --port 8000
```

The backend will be available at `http://localhost:8000`

### 3. Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

The frontend will be available at `http://localhost:3000`

## Project Structure

```
chess-leaderboard/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI application
│   │   ├── models.py            # Database models
│   │   ├── schemas.py           # Pydantic schemas
│   │   ├── database.py          # Database configuration
│   │   ├── auth.py              # Authentication logic
│   │   ├── leaderboard.py       # Redis leaderboard logic
│   │   └── routes/
│   │       ├── auth_routes.py   # Auth endpoints
│   │       ├── game_routes.py   # Game endpoints
│   │       └── leaderboard_routes.py  # Leaderboard endpoints
│   ├── requirements.txt
│   └── .env
└── frontend/
    ├── src/
    │   ├── components/
    │   │   ├── ChessGame.js     # Chess game component
    │   │   ├── ChessGame.css
    │   │   ├── Leaderboard.js   # Leaderboard component
    │   │   └── Leaderboard.css
    │   ├── pages/
    │   │   ├── Login.js         # Login page
    │   │   ├── Register.js      # Register page
    │   │   └── Auth.css
    │   ├── context/
    │   │   └── AuthContext.js   # Authentication context
    │   ├── services/
    │   │   └── api.js           # API service
    │   ├── App.js               # Main app component
    │   └── App.css
    └── package.json
```

## API Endpoints

### Authentication

- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user info

### Games

- `POST /api/games/submit` - Submit completed game
- `GET /api/games/history` - Get user's game history
- `GET /api/games/users` - Get list of users for friend games

### Leaderboard

- `GET /api/leaderboard/top` - Get top players
- `GET /api/leaderboard/my-rank` - Get current user's rank
- `GET /api/leaderboard/top-players-report` - Get report for specific period

## How It Works

### ELO Rating System

The application uses the ELO rating system to calculate player ratings:

1. **Starting Rating**: New players start at 1200 ELO
2. **Rating Calculation**: After each game, ratings are updated based on:

   - Current ratings of both players
   - Game result (win/loss/draw)
   - K-factor (set to 32)

3. **Expected Score Formula**:

   ```
   E = 1 / (1 + 10^((opponent_rating - player_rating) / 400))
   ```

4. **Rating Change Formula**:
   ```
   New Rating = Old Rating + K * (Actual Score - Expected Score)
   ```
   - Win: Actual Score = 1.0
   - Draw: Actual Score = 0.5
   - Loss: Actual Score = 0.0

### Redis Leaderboard

Redis sorted sets are used for efficient leaderboard operations:

- **Key**: `chess:leaderboard`
- **Members**: `{user_id}:{username}`
- **Scores**: User ratings

Benefits:

- O(log N) complexity for updates
- Fast rank queries
- Real-time leaderboard updates
- Efficient top N queries

### Game Modes

#### Play with Friend

1. Select "Play with Friend"
2. Choose opponent from user list
3. Both players play on the same device
4. Game alternates between white and black moves
5. Ratings are updated for both players when game ends

#### Play with Computer

1. Select "Play with Computer"
2. Play as white against random move AI
3. Only user's rating is updated after game

## Usage

### Register/Login

1. Click "Register" to create a new account
2. Enter username, email, and password
3. After registration, you're automatically logged in
4. Use "Login" for subsequent sessions

### Playing Chess

1. After login, you'll see the game mode selection
2. Choose "Play with Friend" or "Play with Computer"
3. For friend games, select opponent from the list
4. Drag and drop pieces to make moves
5. Game automatically detects checkmate and draws
6. Ratings are updated automatically when game ends

### Viewing Leaderboard

1. Click "Leaderboard" in navigation
2. View your rank and stats at the top
3. See top 100 players with their statistics
4. Your row is highlighted in the leaderboard

## Development

### Running Tests

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

### API Documentation

FastAPI automatically generates interactive API documentation:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Troubleshooting

### Database Connection Issues

- Ensure PostgreSQL is running
- Check DATABASE_URL in .env file
- Verify database exists

### Redis Connection Issues

- Ensure Redis is running: `redis-cli ping` (should return PONG)
- Check REDIS_URL in .env file

### Frontend API Errors

- Ensure backend is running on port 8000
- Check CORS settings in backend/app/main.py
- Verify token is being sent in requests

## Future Enhancements

- [ ] Add chess AI with difficulty levels (Stockfish integration)
- [ ] Online multiplayer with WebSockets
- [ ] Tournament system
- [ ] Player profiles with avatars
- [ ] Game replay feature
- [ ] Move analysis and suggestions
- [ ] Friend system and challenges
- [ ] Email notifications
- [ ] Mobile app (React Native)
- [ ] Chess puzzles and training

## License

MIT License - feel free to use this project for learning and development.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Credits

- Chess.js for chess logic
- React Chessboard for the interactive board
- FastAPI for the excellent web framework
- Redis for blazing-fast leaderboard queries
