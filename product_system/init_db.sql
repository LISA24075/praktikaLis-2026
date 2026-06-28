-- Удаляем старые таблицы
DROP TABLE IF EXISTS product_versions CASCADE;
DROP TABLE IF EXISTS electronics CASCADE;
DROP TABLE IF EXISTS clothing CASCADE;
DROP TABLE IF EXISTS food CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS product_categories CASCADE;

-- Таблица категорий (иерархия)
CREATE TABLE product_categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    category_type VARCHAR(50) NOT NULL,
    parent_id INTEGER REFERENCES product_categories(id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Таблица продуктов (базовая)
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    price DECIMAL(12,2) CHECK (price >= 0),
    product_type VARCHAR(20) NOT NULL CHECK (product_type IN ('electronics', 'clothing', 'food')),
    category_id INTEGER REFERENCES product_categories(id),
    stock_quantity INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    current_version INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    current_version_id INTEGER
);

-- Таблица электроники (наследник)
CREATE TABLE electronics (
    id SERIAL PRIMARY KEY,
    product_id INTEGER NOT NULL UNIQUE REFERENCES products(id) ON DELETE CASCADE,
    brand VARCHAR(100),
    model VARCHAR(100),
    warranty_months INTEGER DEFAULT 12,
    power_consumption DECIMAL(8,2)
);

-- Таблица одежды (наследник)
CREATE TABLE clothing (
    id SERIAL PRIMARY KEY,
    product_id INTEGER NOT NULL UNIQUE REFERENCES products(id) ON DELETE CASCADE,
    size VARCHAR(20),
    color VARCHAR(50),
    material VARCHAR(100),
    season VARCHAR(20)
);

-- Таблица продуктов питания (наследник)
CREATE TABLE food (
    id SERIAL PRIMARY KEY,
    product_id INTEGER NOT NULL UNIQUE REFERENCES products(id) ON DELETE CASCADE,
    weight DECIMAL(10,2),
    calories INTEGER,
    expiration_days INTEGER,
    is_organic BOOLEAN DEFAULT FALSE
);

-- Таблица версионирования
CREATE TABLE product_versions (
    id SERIAL PRIMARY KEY,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    version_number INTEGER NOT NULL,
    name VARCHAR(255),
    description TEXT,
    price DECIMAL(12,2),
    product_type VARCHAR(20),
    stock_quantity INTEGER,
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    changed_by VARCHAR(100) DEFAULT 'system',
    UNIQUE(product_id, version_number)
);

-- Добавляем внешний ключ
ALTER TABLE products ADD CONSTRAINT fk_product_current_version
    FOREIGN KEY (current_version_id) REFERENCES product_versions(id);

-- Функция создания первой версии
CREATE OR REPLACE FUNCTION create_first_version_product()
RETURNS TRIGGER AS $$
DECLARE
    new_version_id INTEGER;
BEGIN
    INSERT INTO product_versions (
        product_id, version_number, name, description, price,
        product_type, stock_quantity, changed_at
    ) VALUES (
        NEW.id, 1, NEW.name, NEW.description, NEW.price,
        NEW.product_type, NEW.stock_quantity,
        CURRENT_TIMESTAMP
    ) RETURNING id INTO new_version_id;

    NEW.current_version_id = new_version_id;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_product_first_version
    BEFORE INSERT ON products
    FOR EACH ROW
    EXECUTE FUNCTION create_first_version_product();

-- Функция создания новой версии
CREATE OR REPLACE FUNCTION create_product_version()
RETURNS TRIGGER AS $$
DECLARE
    next_version INTEGER;
    new_version_id INTEGER;
BEGIN
    SELECT COALESCE(MAX(version_number), 0) + 1 INTO next_version
    FROM product_versions
    WHERE product_id = NEW.id;

    INSERT INTO product_versions (
        product_id, version_number, name, description, price,
        product_type, stock_quantity, changed_at, changed_by
    ) VALUES (
        NEW.id, next_version, NEW.name, NEW.description, NEW.price,
        NEW.product_type, NEW.stock_quantity,
        CURRENT_TIMESTAMP, current_user
    ) RETURNING id INTO new_version_id;

    NEW.current_version_id = new_version_id;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_product_versioning
    BEFORE UPDATE ON products
    FOR EACH ROW
    EXECUTE FUNCTION create_product_version();

-- Индексы
CREATE INDEX idx_product_categories_parent ON product_categories(parent_id);
CREATE INDEX idx_products_name ON products(name);
CREATE INDEX idx_products_type ON products(product_type);
CREATE INDEX idx_products_active ON products(is_active);
CREATE INDEX idx_versions_product ON product_versions(product_id);
CREATE INDEX idx_versions_number ON product_versions(version_number);

-- Тестовые данные
INSERT INTO product_categories (name, category_type, parent_id) VALUES
    ('Все товары', 'root', NULL),
    ('Электроника', 'category', 1),
    ('Одежда', 'category', 1),
    ('Продукты питания', 'category', 1),
    ('Смартфоны', 'subcategory', 2),
    ('Ноутбуки', 'subcategory', 2);

INSERT INTO products (name, description, price, product_type, category_id, stock_quantity) VALUES
    ('iPhone 15 Pro', 'Смартфон Apple', 999.99, 'electronics', 5, 10),
    ('Ноутбук ASUS ROG', 'Игровой ноутбук', 1500.00, 'electronics', 6, 5),
    ('Футболка хлопковая', 'Хлопковая футболка', 29.99, 'clothing', 3, 50),
    ('Шоколад молочный', 'Молочный шоколад', 3.99, 'food', 4, 100);

INSERT INTO electronics (product_id, brand, model, warranty_months, power_consumption) VALUES
    (1, 'Apple', 'iPhone 15 Pro', 12, 20.0),
    (2, 'ASUS', 'ROG Strix', 24, 150.0);

INSERT INTO clothing (product_id, size, color, material, season) VALUES
    (3, 'M', 'Белый', 'Хлопок', 'Лето');

INSERT INTO food (product_id, weight, calories, expiration_days, is_organic) VALUES
    (4, 100.0, 550, 180, FALSE);