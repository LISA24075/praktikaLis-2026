from sqlalchemy import Column, Integer, String, Boolean, Numeric, ForeignKey, Text, Date, DateTime, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


# ============ ИЕРАРХИЯ КАТЕГОРИЙ ============
class ProductCategory(Base):
    __tablename__ = 'product_categories'
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    category_type = Column(String(50), nullable=False)  # 'root', 'category', 'subcategory'
    parent_id = Column(Integer, ForeignKey('product_categories.id'))

    children = relationship("ProductCategory", backref="parent", remote_side=[id])


# ============ БАЗОВЫЙ ПРОДУКТ ============
class Product(Base):
    __tablename__ = 'products'
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    price = Column(Numeric(12, 2))
    product_type = Column(String(20), nullable=False)  # 'electronics', 'clothing', 'food'
    category_id = Column(Integer, ForeignKey('product_categories.id'))
    stock_quantity = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    current_version = Column(Integer, default=1)

    category = relationship("ProductCategory")

    # Связи с наследниками
    electronics = relationship("Electronics", back_populates="product", uselist=False)
    clothing = relationship("Clothing", back_populates="product", uselist=False)
    food = relationship("Food", back_populates="product", uselist=False)


# ============ НАСЛЕДНИКИ ============
class Electronics(Base):
    __tablename__ = 'electronics'
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id', ondelete='CASCADE'), unique=True)
    brand = Column(String(100))
    model = Column(String(100))
    warranty_months = Column(Integer, default=12)
    power_consumption = Column(Numeric(8, 2))

    product = relationship("Product", back_populates="electronics")


class Clothing(Base):
    __tablename__ = 'clothing'
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id', ondelete='CASCADE'), unique=True)
    size = Column(String(20))
    color = Column(String(50))
    material = Column(String(100))
    season = Column(String(20))

    product = relationship("Product", back_populates="clothing")


class Food(Base):
    __tablename__ = 'food'
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id', ondelete='CASCADE'), unique=True)
    weight = Column(Numeric(10, 2))
    calories = Column(Integer)
    expiration_days = Column(Integer)
    is_organic = Column(Boolean, default=False)

    product = relationship("Product", back_populates="food")


# ============ ВЕРСИОНИРОВАНИЕ ============
class ProductVersion(Base):
    __tablename__ = 'product_versions'
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id'))
    version_number = Column(Integer, nullable=False)
    name = Column(String(255))
    description = Column(Text)
    price = Column(Numeric(12, 2))
    product_type = Column(String(20))
    stock_quantity = Column(Integer)
    changed_at = Column(DateTime, default=datetime.utcnow)
    changed_by = Column(String(100), default='system')

    product = relationship("Product", backref="versions")