from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from werkzeug.security import generate_password_hash

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(128), nullable=False)

    # Relationships
    reviews = relationship('Review', back_populates='user')
    favorites = relationship('Favorite', back_populates='user')

class AI_Tool(Base):
    __tablename__ = 'ai_tools'
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    category_id = Column(Integer, ForeignKey('categories.id'))
    image_url = Column(String(255), nullable=True)
    rating = Column(Integer, nullable=True)

    # Relationships
    reviews = relationship('Review', back_populates='ai_tool')
    category = relationship('Category', back_populates='ai_tools')
    favorites = relationship('Favorite', back_populates='ai_tool')


class Category(Base):
    __tablename__ = 'categories'
    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False)

    # Relationship
    ai_tools = relationship('AI_Tool', back_populates='category')

class Review(Base):
    __tablename__ = 'reviews'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    ai_tool_id = Column(Integer, ForeignKey('ai_tools.id'))
    rating = Column(Integer, nullable=False)
    comment = Column(Text, nullable=True)

    # Relationships
    user = relationship('User', back_populates='reviews')
    ai_tool = relationship('AI_Tool', back_populates='reviews')

class Favorite(Base):
    __tablename__ = 'favorites'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    ai_tool_id = Column(Integer, ForeignKey('ai_tools.id'))

    # Relationships
    user = relationship('User', back_populates='favorites')
    ai_tool = relationship('AI_Tool', back_populates='favorites')

# Database connection
engine = create_engine('sqlite:///aifinder.db')
Base.metadata.create_all(engine)

# Create a session
Session = sessionmaker(bind=engine)
session = Session()

# Example: Adding an admin user
#admin_password_hash = generate_password_hash('adminpassword')
#admin_user = User(username='admin', email='admin@example.com', password_hash=admin_password_hash)
#session.add(admin_user)
#session.commit()
