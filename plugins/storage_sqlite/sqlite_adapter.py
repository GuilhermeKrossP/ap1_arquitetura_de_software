import sqlite3
import os
from typing import List, Dict
from core.domain.ports import OfferStoragePort, OfferQueryPort

# Define o caminho do banco de dados na raiz do projeto de forma absoluta
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_DB_PATH = os.path.join(PROJECT_ROOT, "amazon_offers_history.db")

class SQLiteStorageAdapter(OfferStoragePort):
    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            # Tabela de Produtos (Metadata estável)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS products (
                    asin TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    url TEXT NOT NULL,
                    image_url TEXT,
                    category TEXT,
                    platform TEXT
                )
            ''')
            # Tabela de Histórico de Preços
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS price_snapshots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id TEXT,
                    price REAL NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (product_id) REFERENCES products (asin)
                )
            ''')
            conn.commit()

    def save_cheapest_offers(self, offers: dict):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            for variant_name, dto in offers.items():
                cursor.execute('''
                    INSERT INTO products (asin, title, url, image_url, category, platform)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(asin) DO UPDATE SET
                        title=excluded.title,
                        url=excluded.url,
                        image_url=excluded.image_url
                ''', (dto.asin, dto.original_title, dto.url, dto.image_url, dto.category, dto.platform))
                
                cursor.execute('''
                    INSERT INTO price_snapshots (product_id, price)
                    VALUES (?, ?)
                ''', (dto.asin, dto.price_value))
            conn.commit()

class SQLiteQueryAdapter(OfferQueryPort):
    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        self.db_path = db_path

    def get_price_history(self, asin: str) -> List[dict]:
        if not os.path.exists(self.db_path):
            return []
            
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                SELECT s.timestamp, s.price, p.title, p.url, p.image_url
                FROM price_snapshots s
                JOIN products p ON s.product_id = p.asin
                WHERE p.asin = ?
                ORDER BY s.timestamp ASC
            ''', (asin,))
            return [dict(row) for row in cursor.fetchall()]

    def get_all_variants(self) -> List[dict]:
        if not os.path.exists(self.db_path):
            return []
            
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT asin, title, platform FROM products ORDER BY title ASC')
            return [dict(row) for row in cursor.fetchall()]
