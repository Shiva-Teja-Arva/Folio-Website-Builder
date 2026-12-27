from sqlalchemy import Boolean, DateTime, func, false
from sqlalchemy import Column, Integer, String, JSON, ForeignKey
from backend.database.base import Base


class Site(Base):

    __tablename__ = "business_profiles"

    __table_args__ = {"sqlite_autoincrement": True}

    id = Column(Integer, primary_key=True)

    owner = Column(ForeignKey("users.id"), index=True)

    data = Column(JSON)

    slug = Column(String, unique=True)
    industry_key = Column(String, ForeignKey("industry_themes.industry_key"))
    is_published = Column(Boolean, nullable=False, default=False, server_default=false())
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())
