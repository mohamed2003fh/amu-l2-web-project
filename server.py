import os

from flask import Flask, session, Response, request, redirect, url_for, render_template, flash, jsonify
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash
import re
import data_model as model
from functools import wraps
from models import AI_Tool, session as db_session, Favorite


app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-me-in-production")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///aifinder.db")

db = SQLAlchemy(app)
migrate = Migrate(app, db)

# -----------------------------------Login Required Decorator-------------------------
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access this page.")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ----------------------------------User Authentication Routes----------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = model.get_user_by_email(email)

        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.id
            session['user_name'] = user.username
            return redirect(url_for('index'))
        else:
            flash('Invalid email or password')
            return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        existing_user = model.get_user_by_email(email)
        if existing_user:
            flash('Email is already in use. Please log in or use a different email.', 'error')
            return redirect(url_for('signup'))

        user_id = model.add_user(username, email, password)
        if user_id:
            session['user_id'] = user_id
            session['user_name'] = username
            flash('Account created successfully! Please log in.', 'success')
            return redirect(url_for('index'))
        else:
            flash('An error occurred. Please try again.', 'error')
            return redirect(url_for('signup'))

    return render_template('signup.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# ---------------------------Main Routes------------------------------
@app.route('/')
def index():
    user_id = session.get('user_id', None)
    page = request.args.get('page', 1, type=int)
    items_per_page = 15

    # Count the total number of AI tools
    total_count = db_session.query(AI_Tool).count()

    # Calculate total pages needed
    total_pages = (total_count + items_per_page - 1) // items_per_page

    # Pagination for trending tools
    trending_offset = (page - 1) * items_per_page
    trending = db_session.query(AI_Tool).offset(trending_offset).limit(items_per_page).all()

    # Check favorite status if user is logged in
    if user_id:
        favorite_tool_ids = {fav.ai_tool_id for fav in db_session.query(Favorite).filter_by(user_id=user_id).all()}
        for tool in trending:
            tool.is_favorite = tool.id in favorite_tool_ids
    else:
        for tool in trending:
            tool.is_favorite = False

    return render_template('index.html', trending=trending, page=page, total_pages=total_pages, user_id=user_id)

@app.route('/tool/<int:tool_id>')
def tool_detail(tool_id):
    tool = model.get_tool_by_id(tool_id)
    reviews = model.get_reviews_for_tool(tool_id)
    return render_template('tool_detail.html', tool=tool, reviews=reviews)

# ---------------- Categories  -------------------------------------------------------------
@app.route('/categories')
def categories():
    all_categories = model.get_all_categories()
    # Add tool count to each category object
    for category in all_categories:
        category.tool_count = model.get_tool_count_by_category_id(category.id)
    return render_template('category.html', categories=all_categories)


@app.route('/category/<int:category_id>')
def category_tools(category_id):
    user_id = session.get('user_id', None)  # Get user ID from session
    category = model.get_category_by_id(category_id)
    tools = model.get_tools_by_category(category_id)

    # Check favorite status if user is logged in
    if user_id:
        favorite_tool_ids = {fav.ai_tool_id for fav in db_session.query(Favorite).filter_by(user_id=user_id).all()}
        for tool in tools:
            tool.is_favorite = tool.id in favorite_tool_ids
    else:
        for tool in tools:
            tool.is_favorite = False

    return render_template('categorietools.html', category_name=category.name, tools=tools)


# ---------------- Favorite Tools -------------------------------------------------------------
@app.route('/favorites')
@login_required
def favorites():
    user_id = session['user_id']
    favorites = model.get_favorites(user_id)
    return render_template('favorites.html', favorites=favorites)

@app.route('/add_to_favorites/<int:tool_id>', methods=['POST'])
def add_to_favorites(tool_id):
    if 'user_id' not in session:
        return jsonify({'logged_in': False}), 401
    user_id = session['user_id']
    result = model.add_to_favorites(user_id, tool_id)
    if result is not None:
        flash("Tool added to favorites successfully!")
        return jsonify({'success': True, 'logged_in': True})
    else:
        flash("An error occurred while adding the tool to favorites.")
        return jsonify({'success': False, 'logged_in': True})

@app.route('/remove_from_favorites/<int:tool_id>', methods=['POST'])
def remove_from_favorites(tool_id):
    if 'user_id' not in session:
        return jsonify({'logged_in': False}), 401
    user_id = session['user_id']
    result = model.remove_from_favorites(user_id, tool_id)
    if result:
        flash('The tool was successfully removed from your favorites.')
        return jsonify({'success': True, 'logged_in': True})
    else:
        flash('There was an issue removing the tool from your favorites.')
        return jsonify({'success': False, 'logged_in': True})

# ------------------------Search tools-----------------------------
@app.route('/search_tools')
def search_tools():
    query = request.args.get('query', '')  # Get the search term from the query string
    user_id = session.get('user_id', None)  # Fetch user ID from session

    if query:
        search_results = model.search_tools(query)
    else:
        search_results = []

    # Check favorite status if user is logged in
    if user_id:
        favorite_tool_ids = {fav.ai_tool_id for fav in db_session.query(Favorite).filter_by(user_id=user_id).all()}
        for tool in search_results:
            tool.is_favorite = tool.id in favorite_tool_ids
    else:
        for tool in search_results:
            tool.is_favorite = False

    return render_template('search_results.html', query=query, search_results=search_results)

# ------------------------ Review -----------------------------
@app.route('/tool/<int:tool_id>/add_review', methods=['POST'], endpoint='add_review_route')
@login_required
def add_review(tool_id):
    user_id = session.get('user_id')
    rating = request.form.get('rating')
    comment = request.form.get('comment')

    review_id = model.add_review(tool_id, user_id, rating, comment)

    if review_id:
        flash('Your review has been added successfully!')
        return redirect(url_for('tool_detail', tool_id=tool_id))
    else:
        flash('There was an error adding your review.')
        return redirect(url_for('tool_detail', tool_id=tool_id))


#---------filters used to manipulate the display of data ------------
@app.template_filter()
def truncate(value, max_length=100):
    """Remove HTML tags from the input and truncate the result."""
    clean_text = re.sub('<.*?>', '', value)
    if len(clean_text) > max_length:
        return clean_text[:max_length].rsplit(' ', 1)[0] + '...'
    return clean_text

@app.template_filter()
def clean_html(value):
    """Remove HTML tags from the input."""
    return re.sub('<.*?>', '', value)

# Register the filter
app.add_template_filter(clean_html)
app.add_template_filter(truncate)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)
