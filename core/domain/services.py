import re
from .platforms.registry import get_all_platforms

class ProductDomainService:
    @staticmethod
    def normalize_product_variant(title: str, category: str, platform_tag: str = None) -> str:
        """
        Deduze qual é o modelo base (Variação) do produto baseado no título, categoria e plataforma.
        """
        platforms = get_all_platforms()
        for platform in platforms:
            # Se a plataforma for especificada, pula as outras
            if platform_tag:
                if platform_tag.lower() not in platform.__class__.__name__.lower():
                    continue
            
            variant = platform.normalize_variant(title, category)
            if variant:
                return variant

        # Fallback genérico caso nenhuma plataforma trate a combinação
        return f"Outros: {title[:30]}"

    @staticmethod
    def parse_price(price_text: str) -> float:
        """
        Trata e converte a string BRL (ex: 'R$ 4.199,90') para float '4199.90'.
        """
        if not price_text or "sem" in price_text.lower() or "erro" in price_text.lower():
            return 0.0
        
        clean = re.sub(r'[^\d.,]', '', price_text)
        if not clean:
            return 0.0
            
        clean = clean.replace('.', '')
        clean = clean.replace(',', '.')
        
        try:
            return float(clean)
        except ValueError:
            return 0.0
