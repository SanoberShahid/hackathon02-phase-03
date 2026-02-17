from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.routes.chat_api import router as chat_router
from src.config.database import on_startup

# Initialize FastAPI app
app = FastAPI(title="Todo AI Chatbot API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat_router)

# Startup event
@app.on_event("startup")
def startup_event():
    on_startup()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)