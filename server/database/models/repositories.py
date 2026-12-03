from database.database import Base
from sqlalchemy import String, ForeignKey, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional
import uuid

class Repository(Base):
    __tablename__ = "Repositories"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
    )
    name: Mapped[str] = mapped_column(String, nullable=False)
    root_folder: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    owner: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    branch: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    repo_url: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    suggested_queries: Mapped[list["SuggestedQuery"]] = relationship(
        back_populates="repository",
    )

class SuggestedQuery(Base):
    __tablename__ = "Suggested_Queries"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
    )
    repo_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("Repositories.id"),
        nullable=False,
    )
    query_text: Mapped[str] = mapped_column(String, nullable=False)

    repository: Mapped["Repository"] = relationship(back_populates="suggested_queries")