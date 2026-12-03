from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from database.models.repositories import Repository

def get_repositories_with_suggested_queries(db: Session):
    stmt = (
        select(Repository)
        .options(selectinload(Repository.suggested_queries))
        .order_by(Repository.name) 
    )
    repos = db.scalars(stmt).all()
    return repos