import os
from app import create_app, db
from app.posts.models import Post, User, Tag
from app.products.models import Product, Category

config_name = os.getenv('FLASK_ENV', 'development')
app = create_app(config_name)


@app.shell_context_processor
def make_shell_context():
    """Додає змінні до Flask shell"""
    return {
        'db': db, 
        'Post': Post, 
        'User': User, 
        'Tag': Tag,
        'Product': Product,
        'Category': Category
    }


if __name__ == "__main__":
    app.run(debug=True)