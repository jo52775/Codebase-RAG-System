from fastapi import FastAPI
from loguru import logger
from api.codebase import router as codebase_router
from api.query import router as query_router
from api.repositories import router as repo_router
from startup import initialize_reranker

app = FastAPI(lifespan=initialize_reranker)

app.include_router(codebase_router, prefix="/api")
app.include_router(query_router, prefix="/api")
app.include_router(repo_router, prefix="/api")