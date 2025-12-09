from app import db, bcrypt
from datetime import datetime
from enum import Enum as PyEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Text, Boolean, DateTime, Enum, Integer, ForeignKey, Table, Column
from typing import Optional
from flask_login import UserMixin


post_tags = Table(
    'post_tags',
    db.Model.metadata,
    Column('post_id', Integer, ForeignKey('posts.id'), primary_key=True),
    Column('tag_id', Integer, ForeignKey('tags.id'), primary_key=True)
)


class CategoryEnum(PyEnum):
    """Enum для категорій постів"""
    news = "news"
    publication = "publication"
    tech = "tech"
    other = "other"


class User(UserMixin, db.Model):
    """Модель користувача"""
    
    __tablename__ = 'users'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(200), nullable=False)
    image: Mapped[str] = mapped_column(String(200), nullable=True, default='profile_default.jpg')
    about_me: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    last_seen: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    posts: Mapped[list["Post"]] = relationship(back_populates="author", cascade="all, delete-orphan")
    
    def set_password(self, password):
        """Хешування пароля"""
        self.password = bcrypt.generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        """Перевірка пароля"""
        return bcrypt.check_password_hash(self.password, password)
    
    def __repr__(self):
        return f"<User {self.id}: {self.username}>"


class Tag(db.Model):
    """Модель тегу"""
    
    __tablename__ = 'tags'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    
    posts: Mapped[list["Post"]] = relationship(secondary=post_tags, back_populates="tags")
    
    def __repr__(self):
        return f"<Tag {self.id}: {self.name}>"


class Post(db.Model):
    """Модель для зберігання постів блогу (синтаксис SA 2.0)"""
    
    __tablename__ = 'posts'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    
    content: Mapped[str] = mapped_column(Text, nullable=False)
    
    posted: Mapped[datetime] = mapped_column(
        DateTime, 
        nullable=False, 
        default=datetime.utcnow
    )
    
    category: Mapped[CategoryEnum] = mapped_column(
        Enum(CategoryEnum), 
        nullable=False, 
        default=CategoryEnum.other
    )
    
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey('users.id'), nullable=True)
    author: Mapped[Optional["User"]] = relationship(back_populates="posts")
    
    tags: Mapped[list["Tag"]] = relationship(secondary=post_tags, back_populates="posts")
        
    def __repr__(self):
        return f"<Post {self.id}: {self.title} by {self.author.username if self.author else 'Anonymous'}>"