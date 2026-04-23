from typing import List, Dict
from core.domain.ports import ProductRepositoryPort, OfferQueryPort
from core.domain.models import PriceVariant
from core.domain.services import ProductDomainService

class FindCheapestVariantsUseCase:
    def __init__(self, repository: ProductRepositoryPort):
        self.repository = repository

    def execute(self) -> Dict[str, PriceVariant]:
        """
        Orquestra a busca das melhores ofertas.
        O agrupamento por variante continua para fins de 'Comparação', 
        mas cada PriceVariant agora carrega seu ASIN único.
        """
        all_products = self.repository.get_all_products()
        groups: Dict[str, List[PriceVariant]] = {}

        for p in all_products:
            if not p.validate():
                continue

            price = ProductDomainService.parse_price(p.price_text)
            if price <= 0.0:
                continue

            variant_name = ProductDomainService.normalize_product_variant(p.title, p.category, p.platform)
            if "Outros:" in variant_name:
                continue

            variant_dto = PriceVariant(
                asin=p.asin,
                base_model=variant_name,
                price_value=price,
                original_title=p.title,
                url=p.url,
                category=p.category,
                platform=p.platform,
                image_url=p.image_url
            )
            
            if variant_name not in groups:
                groups[variant_name] = []
            groups[variant_name].append(variant_dto)

        cheapest_results = {}
        for variant_name, items in groups.items():
            # Seleciona o produto mais barato do grupo, mas mantém sua identidade (ASIN)
            sorted_items = sorted(items, key=lambda x: x.price_value)
            cheapest_results[variant_name] = sorted_items[0]

        return cheapest_results

class GetPriceHistoryUseCase:
    def __init__(self, query_port: OfferQueryPort):
        self.query_port = query_port
        
    def execute(self, asin: str) -> dict:
        """
        Busca histórico por ASIN (ID Único).
        Isso garante que a imagem, nome e link retornados sejam do MESMO produto.
        """
        history = self.query_port.get_price_history(asin)
        if not history:
            return {"asin": asin, "error": "Produto não encontrado ou sem histórico."}
            
        prices = [float(h['price']) for h in history]
        
        return {
            "asin": asin,
            "title": history[-1]['title'],
            "current_price": prices[-1],
            "lowest_historical_price": min(prices),
            "highest_historical_price": max(prices),
            "latest_url": history[-1]['url'],
            "latest_image_url": history[-1]['image_url'],
            "total_records": len(prices),
            "timeline": history
        }
