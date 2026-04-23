import json
import requests
from parsel import Selector
import time
import random
import os
import re
import sys

# Garante a importação do pacote na raiz do scraper
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from core.domain.platforms.registry import get_all_platforms

OUTPUT_JSON = "amazon_products_local.json"

def scrape_amazon_search(search_urls):
    """
    Função 1: Raspa a página de busca para obter a listagem de produtos.
    Implementação robusta com extração Atômica por Card para evitar mistura de dados.
    """
    if isinstance(search_urls, str):
        search_urls = [search_urls]

    all_platforms = get_all_platforms()
    product_data = []
    
    session = requests.Session()
    session.headers.update({
        'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Cache-Control': 'max-age=0'
    })
    
    user_agents = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Edge/122.0.0.0'
    ]

    for search_url in search_urls:
        current_platform_tag = "playstation" if "playstation" in search_url.lower() else "xbox"
        print(f"\n🔍 Buscando vitrine [{current_platform_tag.upper()}]: {search_url}")
        
        success = False
        for attempt in range(5): # Aumentado para 5 tentativas
            try:
                # Delays mais longos e randômicos
                time.sleep(random.uniform(5.0, 15.0))
                
                session.headers['User-Agent'] = random.choice(user_agents)
                session.headers['Referer'] = random.choice(['https://www.google.com.br/', 'https://www.bing.com/', 'https://duckduckgo.com/'])
                
                response = session.get(search_url, timeout=20)
                
                if response.status_code == 200:
                    if "captcha" in response.text.lower() or "bot" in response.text.lower():
                        print(f"🤖 CAPTCHA detectado no conteúdo na tentativa {attempt + 1}. Tentando novamente...")
                        continue
                    success = True
                    break
                
                print(f"⚠️ Status {response.status_code} na tentativa {attempt + 1}. Tentando novamente...")
            except Exception as e:
                print(f"❌ Erro na conexão: {e}")
                
        if not success:
            continue

        try:
            selector = Selector(text=response.text)
            # SELETOR DE CONTAINER (CARD): Garante que os dados venham do mesmo bloco HTML
            cards = selector.css('[data-component-type="s-search-result"]')
            print(f"📦 Encontrados {len(cards)} containers de produtos. Validando integridade...")
            
            for card in cards:
                # 1. Extração Atômica dentro do Card
                asin = card.attrib.get('data-asin')
                title = card.css('h2 span::text').get()
                price = card.css('span.a-price span.a-offscreen::text').get()
                image = card.css('img.s-image::attr(src)').get()
                link_href = card.css('h2 a::attr(href)').get()

                # 2. Construção e Validação de Link
                if not link_href:
                    continue
                
                # Garante link absoluto e limpo
                if asin:
                    link_final = f"https://www.amazon.com.br/dp/{asin}"
                else:
                    link_final = "https://www.amazon.com.br" + link_href if not link_href.startswith('http') else link_href
                
                # Validação de segurança do link Amazon
                if "/dp/" not in link_final and "/gp/product/" not in link_final:
                    continue

                # 3. Categorização Rigorosa via Plataforma Plugin
                category = "Outros"
                for plat in all_platforms:
                    detected_cat = plat.categorize(title or "")
                    if detected_cat:
                        category = detected_cat
                        break

                # 4. VALIDAÇÃO FINAL DE INTEGRIDADE (Ponta a Ponta)
                if not title or not asin or not image or not price:
                    # Descartar se faltar qualquer dado essencial
                    continue
                
                # Preço deve ser válido (maior que 0)
                from core.domain.services import ProductDomainService
                price_val = ProductDomainService.parse_price(price)
                if price_val <= 0:
                    continue

                # 5. Composição do Objeto Coeso
                produto = {
                    "id": asin, # ASIN é a identidade imutável na Amazon
                    "nome": title.strip(),
                    "imagem": image,
                    "preco_texto": price.strip(),
                    "preco_float": price_val,
                    "url": link_final,
                    "categoria": category,
                    "plataforma": current_platform_tag,
                    "fonte": "amazon"
                }
                
                product_data.append(produto)
                    
        except Exception as e:
            print(f"⚠️ Falha ao processar seletor da página: {e}")

    # Salva o resultado final validado
    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(product_data, f, ensure_ascii=False, indent=4)
        
    print(f"\n✅ Pipeline Finalizado! {len(product_data)} produtos com integridade 100% validada salvos.")


def enrich_with_manufacturer_sku(limit=3):
    """
    Função 2: Entra na página individual dos produtos para obter o SKU do fabricante
    salvando incrementalmente para nunca repetir produtos já visitados.
    """
    if not os.path.exists(OUTPUT_JSON):
        print(f"Arquivo {OUTPUT_JSON} não encontrado. Execute a busca primeiro.")
        return

    with open(OUTPUT_JSON, 'r', encoding='utf-8') as f:
        product_data = json.load(f)

    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept-Language': 'pt-BR,pt;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
    }

    processed_count = 0
    updated = False

    for item in product_data:
        if processed_count >= limit:
            break
            
        # Pula se o script já processou esse produto anteriormente validando a chave "manufacturer_sku"
        if "manufacturer_sku" in item and item["manufacturer_sku"] not in [None, "Erro", "Não encontrado"]:
            continue

        # Constrói a URL Padrão/Canônica usando o SKU (ASIN), à prova de banners com javascript:void(0)
        url = item.get("url")
        sku = item.get("sku_amazon") or item.get("sku", "")
        if "javascript" in url or not url.startswith("http") or len(url) < 15:
            url = f"https://www.amazon.com.br/dp/{sku}"
            item["url"] = url

        title = item.get("title", "")
        print(f"\n[{processed_count+1}/{limit}] Acessando aba do produto: {title[:50]}...")
        
        try:
            # Pausa humana crucial entre cada produto
            time.sleep(random.uniform(2.5, 5.0))
            
            response = requests.get(url, headers=headers)
            
            if response.status_code == 503:
                print("⚠️ Bloqueado por CAPTCHA da Amazon. Parando execução para proteger seu IP.")
                break
                
            response.raise_for_status()
            sel = Selector(text=response.text)
            
            found_model = "Não encontrado na página"
            
            # Vamos iterar por todos os elementos comuns da Amazon que guardam as especificações
            rows = sel.css('tr, li, div')
            for r in rows:
                # Pega todo texto do elemento e une em uma string para encontrar a combinação de campos
                text = " ".join(r.css('*::text').getall()).replace('\n', ' ').strip()
                text_lower = text.lower()
                
                # Procura explicitamente por Modelo ou Referência de Fabricante
                if 'número do modelo' in text_lower or 'referência do fabricante' in text_lower:
                    parts = re.split(r'(?i)número do modelo|referência do fabricante', text)
                    if len(parts) > 1:
                        # Limpa espaços em brancos invisíveis, dois pontos, etc.
                        clean_val = parts[-1].replace(':', '').strip().replace('\u200e', '')
                        if clean_val and len(clean_val) < 40 and " {" not in clean_val:
                            found_model = clean_val
                            break

            print(f" -> Modelo do Fabricante extraído: {found_model}")
            item["manufacturer_sku"] = found_model
            updated = True
            processed_count += 1
            
        except Exception as e:
            print(f"Erro ao acessar {url}: {e}")
            item["manufacturer_sku"] = f"Erro: {str(e)}"
            updated = True
            processed_count += 1

    # Ao final da rodada de no máximo 3 itens, salvamos o JSON com as chaves atualizadas
    if updated:
        with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
            json.dump(product_data, f, ensure_ascii=False, indent=4)
        print(f"\nConcluído! {processed_count} produtos enriquecidos incrementalmente.")
    else:
        print("\nTodos os produtos do JSON já estão enriquecidos ou limite foi atingido.")

if __name__ == "__main__":
    termos_de_busca = []
    for platform in get_all_platforms():
        termos_de_busca.extend(platform.get_search_terms())

    print("Iniciando varredura modular pelas vitrines da Amazon baseada nas Plataformas registradas...")
    scrape_amazon_search(termos_de_busca)
    
    # Executa apenas nos próximos 3 produtos da lista que NÃO tem o 'manufacturer_sku'
    # enrich_with_manufacturer_sku(limit=3)
