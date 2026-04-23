import json
from typing import List
from core.domain.ports import ProductRepositoryPort
from core.domain.models import Product

class LocalJsonProductAdapter(ProductRepositoryPort):
    def __init__(self, filepath: str):
        self.filepath = filepath

    def get_all_products(self) -> List[Product]:
        """
        Lê o JSON gerado pelo scraper e mapeia para a entidade de domínio Product.
        Implementa VALIDAÇÃO RIGOROSA e correção de links para garantir integridade.
        """
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception as e:
            print(f"Erro ao ler adapter local: {e}")
            return []

        products = []
        
        # Processamento de lista plana (Novo Padrão)
        raw_items = []
        if isinstance(data, list):
            raw_items = data
        else:
            # Normaliza formato antigo para processamento único
            for cat, items in data.items():
                for it in items:
                    it['categoria'] = cat
                    raw_items.append(it)

        for item in raw_items:
            # 1. Extração de Campos (Mapeamento Flexível para suportar variações de chaves)
            asin = item.get('id') or item.get('asin') or item.get('sku_amazon')
            title = item.get('nome') or item.get('title')
            price_txt = item.get('preco_texto') or item.get('price')
            img = item.get('imagem') or item.get('image')
            link = item.get('url') or item.get('link')
            cat = item.get('categoria') or item.get('category', 'Outros')
            plat = item.get('plataforma') or item.get('platform', 'xbox')

            # 2. CORREÇÃO DE LINKS (Requisito Crítico)
            if link and link.startswith('/'):
                link = "https://www.amazon.com.br" + link
            
            # 3. VALIDAÇÃO DE INTEGRIDADE (Sanity Check)
            if not title or not asin or not img or not link:
                continue # DESCARTA: Dados essenciais ausentes
            
            if "amazon.com.br" not in link or ("/dp/" not in link and "/gp/product/" not in link):
                continue # DESCARTA: Link inválido ou fora do padrão Amazon
            
            # 4. Criação do Objeto de Domínio
            p = Product(
                asin=asin,
                title=title.strip(),
                url=link,
                price_text=price_txt if price_txt else "0",
                category=cat,
                platform=plat,
                image_url=img
            )

            # 5. Validação Final via Entidade
            if p.validate():
                products.append(p)
                
        return products
