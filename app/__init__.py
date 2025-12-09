from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from config import config
from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention={
        "ix": 'ix_%(column_0_label)s',
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s"
    })


db = SQLAlchemy(model_class=Base)
migrate = Migrate()
csrf = CSRFProtect()
bcrypt = Bcrypt()
login_manager = LoginManager()


def create_app(config_name='default'):
    """
    Application Factory для створення Flask застосунку
    
    Args:
        config_name: назва конфігурації ('development', 'testing', 'production')
    """
    app = Flask(__name__)
    
    app.config.from_object(config[config_name])
    
    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    
    login_manager.login_view = 'users.login'
    login_manager.login_message = 'Будь ласка, увійдіть для доступу до цієї сторінки.'
    login_manager.login_message_category = 'info'
    
    with app.app_context():
        from app.posts.models import Post, User, Tag
        from app.products.models import Product, Category
        
        @login_manager.user_loader
        def load_user(user_id):
            return db.session.get(User, int(user_id))
    
    @app.before_request
    def before_request():
        from flask_login import current_user
        from datetime import datetime
        if current_user.is_authenticated:
            current_user.last_seen = datetime.utcnow()
            db.session.commit()
    
    from app.users import users_bp
    app.register_blueprint(users_bp, url_prefix='/users')
    
    from app.products import products_bp
    app.register_blueprint(products_bp, url_prefix='/products')
    
    from app.posts import posts_bp
    app.register_blueprint(posts_bp, url_prefix='/post')
    
    from app.views import register_routes
    register_routes(app)
    
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('404.html'), 404
    
    return app


__all__ = ['create_app', 'db']