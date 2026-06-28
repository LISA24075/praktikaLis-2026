from typing import List, Optional, Dict, Any
from app.database import get_db_connection


class NativeProductRepository:
    def __init__(self):
        self.conn = get_db_connection()
        self.cursor = self.conn.cursor()

    def create_product(self, data: Dict[str, Any]) -> int:
        try:
            self.cursor.execute("""
                INSERT INTO products (name, description, price, product_type, category_id, stock_quantity, is_active, current_version)
                VALUES (?, ?, ?, ?, ?, ?, 1, 1)
            """, (
                data['name'],
                data.get('description'),
                data['price'],
                data['product_type'],
                data.get('category_id'),
                data.get('stock_quantity', 0)
            ))
            product_id = self.cursor.lastrowid

            p_type = data['product_type']
            if p_type == 'electronics':
                self.cursor.execute("""
                    INSERT INTO electronics (product_id, brand, model, warranty_months, power_consumption)
                    VALUES (?, ?, ?, ?, ?)
                """, (product_id, data.get('brand'), data.get('model'),
                      data.get('warranty_months', 12), data.get('power_consumption')))
            elif p_type == 'clothing':
                self.cursor.execute("""
                    INSERT INTO clothing (product_id, size, color, material, season)
                    VALUES (?, ?, ?, ?, ?)
                """, (product_id, data.get('size'), data.get('color'),
                      data.get('material'), data.get('season')))
            elif p_type == 'food':
                self.cursor.execute("""
                    INSERT INTO food (product_id, weight, calories, expiration_days, is_organic)
                    VALUES (?, ?, ?, ?, ?)
                """, (product_id, data.get('weight'), data.get('calories'),
                      data.get('expiration_days'), data.get('is_organic', False)))

            self.cursor.execute("""
                INSERT INTO product_versions (product_id, version_number, name, description, price, product_type, stock_quantity, changed_by)
                VALUES (?, 1, ?, ?, ?, ?, ?, 'system')
            """, (product_id, data['name'], data.get('description'),
                  data['price'], data['product_type'], data.get('stock_quantity', 0)))

            self.conn.commit()
            return product_id
        except Exception as e:
            self.conn.rollback()
            raise e

    def get_product(self, product_id: int, version: Optional[int] = None) -> Optional[Dict[str, Any]]:
        try:
            if version:
                self.cursor.execute("""
                    SELECT * FROM product_versions
                    WHERE product_id = ? AND version_number = ?
                """, (product_id, version))
                row = self.cursor.fetchone()
                if not row:
                    return None
                return {
                    'id': product_id,
                    'name': row[3],
                    'description': row[4],
                    'price': row[5],
                    'product_type': row[6],
                    'stock_quantity': row[7],
                    'is_version': True,
                    'version_number': version
                }

            self.cursor.execute("""
                SELECT p.id, p.name, p.description, p.price, p.product_type,
                       p.category_id, p.stock_quantity, p.is_active, p.current_version,
                       e.brand, e.model, e.warranty_months, e.power_consumption,
                       c.size, c.color, c.material, c.season,
                       f.weight, f.calories, f.expiration_days, f.is_organic
                FROM products p
                LEFT JOIN electronics e ON e.product_id = p.id
                LEFT JOIN clothing c ON c.product_id = p.id
                LEFT JOIN food f ON f.product_id = p.id
                WHERE p.id = ?
            """, (product_id,))
            row = self.cursor.fetchone()
            if not row:
                return None

            result = {
                'id': row[0],
                'name': row[1],
                'description': row[2],
                'price': row[3],
                'product_type': row[4],
                'category_id': row[5],
                'stock_quantity': row[6],
                'is_active': row[7],
                'current_version': row[8]
            }

            p_type = row[4]
            if p_type == 'electronics':
                result['type_details'] = {
                    'brand': row[9],
                    'model': row[10],
                    'warranty_months': row[11],
                    'power_consumption': row[12]
                }
            elif p_type == 'clothing':
                result['type_details'] = {
                    'size': row[13],
                    'color': row[14],
                    'material': row[15],
                    'season': row[16]
                }
            elif p_type == 'food':
                result['type_details'] = {
                    'weight': row[17],
                    'calories': row[18],
                    'expiration_days': row[19],
                    'is_organic': row[20]
                }

            return result
        except Exception as e:
            raise e

    def get_all_products(self, filters: Optional[Dict] = None) -> List[Dict[str, Any]]:
        try:
            query = """
                SELECT id, name, price, product_type, stock_quantity, current_version
                FROM products
                WHERE is_active = 1
            """
            params = []

            if filters:
                if filters.get('search'):
                    query += " AND (name LIKE ? OR description LIKE ?)"
                    search = f"%{filters['search']}%"
                    params.extend([search, search])
                if filters.get('product_type'):
                    query += " AND product_type = ?"
                    params.append(filters['product_type'])

            self.cursor.execute(query, params)
            rows = self.cursor.fetchall()

            return [{
                'id': r[0],
                'name': r[1],
                'price': r[2],
                'product_type': r[3],
                'stock_quantity': r[4],
                'current_version': r[5]
            } for r in rows]
        except Exception as e:
            raise e

    def update_product(self, product_id: int, data: Dict[str, Any]) -> int:
        try:
            for key, val in data.items():
                if key in ['name', 'description', 'price', 'stock_quantity']:
                    self.cursor.execute(f"UPDATE products SET {key} = ? WHERE id = ?", (val, product_id))

            self.cursor.execute(
                "SELECT name, description, price, product_type, stock_quantity FROM products WHERE id = ?",
                (product_id,))
            p_data = self.cursor.fetchone()

            self.cursor.execute("UPDATE products SET current_version = current_version + 1 WHERE id = ?", (product_id,))
            self.cursor.execute("SELECT current_version FROM products WHERE id = ?", (product_id,))
            new_version = self.cursor.fetchone()[0]

            self.cursor.execute("""
                INSERT INTO product_versions (product_id, version_number, name, description, price, product_type, stock_quantity, changed_by)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'user')
            """, (product_id, new_version, p_data[0], p_data[1], p_data[2], p_data[3], p_data[4]))

            self.conn.commit()
            return new_version
        except Exception as e:
            self.conn.rollback()
            raise e

    def delete_product(self, product_id: int) -> bool:
        try:
            self.cursor.execute("UPDATE products SET is_active = 0 WHERE id = ?", (product_id,))
            if self.cursor.rowcount == 0:
                return False
            self.conn.commit()
            return True
        except Exception as e:
            self.conn.rollback()
            raise e

    def get_versions(self, product_id: int) -> List[Dict[str, Any]]:
        try:
            self.cursor.execute("""
                SELECT * FROM product_versions
                WHERE product_id = ?
                ORDER BY version_number DESC
            """, (product_id,))
            rows = self.cursor.fetchall()
            return [{
                'version_number': r[2],
                'name': r[3],
                'description': r[4],
                'price': r[5],
                'product_type': r[6],
                'stock_quantity': r[7],
                'changed_at': r[8],
                'changed_by': r[9]
            } for r in rows]
        except Exception as e:
            raise e

    def get_all_categories(self) -> List[Dict[str, Any]]:
        try:
            self.cursor.execute("""
                SELECT id, name, category_type, parent_id 
                FROM product_categories
                ORDER BY id
            """)
            rows = self.cursor.fetchall()
            return [{
                'id': r[0],
                'name': r[1],
                'category_type': r[2],
                'parent_id': r[3]
            } for r in rows]
        except Exception as e:
            raise e

    def create_category(self, data: Dict[str, Any]) -> int:
        try:
            self.cursor.execute("""
                INSERT INTO product_categories (name, category_type, parent_id)
                VALUES (?, ?, ?)
            """, (data['name'], data['category_type'], data.get('parent_id')))
            self.conn.commit()
            return self.cursor.lastrowid
        except Exception as e:
            self.conn.rollback()
            raise e

    def __del__(self):
        if hasattr(self, 'cursor'):
            self.cursor.close()
        if hasattr(self, 'conn'):
            self.conn.close()