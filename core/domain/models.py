from dataclasses import dataclass

@dataclass
class Product:
    asin: str      # ID Único (Amazon Standard Identification Number)
    title: str
    url: str
    price_text: str
    category: str  # Categoria Base (Consoles, Controles, etc)
    platform: str  # Playstation ou Xbox
    image_url: str = ""
    
    def validate(self) -> bool:
        """Validação rigorosa de integridade do produto."""
        if not self.asin or not self.title:
            return False
        if not self.url or "amazon.com.br" not in self.url:
            return False
        if not self.image_url or not self.image_url.startswith("http"):
            return False
        return True

@dataclass
class PriceVariant:
    asin: str      # Referência ao produto real
    base_model: str
    price_value: float
    original_title: str
    url: str
    category: str
    platform: str
    image_url: str = ""
