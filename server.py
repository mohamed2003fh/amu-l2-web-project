from flask import Flask, session, Response, request, redirect, url_for, render_template, flash
from werkzeug.security import check_password_hash, generate_password_hash

import data_model as model
from functools import wraps

app = Flask(__name__)
app.secret_key = b'change-me-in-production'

# Login Required Decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access this page.")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# User Authentication Routes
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
        user_id = model.add_user(username, email, password)
        if user_id:
            session['user_id'] = user_id
            session['user_name'] = username
            return redirect(url_for('index'))
        else:
            flash('Error creating a new user. Perhaps the email is already used.')
            return redirect(url_for('signup'))
    return render_template('signup.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# Main Routes
@app.route('/')
def index():
    trending = model.get_trending_tools()
    top_rated = model.get_top_rated_tools()
    return render_template('index.html', trending=trending, top_rated=top_rated)

@app.route('/tool/<int:tool_id>')
def tool_detail(tool_id):
    tool = model.get_tool_by_id(tool_id)
    reviews = model.get_reviews_for_tool(tool_id)
    return render_template('tool_detail.html', tool=tool, reviews=reviews)

@app.route('/categories')
def categories():
    all_categories = model.get_all_categories()  # Assuming this function exists and returns all categories
    return render_template('category.html', categories=all_categories)

@app.route('/category/<int:category_id>')
def category_tools(category_id):
    tools = model.get_tools_by_category(category_id)
    return render_template('category.html', tools=tools, category_id=category_id)

# Favorite Tools
@app.route('/favorites')
@login_required
def favorites():
    user_id = session['user_id']
    favorites = model.get_favorites(user_id)
    return render_template('favorites.html', favorites=favorites)

# Search tools
@app.route('/search_tools')
def search_tools():
    query = request.args.get('query', '')  # Get the search term from the query string
    if query:
        # Assuming you have a function in data_model.py that can search tools based on a query
        search_results = model.search_tools(query)
    else:
        search_results = []

    return render_template('search_results.html', query=query, search_results=search_results)


if __name__ == '__main__':
    app.run(debug=True)
