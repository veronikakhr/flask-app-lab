from app import db
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Float, Integer, ForeignKey, Boolean, DateTime, func
from typing import Optional
from datetime import datetime


class Category(db.Model):
    """Модель категорії товарів"""
    
    __tablename__ = 'categories'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    
    products: Mapped[list["Product"]] = relationship(back_populates="category", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Category {self.id}: {self.name}>"


class Product(db.Model):
    """Модель товару"""
    
    __tablename__ = 'products'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default='1')
    category_id: Mapped[Optional[int]] = mapped_column(ForeignKey('categories.id'), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )
    
    category: Mapped[Optional["Category"]] = relationship(back_populates="products")
    
    def __repr__(self):
        return f"<Product {self.id}: {self.name}>"