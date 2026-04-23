from typing import List, Optional
from .base_platform import PlatformInterface

class XboxPlatform(PlatformInterface):
    def get_search_terms(self) -> List[str]:
        return ["https://www.amazon.com.br/s?k=xbox+series+x+console", "https://www.amazon.com.br/s?k=xbox+series+s+console"]

    def is_raw_match(self, title: str) -> bool:
        t = title.lower()
        return "xbox" in t

    def categorize(self, title: str) -> Optional[str]:
        t = title.lower()
        # Regra de Segurança: Só categoriza se houver indício de ser Xbox
        if not self.is_raw_match(t):
            return None

        if "xbox one" in t or "xbox series" in t:
            if "console" in t:
                return "Consoles"
            if "controle" in t or "controller" in t:
                return "Controles"
            if "jogo" in t or "game " in t:
                return "Jogos"
            return "Consoles"
            
        if "xbox" in t and ("acessório" in t or "cabo" in t or "bateria" in t):
            return "Acessórios & Hardware"
        
        return None

    def normalize_variant(self, title: str, category: str) -> Optional[str]:
        t = title.lower()
        
        if category == "Consoles":
            if "series x" in t:
                return "Console Xbox Series X"
            elif "series s" in t:
                return "Console Xbox Series S"
            elif "xbox one" in t:
                return "Console Xbox One"
                
        elif category == "Controles":
            if "elite" in t:
                return "Controle Xbox Elite"
            else:
                return "Controle Xbox Wireless Padrão"
                
        elif category == "Acessórios & Hardware":
             if "bateria" in t or "carregador" in t:
                 return "Kit Jogar e Carregar Xbox"

        elif category == "Jogos":
             if "halo" in t:
                 return "Jogo: Halo Infinite"
             elif "forza" in t:
                 return "Jogo: Forza Horizon 5"
                 
        return None
