"""Insert data into products table

Revision ID: f83028c1b70e
Revises: ce34f659a48b
Create Date: 2025-11-13 01:57:11.756017

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'f83028c1b70e'
down_revision = 'ce34f659a48b'
branch_labels = None
depends_on = None


def upgrade():
    # Вставка категорій
    op.execute("""
        INSERT OR IGNORE INTO categories (name) VALUES 
        ('Electronics'),
        ('Accessories')
    """)
    
    # Вставка товарів
    op.execute("""
        INSERT INTO products (name, price, active, category_id, created_at) 
        SELECT 'Wireless Mouse', 29.99, 1, id, CURRENT_TIMESTAMP FROM categories WHERE name = 'Accessories'
        UNION ALL
        SELECT 'USB-C Cable', 15.99, 1, id, CURRENT_TIMESTAMP FROM categories WHERE name = 'Accessories'
        UNION ALL
        SELECT 'Smart Watch', 299.99, 1, id, CURRENT_TIMESTAMP FROM categories WHERE name = 'Electronics'
    """)


def downgrade():
    op.execute("""
        DELETE FROM products WHERE name IN 
        ('Wireless Mouse', 'USB-C Cable', 'Smart Watch')
    """)
    
    op.execute("""
        DELETE FROM categories WHERE name IN ('Electronics', 'Accessories') 
        AND id NOT IN (SELECT DISTINCT category_id FROM products WHERE category_id IS NOT NULL)
    """)
