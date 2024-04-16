import requests
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from models import AI_Tool, Base, Category  # Ensure this path corresponds to your models module

# Database setup
DATABASE_URL = 'sqlite:///aifinder.db'
engine = create_engine(DATABASE_URL)
Base.metadata.bind = engine

Session = sessionmaker(bind=engine)
session = Session()

def fetch_media(media_id):
    # Fetch media details from the API using the media ID
    media_url = f"https://thetopaitools.com/wp-json/wp/v2/media/{media_id}"
    response = requests.get(media_url)
    if response.status_code == 200:
        media_data = response.json()
        # Extract the image URL from the GUID field
        return media_data['guid']['rendered']
    return None
def fetch_and_store_categories():
    page = 1
    while True:
        categories_url = f"https://thetopaitools.com/wp-json/wp/v2/tool-tag?page={page}"
        response = requests.get(categories_url)
        if response.status_code == 200:
            categories_data = response.json()
            if not categories_data:
                break  # No more data, break the loop
            for category in categories_data:
                # Check if category already exists using the API ID
                existing_category = session.query(Category).filter_by(api_id=category['id']).first()
                if not existing_category:
                    new_category = Category(name=category['name'], api_id=category['id'])
                    session.add(new_category)
            session.commit()
            print(f"Page {page}: Categories fetched and stored successfully.")
            page += 1  # Increment to fetch next page
        else:
            print("Failed to fetch categories from API.")
            break
def fetch_tools():
    page = 1
    while True:
        API_URL = f"https://thetopaitools.com/wp-json/wp/v2/tool?page={page}"
        response = requests.get(API_URL)
        if response.status_code == 200:
            tools_data = response.json()
            if not tools_data:
                break  # Exit loop if no more data is returned
            for tool in tools_data:
                image_url = fetch_media(tool['featured_media']) if tool['featured_media'] else None
                category_api_id = tool['tool-tag'][0] if 'tool-tag' in tool and tool['tool-tag'] else None
                category = session.query(Category).filter_by(api_id=category_api_id).first() if category_api_id else None

                new_tool = AI_Tool(
                    name=tool['title']['rendered'],
                    description=tool['content']['rendered'],
                    image_url=image_url,
                    website=tool.get('acf', {}).get('ai_link', None),
                    category=category
                )
                session.add(new_tool)
            session.commit()  # Commit changes to the database
            print(f"Page {page}: Tools added successfully.")
            page += 1  # Increment page number to fetch the next page
        else:
            print("Failed to fetch tools from API.")
            break

if __name__ == "__main__":
    fetch_and_store_categories()  # Ensure categories are fetched first
    fetch_tools()
