from flask import jsonify
from sqlalchemy import create_engine, func
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker, joinedload
from models import Base, User, AI_Tool, Category, Review, Favorite
from werkzeug.security import generate_password_hash, check_password_hash

# Database setup
DATABASE_URL = 'sqlite:///aifinder.db'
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

def get_tool_count_by_category_id(category_id):
    session = Session()
    count = session.query(AI_Tool).filter_by(category_id=category_id).count()
    session.close()
    return count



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
    try:
        # Add the new review
        new_review = Review(ai_tool_id=tool_id, user_id=user_id, rating=rating, comment=comment)
        session.add(new_review)
        session.flush()  # Flush to assign an ID to new_review if needed

        # Recalculate the average rating
        average_rating = session.query(func.avg(Review.rating).label('average_rating')).filter(Review.ai_tool_id == tool_id).scalar()
        tool = session.query(AI_Tool).get(tool_id)
        tool.average_rating = average_rating

        # Commit changes
        session.commit()
        return new_review.id
    except SQLAlchemyError as e:
        session.rollback()
        print(f"An error occurred: {e}")
        return None
    finally:
        session.close()


def get_reviews_for_tool(tool_id):
    session = Session()
    try:
        # Use joinedload to load the user relationship together with the review
        reviews = session.query(Review).options(joinedload(Review.user)).filter(Review.ai_tool_id == tool_id).all()
        return reviews
    except SQLAlchemyError as e:
        print(f"An error occurred while retrieving reviews: {e}")
        return []
    finally:
        session.close()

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
    # Check if the favorite already exists
    existing_favorite = session.query(Favorite).filter_by(user_id=user_id, ai_tool_id=tool_id).first()
    if existing_favorite:
        # Favorite already exists, so no need to add again
        session.close()
        return jsonify({'success': False, 'message': 'Already favorited'})

    # If not, add a new favorite
    try:
        new_favorite = Favorite(user_id=user_id, ai_tool_id=tool_id)
        session.add(new_favorite)
        session.commit()
        favorite_id = new_favorite.id
        session.close()
        return jsonify({'success': True, 'favorite_id': favorite_id})
    except SQLAlchemyError as e:
        print(f"An error occurred: {e}")
        session.rollback()
        session.close()
        return jsonify({'success': False, 'message': 'Error adding to favorites'})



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

def get_tools_with_favorites(user_id=None):
    session = Session()
    tools = session.query(AI_Tool).all()
    favorite_tool_ids = set()
    if user_id:
        favorites = session.query(Favorite.ai_tool_id).filter_by(user_id=user_id).all()
        favorite_tool_ids = {fav.ai_tool_id for fav in favorites}

    # Add an attribute 'is_favorite' to each tool
    for tool in tools:
        tool.is_favorite = tool.id in favorite_tool_ids

    session.close()
    return tools


def get_favorites(user_id):
    session = Session()
    # Join the AI_Tool table to fetch tool details along with favorites.
    # Ensure we're selecting both Favorite and AI_Tool entities.
    favorites = session.query(Favorite, AI_Tool).join(AI_Tool, Favorite.ai_tool_id == AI_Tool.id).filter(Favorite.user_id == user_id).all()
    session.close()
    return favorites


