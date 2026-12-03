from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from database.database import get_db
from loguru import logger
from services.fetch_repository_data import get_repositories_with_suggested_queries

router = APIRouter(prefix="/repo")

@router.get("/", status_code=status.HTTP_200_OK)
def get_repository_data(db: Session = Depends(get_db)):
    try:
        logger.info('Fetching repository information from database...')
        repo_data = get_repositories_with_suggested_queries(db)
        return {"repo_data": repo_data}
    except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"An internal error occurred while fetching repositories: {e}"
            )
