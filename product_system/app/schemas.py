from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from decimal import Decimal
from enum import Enum


class ProductType(str, Enum):
    ELECTRONICS = "electronics"
    CLOTHING = "clothing"
    FOOD = "food"


# ============ БАЗОВЫЙ ПРОДУКТ ============
class ProductBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    description: Optional[str] = None
    price: Decimal = Field(..., gt=0)
    product_type: ProductType
    category_id: Optional[int] = None
    stock_quantity: int = Field(0, ge=0)


# ============ ЭЛЕКТРОНИКА ============
class ElectronicsCreate(ProductBase):
    product_type: ProductType = ProductType.ELECTRONICS
    brand: Optional[str] = Field(None, max_length=100)
    model: Optional[str] = Field(None, max_length=100)
    warranty_months: int = Field(12, ge=0)
    power_consumption: Optional[Decimal] = Field(None, ge=0)


# ============ ОДЕЖДА ============
class ClothingCreate(ProductBase):
    product_type: ProductType = ProductType.CLOTHING
    size: Optional[str] = Field(None, max_length=20)
    color: Optional[str] = Field(None, max_length=50)
    material: Optional[str] = Field(None, max_length=100)
    season: Optional[str] = Field(None, max_length=20)


# ============ ПРОДУКТЫ ПИТАНИЯ ============
class FoodCreate(ProductBase):
    product_type: ProductType = ProductType.FOOD
    weight: Optional[Decimal] = Field(None, gt=0)
    calories: Optional[int] = Field(None, ge=0)
    expiration_days: Optional[int] = Field(None, ge=0)
    is_organic: bool = False


# ============ ОБНОВЛЕНИЕ ============
class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=255)
    description: Optional[str] = None
    price: Optional[Decimal] = Field(None, gt=0)
    stock_quantity: Optional[int] = Field(None, ge=0)
    category_id: Optional[int] = None
    is_active: Optional[bool] = None
    # Electronics fields
    brand: Optional[str] = Field(None, max_length=100)
    model: Optional[str] = Field(None, max_length=100)
    warranty_months: Optional[int] = Field(None, ge=0)
    power_consumption: Optional[Decimal] = Field(None, ge=0)
    # Clothing fields
    size: Optional[str] = Field(None, max_length=20)
    color: Optional[str] = Field(None, max_length=50)
    material: Optional[str] = Field(None, max_length=100)
    season: Optional[str] = Field(None, max_length=20)
    # Food fields
    weight: Optional[Decimal] = Field(None, gt=0)
    calories: Optional[int] = Field(None, ge=0)
    expiration_days: Optional[int] = Field(None, ge=0)
    is_organic: Optional[bool] = None


# ============ ОТВЕТЫ ============
class ProductResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    price: Decimal
    product_type: str
    category_id: Optional[int]
    stock_quantity: int
    is_active: bool
    current_version: int
    type_details: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True


class VersionResponse(BaseModel):
    version_number: int
    name: str
    description: Optional[str]
    price: Decimal
    product_type: str
    stock_quantity: int
    changed_at: datetime
    changed_by: str

    class Config:
        from_attributes = True


class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    category_type: str = Field(..., max_length=50)
    parent_id: Optional[int] = None