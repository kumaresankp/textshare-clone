from sqlalchemy import Column, Integer, String, Text

from app.database import Base


class Paste(Base):
    __tablename__ = "pastes"

    id = Column(Integer, primary_key=True, index=True)

    slug = Column(String, unique=True, nullable=False)

    title = Column(String)

    content = Column(Text, nullable=False)

    language = Column(String, default="text")