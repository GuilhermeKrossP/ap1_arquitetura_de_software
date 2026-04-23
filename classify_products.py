import json
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from core.domain.platforms.registry import get_all_platforms

def classify_products(input_file="amazon_products_local.json", output_file="amazon_classified.json"):
    with open(input_file, 'r', encoding='utf-8') as f:
        products = json.load(f)
        
    classified = {
        "Consoles": [],
        "Controles": [],
        "Volantes": [],
        "Headsets & Áudio": [],
        "Jogos": [],
        "Acessórios & Hardware": [],
        "Outros": []
    }
    
    platforms = get_all_platforms()

    for p in products:
        title = p.get("title", "")
        category = None
        
        # Iterar nas plataformas para que elas categorizem de forma independente
        for platform in platforms:
            if platform.is_raw_match(title):
                category = platform.categorize(title)
                if category:
                    break
        
        # Filtros de fallback neutros (Volantes e Headsets não ligados unicamente a uma gen)
        if not category:
            title_lower = title.lower()
            if any(x in title_lower for x in ["volante", "pedais", "driving force", "g923", "g29"]):
                category = "Volantes"
            elif any(x in title_lower for x in ["headset", "fone", "áudio"]):
                category = "Headsets & Áudio"
            else:
                category = "Outros"
            
        if category not in classified:
            classified[category] = []
            
        classified[category].append({
            "title": p.get("title"),
            "url": p.get("url"),
            "price": p.get("price_current"),
            "rating": p.get("rating"),
            "image": p.get("image", "")
        })
        
    classified = {k: v for k, v in classified.items() if len(v) > 0}
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(classified, f, ensure_ascii=False, indent=4)
        
    print(f"Classificação modular concluída com sucesso! Objeto salvo em {output_file}\n")
    print("Resumo do agrupamento:")
    for cat, items in classified.items():
        print(f" -> {cat}: {len(items)} produtos")

if __name__ == "__main__":
    classify_products()
