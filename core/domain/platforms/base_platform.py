from abc import ABC, abstractmethod
from typing import List, Optional

class PlatformInterface(ABC):
    @abstractmethod
    def get_search_terms(self) -> List[str]:
        """Retorna uma lista de URLs do Amazon Search (vitrines) dessa plataforma."""
        pass

    @abstractmethod
    def is_raw_match(self, title: str) -> bool:
        """Determina se o título bruto pertence genericamente a este ecossistema."""
        pass

    @abstractmethod
    def categorize(self, title: str) -> Optional[str]:
        """Tenta inferir a qual categoria primária pertence (Consoles, Jogos, etc). Retorna None se não pertence a categoria mapeada do escopo."""
        pass

    @abstractmethod
    def normalize_variant(self, title: str, category: str) -> Optional[str]:
        """Recebe o titulo e a categoria baseada e consolida na variação específica (ex: 'Console Playstation 5 PRO')."""
        pass
