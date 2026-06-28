from fastapi import FastAPI, Request, Form, Query, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from typing import Optional, List, Dict, Any
import os

from app.database import engine
from app.models import Base
from app.repositories.orm_repository import ORMProductRepository
from app.repositories.native_repository import NativeProductRepository

# Создаем приложение
app = FastAPI(title="Product Management System")

# Создаем таблицы
Base.metadata.create_all(bind=engine)

# Шаблоны
templates = Jinja2Templates(directory=os.path.join(os.path.dirname(__file__), "templates"))


# Функция выбора репозитория
def get_repository(use_orm: bool = True):
    if use_orm:
        return ORMProductRepository()
    else:
        return NativeProductRepository()


# Простой HTML
SIMPLE_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Система учета продуктов</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: 'Segoe UI', Arial, sans-serif; background: #f0f2f5; padding: 20px; }
        .container { max-width: 1400px; margin: 0 auto; }
        h1 { text-align: center; color: #1a73e8; margin-bottom: 20px; }

        .top-bar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; flex-wrap: wrap; gap: 10px; }
        .mode-switcher { display: flex; gap: 5px; }
        .mode-btn { padding: 8px 20px; border: 2px solid #1a73e8; border-radius: 5px; background: white; color: #1a73e8; cursor: pointer; text-decoration: none; }
        .mode-btn.active { background: #1a73e8; color: white; }

        .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
        .card { background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
        .card-full { grid-column: 1 / -1; }
        .card h2 { font-size: 18px; border-bottom: 2px solid #1a73e8; padding-bottom: 10px; margin-top: 0; margin-bottom: 15px; }

        .form-group { margin-bottom: 12px; }
        label { display: block; font-weight: 600; font-size: 14px; margin-bottom: 4px; }
        input, select { width: 100%; padding: 8px 10px; border: 1px solid #ddd; border-radius: 5px; font-size: 14px; }
        input:focus, select:focus { outline: none; border-color: #1a73e8; }

        button, .btn { background: #1a73e8; color: white; padding: 8px 20px; border: none; border-radius: 5px; cursor: pointer; font-size: 14px; text-decoration: none; display: inline-block; }
        .btn-danger { background: #dc3545; }
        .btn-success { background: #28a745; }
        .btn-sm { padding: 4px 12px; font-size: 12px; }

        table { width: 100%; border-collapse: collapse; font-size: 14px; }
        th, td { padding: 10px; text-align: left; border-bottom: 1px solid #eee; }
        th { background: #f8f9fa; font-weight: 600; }
        tr:hover { background: #f8f9fa; }

        .badge { display: inline-block; padding: 2px 12px; border-radius: 12px; font-size: 12px; color: white; }
        .badge-electronics { background: #17a2b8; }
        .badge-clothing { background: #28a745; }
        .badge-food { background: #6f42c1; }
        .badge-version { background: #ffc107; color: #333; }

        .tree { margin-top: 10px; font-size: 14px; }
        .tree-item { padding: 5px 0; }
        .tree-item .name { font-weight: 600; }
        .tree-item .type { color: #6c757d; font-size: 12px; }
        .tree-children { margin-left: 20px; padding-left: 15px; border-left: 2px solid #1a73e8; }

        .versions-list { max-height: 300px; overflow-y: auto; }
        .version-item { padding: 8px 12px; margin: 4px 0; background: #f8f9fa; border-radius: 5px; border-left: 3px solid #1a73e8; }
        .version-current { background: #d4edda; border-left-color: #28a745; }

        .details { background: #e8f0fe; padding: 15px; border-radius: 8px; line-height: 1.8; }
        .flex { display: flex; gap: 10px; flex-wrap: wrap; align-items: center; }
        .mt-10 { margin-top: 10px; }
        .mb-10 { margin-bottom: 10px; }
        .text-muted { color: #6c757d; }
        .search-form { display: flex; gap: 10px; flex-wrap: wrap; }
        .search-form input, .search-form select { width: auto; flex: 1; min-width: 150px; }

        @media (max-width: 768px) { .grid { grid-template-columns: 1fr; } }
    </style>
</head>
<body>
<div class="container">
    <h1>🛒 Система учета продуктов</h1>

    <div class="top-bar">
        <div class="mode-switcher">
            <a href="/?use_orm=true" class="mode-btn {% if use_orm %}active{% endif %}">🔷 ORM</a>
            <a href="/?use_orm=false" class="mode-btn {% if not use_orm %}active{% endif %}">🔶 Native SQL</a>
        </div>
        <span class="text-muted">Текущий режим: {% if use_orm %}ORM{% else %}Native SQL{% endif %}</span>
    </div>

    <div class="grid">
        <!-- Форма создания -->
        <div class="card">
            <h2>➕ Добавить продукт</h2>
            <form action="/add" method="post">
                <input type="hidden" name="use_orm" value="{{ use_orm }}">
                <div class="form-group">
                    <label>Название *</label>
                    <input type="text" name="name" required>
                </div>
                <div class="form-group">
                    <label>Описание</label>
                    <input type="text" name="description">
                </div>
                <div class="form-group">
                    <label>Цена *</label>
                    <input type="number" name="price" step="0.01" required>
                </div>
                <div class="form-group">
                    <label>Количество</label>
                    <input type="number" name="stock_quantity" value="0">
                </div>
                <div class="form-group">
                    <label>Тип продукта</label>
                    <select name="product_type" id="productType" onchange="toggleFields()">
                        <option value="electronics">Электроника</option>
                        <option value="clothing">Одежда</option>
                        <option value="food">Продукты питания</option>
                    </select>
                </div>
                <div id="electronicsFields">
                    <div class="form-group">
                        <label>Бренд</label>
                        <input type="text" name="brand">
                    </div>
                    <div class="form-group">
                        <label>Модель</label>
                        <input type="text" name="model">
                    </div>
                    <div class="form-group">
                        <label>Гарантия (мес.)</label>
                        <input type="number" name="warranty_months" value="12">
                    </div>
                </div>
                <div id="clothingFields" style="display:none;">
                    <div class="form-group">
                        <label>Размер</label>
                        <input type="text" name="size" value="M">
                    </div>
                    <div class="form-group">
                        <label>Цвет</label>
                        <input type="text" name="color" value="Черный">
                    </div>
                    <div class="form-group">
                        <label>Материал</label>
                        <input type="text" name="material" value="Хлопок">
                    </div>
                </div>
                <div id="foodFields" style="display:none;">
                    <div class="form-group">
                        <label>Вес (г)</label>
                        <input type="number" name="weight" step="0.01">
                    </div>
                    <div class="form-group">
                        <label>Калории</label>
                        <input type="number" name="calories">
                    </div>
                    <div class="form-group">
                        <label>Срок годности (дней)</label>
                        <input type="number" name="expiration_days">
                    </div>
                    <div class="form-group">
                        <label>Органический</label>
                        <select name="is_organic">
                            <option value="0">Нет</option>
                            <option value="1">Да</option>
                        </select>
                    </div>
                </div>
                <div class="form-group">
                    <label>Категория</label>
                    <select name="category_id">
                        <option value="">Без категории</option>
                        {% for cat in categories %}
                        <option value="{{ cat.id }}">{{ cat.name }}</option>
                        {% endfor %}
                    </select>
                </div>
                <button type="submit">Добавить</button>
            </form>
            {% if error %}
            <div style="background:#f8d7da; color:#721c24; padding:10px; border-radius:5px; margin-top:10px;">
                ❌ Ошибка: {{ error }}
            </div>
            {% endif %}
        </div>

        <!-- Список -->
        <div class="card">
            <h2>📋 Список продуктов</h2>
            <form action="/" method="get" class="search-form">
                <input type="hidden" name="use_orm" value="{{ use_orm }}">
                <input type="text" name="search" placeholder="Поиск..." value="{{ search or '' }}">
                <select name="product_type">
                    <option value="">Все типы</option>
                    <option value="electronics" {% if product_type == 'electronics' %}selected{% endif %}>Электроника</option>
                    <option value="clothing" {% if product_type == 'clothing' %}selected{% endif %}>Одежда</option>
                    <option value="food" {% if product_type == 'food' %}selected{% endif %}>Продукты питания</option>
                </select>
                <button type="submit">🔍</button>
                <a href="/?use_orm={{ use_orm }}" class="btn" style="background:#6c757d;">Сброс</a>
            </form>

            {% if products %}
            <table>
                <thead>
                    <tr>
                        <th>Название</th>
                        <th>Цена</th>
                        <th>Тип</th>
                        <th>Кол-во</th>
                        <th>Версия</th>
                        <th></th>
                    </tr>
                </thead>
                <tbody>
                    {% for p in products %}
                    <tr>
                        <td>{{ p.name }}</td>
                        <td>{{ p.price }}</td>
                        <td><span class="badge badge-{{ p.product_type }}">{{ p.product_type }}</span></td>
                        <td>{{ p.stock_quantity }}</td>
                        <td><span class="badge badge-version">v{{ p.current_version }}</span></td>
                        <td>
                            <a href="/product/{{ p.id }}?use_orm={{ use_orm }}" class="btn btn-sm">📜</a>
                            <a href="/delete/{{ p.id }}?use_orm={{ use_orm }}" class="btn btn-sm btn-danger" onclick="return confirm('Удалить продукт?')">❌</a>
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
            {% else %}
            <p class="text-muted">Нет продуктов</p>
            {% endif %}
        </div>

        <!-- Категории -->
        <div class="card card-full">
            <h2>📂 Категории продуктов</h2>

            <div style="margin-bottom: 15px;">
                <h4 style="margin-bottom: 10px;">Добавить категорию</h4>
                <form action="/add_category" method="post" class="flex" style="gap:10px;">
                    <input type="hidden" name="use_orm" value="{{ use_orm }}">
                    <input type="text" name="name" placeholder="Название" required style="flex:1;">
                    <select name="category_type" required>
                        <option value="root">Корневая</option>
                        <option value="category">Категория</option>
                        <option value="subcategory">Подкатегория</option>
                    </select>
                    <select name="parent_id" style="flex:1;">
                        <option value="">Корневая</option>
                        {% for cat in categories %}
                        <option value="{{ cat.id }}">{{ cat.name }}</option>
                        {% endfor %}
                    </select>
                    <button type="submit" class="btn-success">Добавить</button>
                </form>
            </div>

            {% if category_tree %}
            <div class="tree">
                {% for cat in category_tree recursive %}
                <div class="tree-item">
                    <span class="name">{{ cat.name }}</span>
                    <span class="type">({{ cat.category_type }})</span>
                    {% if cat.children %}
                    <div class="tree-children">
                        {{ loop(cat.children) }}
                    </div>
                    {% endif %}
                </div>
                {% endfor %}
            </div>
            {% else %}
            <p class="text-muted">Нет категорий. Добавьте первую!</p>
            {% endif %}
        </div>
    </div>
</div>

<script>
function toggleFields() {
    const type = document.getElementById('productType').value;
    document.getElementById('electronicsFields').style.display = type === 'electronics' ? 'block' : 'none';
    document.getElementById('clothingFields').style.display = type === 'clothing' ? 'block' : 'none';
    document.getElementById('foodFields').style.display = type === 'food' ? 'block' : 'none';
}
</script>
</body>
</html>
"""


# ==================== ЭНДПОИНТЫ ====================

@app.get("/", response_class=HTMLResponse)
async def index(
        request: Request,
        search: Optional[str] = None,
        product_type: Optional[str] = None,
        use_orm: bool = Query(True),
        error: Optional[str] = None
):
    try:
        repo = get_repository(use_orm)

        filters = {}
        if search:
            filters['search'] = search
        if product_type:
            filters['product_type'] = product_type

        products = repo.get_all_products(filters if filters else None)
        categories = repo.get_all_categories()
        category_tree = build_tree_from_list(categories)

        from jinja2 import Template
        template = Template(SIMPLE_HTML)
        html = template.render(
            products=products,
            categories=categories,
            category_tree=category_tree,
            search=search or '',
            product_type=product_type or '',
            use_orm=use_orm,
            error=error
        )
        return HTMLResponse(content=html)
    except Exception as e:
        return HTMLResponse(content=f"<h1>Ошибка</h1><p>{str(e)}</p>", status_code=500)


@app.post("/add")
async def add_product(
        name: str = Form(...),
        description: Optional[str] = Form(None),
        price: float = Form(...),
        product_type: str = Form("electronics"),
        stock_quantity: int = Form(0),
        category_id: Optional[int] = Form(None),
        # Electronics fields
        brand: Optional[str] = Form(None),
        model: Optional[str] = Form(None),
        warranty_months: int = Form(12),
        # Clothing fields
        size: Optional[str] = Form(None),
        color: Optional[str] = Form(None),
        material: Optional[str] = Form(None),
        season: Optional[str] = Form(None),
        # Food fields
        weight: Optional[float] = Form(None),
        calories: Optional[int] = Form(None),
        expiration_days: Optional[int] = Form(None),
        is_organic: int = Form(0),
        use_orm: bool = Form(True)
):
    try:
        repo = get_repository(use_orm)

        data = {
            "name": name,
            "description": description,
            "price": price,
            "product_type": product_type,
            "stock_quantity": stock_quantity,
            "category_id": category_id if category_id else None
        }

        if product_type == 'electronics':
            data.update({
                "brand": brand,
                "model": model,
                "warranty_months": warranty_months
            })
        elif product_type == 'clothing':
            data.update({
                "size": size or "M",
                "color": color or "Черный",
                "material": material or "Хлопок",
                "season": season
            })
        elif product_type == 'food':
            data.update({
                "weight": weight,
                "calories": calories,
                "expiration_days": expiration_days,
                "is_organic": bool(is_organic)
            })

        repo.create_product(data)
        return RedirectResponse(f"/?use_orm={use_orm}", status_code=303)
    except Exception as e:
        return RedirectResponse(f"/?use_orm={use_orm}&error={str(e)}", status_code=303)


@app.get("/product/{product_id}", response_class=HTMLResponse)
async def product_detail(
        request: Request,
        product_id: int,
        use_orm: bool = Query(True)
):
    repo = get_repository(use_orm)
    product = repo.get_product(product_id)
    if not product:
        return HTMLResponse("<h1>404 - Продукт не найден</h1>", status_code=404)

    versions = repo.get_versions(product_id)
    categories = repo.get_all_categories()
    category_tree = build_tree_from_list(categories)
    products = repo.get_all_products()

    from jinja2 import Template
    template = Template(SIMPLE_HTML)
    html = template.render(
        products=products,
        selected_product=product,
        versions=versions,
        categories=categories,
        category_tree=category_tree,
        use_orm=use_orm,
        search=None,
        product_type=None
    )
    return HTMLResponse(content=html)


@app.get("/product/{product_id}/version/{version_num}", response_class=HTMLResponse)
async def product_version(
        request: Request,
        product_id: int,
        version_num: int,
        use_orm: bool = Query(True)
):
    repo = get_repository(use_orm)
    version_data = repo.get_product(product_id, version_num)
    if not version_data:
        return HTMLResponse("<h1>404 - Версия не найдена</h1>", status_code=404)

    versions = repo.get_versions(product_id)
    categories = repo.get_all_categories()
    category_tree = build_tree_from_list(categories)
    products = repo.get_all_products()

    from jinja2 import Template
    template = Template(SIMPLE_HTML)
    html = template.render(
        products=products,
        selected_product=version_data,
        versions=versions,
        categories=categories,
        category_tree=category_tree,
        use_orm=use_orm,
        search=None,
        product_type=None,
        is_version=True,
        version_number=version_num
    )
    return HTMLResponse(content=html)


@app.post("/update/{product_id}")
async def update_product(
        product_id: int,
        new_name: str = Form(...),
        new_price: float = Form(...),
        use_orm: bool = Form(True)
):
    repo = get_repository(use_orm)
    try:
        repo.update_product(product_id, {
            "name": new_name,
            "price": new_price
        })
        return RedirectResponse(f"/product/{product_id}?use_orm={use_orm}", status_code=303)
    except Exception:
        return RedirectResponse(f"/?use_orm={use_orm}", status_code=303)


@app.get("/delete/{product_id}")
async def delete_product(product_id: int, use_orm: bool = Query(True)):
    repo = get_repository(use_orm)
    repo.delete_product(product_id)
    return RedirectResponse(f"/?use_orm={use_orm}", status_code=303)


@app.post("/add_category")
async def add_category(
        name: str = Form(...),
        category_type: str = Form(...),
        parent_id: Optional[int] = Form(None),
        use_orm: bool = Form(True)
):
    repo = get_repository(use_orm)
    try:
        repo.create_category({
            "name": name,
            "category_type": category_type,
            "parent_id": parent_id if parent_id else None
        })
        return RedirectResponse(f"/?use_orm={use_orm}", status_code=303)
    except Exception as e:
        return RedirectResponse(f"/?use_orm={use_orm}&error={str(e)}", status_code=303)


def build_tree_from_list(items, parent_id=None):
    """Строит дерево из списка элементов"""
    result = []
    for item in items:
        if item.get('parent_id') == parent_id:
            children = build_tree_from_list(items, item.get('id'))
            item_data = {
                'id': item.get('id'),
                'name': item.get('name'),
                'category_type': item.get('category_type'),
                'children': children
            }
            result.append(item_data)
    return result


@app.get("/health")
async def health():
    return {"status": "ok"}