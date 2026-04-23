from abc import ABC, abstractmethod
from typing import List, Dict

class ProductRepositoryPort(ABC):
    @abstractmethod
    def get_all_products(self) -> List[any]:
        """Recupera a lista global de produtos raw do banco de dados (Adapter)"""
        pass

class OfferStoragePort(ABC):
    @abstractmethod
    def save_cheapest_offers(self, offers: dict) -> None:
        """Salva a lista comparativa final no sistema de armazenamento (SQLite, JSON, etc)"""
        pass

class OfferQueryPort(ABC):
    @abstractmethod
    def get_price_history(self, asin: str) -> List[dict]:
        """Extrai a linha do tempo temporal do preço de uma variante para Analytics."""
        pass
        
    @abstractmethod
    def get_all_variants(self) -> List[Dict]:
        """Extrai todas as informações básicas dos produtos únicos (ASIN, Title)."""
        pass
