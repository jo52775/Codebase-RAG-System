from fastapi import FastAPI
from loguru import logger
from api.codebase import router as codebase_router
from api.query import router as query_router
from api.repositories import router as repo_router
from startup import initialize_reranker
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(lifespan=initialize_reranker)

origins = [
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(codebase_router, prefix="/api")
app.include_router(query_router, prefix="/api")
app.include_router(repo_router, prefix="/api")