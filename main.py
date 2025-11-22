from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from api.router import router
from api.middleware import authorize_request_with_bearer_token, is_this_path_protected
from config.load import check_envs
import uvicorn
import logging
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables (already loaded in config.load)

# Create FastAPI app
app = FastAPI(
    title="TechCovenant API",
    description="API para o projeto TechCovenant",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, especifique os domínios permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add authentication middleware
@app.middleware("http")
async def auth_middleware(request: Request, call_next):
    # Check if the path requires authentication
    if await is_this_path_protected(request):
        return await authorize_request_with_bearer_token(request, call_next)
    
    # For non-protected paths, proceed without authentication
    response = await call_next(request)
    return response

# Include router
app.include_router(router, prefix="/api")

# Health check endpoint
@app.get("/", tags=["health"])
async def root():
    return {
        "message": "TechCovenant API está rodando!",
        "status": "healthy",
        "docs": "/docs"
    }

@app.get("/health", tags=["health"])
async def health_check():
    return {"status": "healthy"}

# Startup event to check environment variables
@app.on_event("startup")
async def startup_event():
    try:
        await check_envs()
        logger.info("Todas as variáveis de ambiente estão configuradas")
    except ValueError as e:
        logger.error(f"Erro na configuração: {e}")
        raise

if __name__ == "__main__":
    # Get port from environment or use default
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    
    logger.info(f"Iniciando servidor em {host}:{port}")
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=True,  # Auto-reload em desenvolvimento
        log_level="info"
    )

