from sqlalchemy import Column, Integer, JSON, String, CheckConstraint
from backend.database.base import Base


class Template(Base):
    __tablename__ = "templates"
    __table_args__ = (CheckConstraint("price > 0"),)
    id = Column(Integer, primary_key=True, autoincrement=False)
    tier_name = Column(String, unique=True, nullable=False)
    price = Column(Integer, nullable=False)
    included_features = Column(JSON, nullable=False)


class IndustryTheme(Base):
    __tablename__ = "industry_themes"
    id = Column(Integer, primary_key=True, autoincrement=False)
    industry_key = Column(String, unique=True, nullable=False)
    primary_color = Column(String, nullable=False)
    secondary_color = Column(String, nullable=False)
    accent_color = Column(String, nullable=False)
    banner_image_url = Column(String, nullable=False)
    font_style = Column(String, nullable=False)
    icon = Column(String, nullable=False)
    palettes = Column(JSON, nullable=False)
