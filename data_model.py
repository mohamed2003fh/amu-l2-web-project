# Import necessary modules from SQLAlchemy and your models
from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker
from models import Base, User, AI_Tool, Category, Review, Favorite
from werkzeug.security import generate_password_hash, check_password_hash

# Database setup
DATABASE_URL = 'sqlite:///aifinder.db'  # Adjust the URL to your database
engine = create_engine(DATABASE_URL, echo=True)
Session = sessionmaker(bind=engine)
Base.metadata.create_all(engine)

# A. Managing AI Tools
def get_all_tools():
    session = Session()
    tools = session.query(AI_Tool).all()
    session.close()
    return tools

def get_top_rated_tools():
    session = Session()
    # Assuming AI_Tool model has a 'rating' attribute and 'id' as primary key
    top_rated = session.query(AI_Tool).order_by(AI_Tool.rating.desc()).limit(15).all()
    session.close()
    return top_rated

def get_trending_tools():
    session = Session()
    trending = session.query(AI_Tool) \
        .join(Review, AI_Tool.id == Review.ai_tool_id) \
        .group_by(AI_Tool.id) \
        .order_by(func.count(Review.id).desc()) \
        .limit(15) \
        .all()
    session.close()
    return trending

def get_tool_by_id(tool_id):
    session = Session()
    tool = session.query(AI_Tool).get(tool_id)
    session.close()
    return tool

def get_tools_by_category(category_id):
    session = Session()
    tools = session.query(AI_Tool).filter(AI_Tool.category_id == category_id).all()
    session.close()
    return tools

def search_tools(search_term):
    session = Session()
    tools = session.query(AI_Tool).filter(
        AI_Tool.name.ilike(f'%{search_term}%') |
        AI_Tool.description.ilike(f'%{search_term}%')
    ).all()
    session.close()
    return tools

# B. Managing Categories
def get_all_categories():
    session = Session()
    categories = session.query(Category).all()
    session.close()
    return categories

def get_category_by_id(category_id):
    session = Session()
    category = session.query(Category).get(category_id)
    session.close()
    return category

# C. Managing Reviews
def get_reviews_for_tool(tool_id):
    session = Session()
    reviews = session.query(Review).filter(Review.ai_tool_id == tool_id).all()
    session.close()
    return reviews

def add_review(tool_id, user_id, rating, comment):
    session = Session()
    new_review = Review(ai_tool_id=tool_id, user_id=user_id, rating=rating, comment=comment)
    session.add(new_review)
    session.commit()
    session.close()
    return new_review.id

# D. Managing Users and Favorites
def add_user(username, email, password):
    session = Session()
    password_hash = generate_password_hash(password)
    new_user = User(username=username, email=email, password_hash=password_hash)
    session.add(new_user)
    session.commit()
    user_id = new_user.id
    session.close()
    return user_id

def login(username, password):
    session = Session()
    user = session.query(User).filter(User.username == username).first()
    session.close()

    if user and check_password_hash(user.password_hash, password):
        return user.id
    else:
        return -1

def get_user_by_email(email):
    session = Session()
    user = session.query(User).filter(User.email == email).first()
    session.close()
    return user

def get_user_by_id(user_id):
    session = Session()
    user = session.query(User).get(user_id)
    session.close()
    return user

def add_to_favorites(user_id, tool_id):
    session = Session()
    new_favorite = Favorite(user_id=user_id, ai_tool_id=tool_id)
    session.add(new_favorite)
    session.commit()
    session.close()
    return new_favorite.id

def remove_from_favorites(user_id, tool_id):
    session = Session()
    favorite = session.query(Favorite).filter(
        Favorite.user_id == user_id,
        Favorite.ai_tool_id == tool_id
    ).first()
    if favorite:
        session.delete(favorite)
        session.commit()
    session.close()
    return favorite is not None

def get_favorites(user_id):
    session = Session()
    favorites = session.query(Favorite).filter(Favorite.user_id == user_id).all()
    session.close()
    return favorites

# Make sure to replace placeholders and adjust according to your actual model attributes and project requirements.
