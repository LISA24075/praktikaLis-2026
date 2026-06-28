from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional, Dict, Any
from app.database import engine
from app.models import Product, Electronics, Clothing, Food, ProductVersion, ProductCategory


class ORMProductRepository:
    def __init__(self):
        self.session: Session = Session(bind=engine)

    def create_product(self, data: Dict[str, Any]) -> int:
        try:
            product = Product(
                name=data['name'],
                description=data.get('description'),
                price=data['price'],
                product_type=data['product_type'],
                category_id=data.get('category_id'),
                stock_quantity=data.get('stock_quantity', 0),
                is_active=True,
                current_version=1
            )
            self.session.add(product)
            self.session.flush()

            p_type = data['product_type']
            if p_type == 'electronics':
                item = Electronics(
                    product_id=product.id,
                    brand=data.get('brand'),
                    model=data.get('model'),
                    warranty_months=data.get('warranty_months', 12),
                    power_consumption=data.get('power_consumption')
                )
                self.session.add(item)
            elif p_type == 'clothing':
                item = Clothing(
                    product_id=product.id,
                    size=data.get('size'),
                    color=data.get('color'),
                    material=data.get('material'),
                    season=data.get('season')
                )
                self.session.add(item)
            elif p_type == 'food':
                item = Food(
                    product_id=product.id,
                    weight=data.get('weight'),
                    calories=data.get('calories'),
                    expiration_days=data.get('expiration_days'),
                    is_organic=data.get('is_organic', False)
                )
                self.session.add(item)

            version = ProductVersion(
                product_id=product.id,
                version_number=1,
                name=data['name'],
                description=data.get('description'),
                price=data['price'],
                product_type=data['product_type'],
                stock_quantity=data.get('stock_quantity', 0),
                changed_by='system'
            )
            self.session.add(version)

            self.session.commit()
            return product.id
        except Exception as e:
            self.session.rollback()
            raise e

    def get_product(self, product_id: int, version: Optional[int] = None) -> Optional[Dict[str, Any]]:
        try:
            if version:
                v = self.session.query(ProductVersion).filter(
                    ProductVersion.product_id == product_id,
                    ProductVersion.version_number == version
                ).first()
                if not v:
                    return None
                return {
                    'id': product_id,
                    'name': v.name,
                    'description': v.description,
                    'price': float(v.price) if v.price else 0,
                    'product_type': v.product_type,
                    'stock_quantity': v.stock_quantity,
                    'is_version': True,
                    'version_number': version
                }

            product = self.session.query(Product).filter(Product.id == product_id).first()
            if not product:
                return None

            result = {
                'id': product.id,
                'name': product.name,
                'description': product.description,
                'price': float(product.price) if product.price else 0,
                'product_type': product.product_type,
                'category_id': product.category_id,
                'stock_quantity': product.stock_quantity,
                'is_active': product.is_active,
                'current_version': product.current_version
            }

            if product.product_type == 'electronics' and product.electronics:
                result['type_details'] = {
                    'brand': product.electronics.brand,
                    'model': product.electronics.model,
                    'warranty_months': product.electronics.warranty_months,
                    'power_consumption': float(
                        product.electronics.power_consumption) if product.electronics.power_consumption else None
                }
            elif product.product_type == 'clothing' and product.clothing:
                result['type_details'] = {
                    'size': product.clothing.size,
                    'color': product.clothing.color,
                    'material': product.clothing.material,
                    'season': product.clothing.season
                }
            elif product.product_type == 'food' and product.food:
                result['type_details'] = {
                    'weight': float(product.food.weight) if product.food.weight else None,
                    'calories': product.food.calories,
                    'expiration_days': product.food.expiration_days,
                    'is_organic': product.food.is_organic
                }

            return result
        except Exception as e:
            raise e

    def get_all_products(self, filters: Optional[Dict] = None) -> List[Dict[str, Any]]:
        try:
            query = self.session.query(Product).filter(Product.is_active == True)

            if filters:
                if filters.get('search'):
                    query = query.filter(
                        or_(
                            Product.name.ilike(f"%{filters['search']}%"),
                            Product.description.ilike(f"%{filters['search']}%")
                        )
                    )
                if filters.get('product_type'):
                    query = query.filter(Product.product_type == filters['product_type'])

            products = query.all()
            result = []
            for p in products:
                result.append({
                    'id': p.id,
                    'name': p.name,
                    'price': float(p.price) if p.price else 0,
                    'product_type': p.product_type,
                    'stock_quantity': p.stock_quantity,
                    'current_version': p.current_version
                })
            return result
        except Exception as e:
            raise e

    def update_product(self, product_id: int, data: Dict[str, Any]) -> int:
        try:
            product = self.session.query(Product).filter(Product.id == product_id).first()
            if not product:
                raise ValueError("Product not found")

            for key, val in data.items():
                if hasattr(product, key):
                    setattr(product, key, val)

            product.current_version += 1
            version = ProductVersion(
                product_id=product.id,
                version_number=product.current_version,
                name=product.name,
                description=product.description,
                price=product.price,
                product_type=product.product_type,
                stock_quantity=product.stock_quantity,
                changed_by='user'
            )
            self.session.add(version)

            self.session.commit()
            return product.current_version
        except Exception as e:
            self.session.rollback()
            raise e

    def delete_product(self, product_id: int) -> bool:
        try:
            product = self.session.query(Product).filter(Product.id == product_id).first()
            if not product:
                return False
            product.is_active = False
            self.session.commit()
            return True
        except Exception as e:
            self.session.rollback()
            raise e

    def get_versions(self, product_id: int) -> List[Dict[str, Any]]:
        try:
            versions = self.session.query(ProductVersion).filter(
                ProductVersion.product_id == product_id
            ).order_by(ProductVersion.version_number.desc()).all()

            return [{
                'version_number': v.version_number,
                'name': v.name,
                'description': v.description,
                'price': float(v.price) if v.price else 0,
                'product_type': v.product_type,
                'stock_quantity': v.stock_quantity,
                'changed_at': v.changed_at,
                'changed_by': v.changed_by
            } for v in versions]
        except Exception as e:
            raise e

    def get_all_categories(self) -> List[Dict[str, Any]]:
        try:
            categories = self.session.query(ProductCategory).all()
            return [{
                'id': c.id,
                'name': c.name,
                'category_type': c.category_type,
                'parent_id': c.parent_id
            } for c in categories]
        except Exception as e:
            raise e

    def create_category(self, data: Dict[str, Any]) -> int:
        try:
            category = ProductCategory(
                name=data['name'],
                category_type=data['category_type'],
                parent_id=data.get('parent_id')
            )
            self.session.add(category)
            self.session.commit()
            return category.id
        except Exception as e:
            self.session.rollback()
            raise e

    def __del__(self):
        if hasattr(self, 'session'):
            self.session.close()