from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .routes import auth_routes, game_routes, leaderboard_routes

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Chess Leaderboard API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React app
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_routes.router)
app.include_router(game_routes.router)
app.include_router(leaderboard_routes.router)

@app.get("/")
def read_root():
    return {"message": "Chess Leaderboard API", "version": "1.0.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}