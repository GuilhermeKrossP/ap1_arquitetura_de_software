import asyncio
import json
import hashlib
import os
import pandas as pd
from playwright.async_api import async_playwright
from playwright_stealth import Stealth
import random
import re
from urllib.parse import quote_plus

# Configurações
CSV_FILE = "products_to_monitor.csv"
OUTPUT_JSON = "amazon_products_local.json"

def calculate_csv_hash(filepath):
    """Calcula um hash SHA256 do arquivo CSV."""
    hasher = hashlib.sha256()
    with open(filepath, 'rb') as f:
        buf = f.read()
        hasher.update(buf)
    return hasher.hexdigest()

async def get_best_offer(page, product_name):
    """
    Busca Inteligente:
    1. Pesquisa o nome específico.
    2. Filtra por relevância de palavras-chave.
    3. Elimina ruídos (ex: cabos em busca de consoles).
    4. Seleciona o menor preço entre os válidos.
    """
    search_url = f"https://www.amazon.com.br/s?k={quote_plus(product_name)}"
    print(f"🔍 Buscando Inteligente: {product_name}...", flush=True)
    
    try:
        await page.goto(search_url, wait_until="load", timeout=30000)
        await asyncio.sleep(random.uniform(2, 4))
        
        # Check for CAPTCHA
        content = await page.content()
        if "captcha" in content.lower() or "robot" in content.lower():
            print("🤖 Bloqueio temporário. Tentando manobra de evasão...", flush=True)
            await page.mouse.wheel(0, 500)
            await asyncio.sleep(random.uniform(3, 6))
            await page.reload()

        await page.wait_for_selector('.s-result-item', timeout=15000)
    except Exception as e:
        print(f"⚠️ Aviso: Falha na resposta da página para '{product_name}'", flush=True)
    
    products = await page.query_selector_all('div[data-component-type="s-search-result"]')
    if not products:
        products = await page.query_selector_all('.s-result-item[data-asin]')

    valid_offers = []
    
    # Palavras negativas para evitar ruído (se não estiverem na busca original)
    negative_keywords = ["cabo", "suporte", "capa", "adesivo", "case", "bag", "bolsa"]
    search_lower = product_name.lower()
    active_negative = [nk for nk in negative_keywords if nk not in search_lower]

    for product in products:
        try:
            asin = await product.get_attribute('data-asin')
            if not asin or len(asin) < 5: continue

            title_el = await product.query_selector('h2 a span')
            if not title_el: continue
            title = await title_el.inner_text()
            title_lower = title.lower()

            # Filtro Inteligente: Palavras Negativas
            if any(nk in title_lower for nk in active_negative):
                continue

            # Filtro de Relevância
            keywords = [k for k in re.findall(r'\w+', search_lower) if len(k) > 3]
            match_count = sum(1 for k in keywords if k in title_lower)
            if match_count < len(keywords) * 0.5:
                continue

            # Preço
            price_text = ""
            for selector in ['span.a-price span.a-offscreen', '.a-price-whole', '.a-color-price']:
                el = await product.query_selector(selector)
                if el:
                    price_text = await el.inner_text()
                    if price_text: break
            
            if not price_text: continue
            
            price_digits = re.sub(r'[^\d,]', '', price_text)
            if not price_digits: continue
            price_clean = float(price_digits.replace(',', '.'))
            
            img_el = await product.query_selector('img.s-image')
            img_url = await img_el.get_attribute('src') if img_el else ""
            
            if price_clean > 15.0: # Filtra itens muito baratos (possíveis erros/cabos)
                valid_offers.append({
                    "id": asin,
                    "nome": title.strip(),
                    "imagem": img_url,
                    "preco_texto": f"R$ {price_digits}",
                    "preco_num": price_clean,
                    "url": f"https://www.amazon.com.br/dp/{asin}"
                })
        except:
            continue

    if not valid_offers:
        print(f"⚠️ Nenhum resultado confiável para '{product_name}'", flush=True)
        return None
        
    # SELEÇÃO INTELIGENTE: Menor preço entre os itens validados
    best_offer = sorted(valid_offers, key=lambda x: x['preco_num'])[0]
    print(f"✅ Melhor Oferta: {best_offer['nome'][:45]}... por {best_offer['preco_texto']}", flush=True)
    return best_offer

async def main():
    if not os.path.exists(CSV_FILE):
        print(f"Erro: Arquivo {CSV_FILE} não encontrado.")
        return

    csv_hash = calculate_csv_hash(CSV_FILE)
    df = pd.read_csv(CSV_FILE)
    results = []
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        )
        
        page = await context.new_page()
        stealth = Stealth()
        await stealth.apply_stealth_async(page)

        for _, row in df.iterrows():
            # Delay aleatório para simular comportamento humano
            await asyncio.sleep(random.uniform(4, 8))
            best_offer = await get_best_offer(page, row['name'])
            
            if best_offer:
                best_offer.update({
                    'categoria': row['category'],
                    'plataforma': row['platform'],
                    'csv_hash': csv_hash,
                    'timestamp_coleta': pd.Timestamp.now().isoformat()
                })
                results.append(best_offer)
        
        await browser.close()

    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=4)
        
    print(f"\n✨ Scraper Finalizado! {len(results)} ofertas salvas com integridade SHA256.", flush=True)

if __name__ == "__main__":
    asyncio.run(main())
