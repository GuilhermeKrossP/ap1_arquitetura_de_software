from typing import List, Optional
from .base_platform import PlatformInterface

class PlayStationPlatform(PlatformInterface):
    def get_search_terms(self) -> List[str]:
        return ["https://www.amazon.com.br/s?k=playstation+5+console"]

    def is_raw_match(self, title: str) -> bool:
        t = title.lower()
        keywords = [
            "playstation 5", "playstation®5", "ps5", 
            "dualsense", "dual sense", "playstation portal", 
            "ps vr2", "vr2 sense", "spider-man", "gran turismo"
        ]
        return any(k in t for k in keywords)

    def categorize(self, title: str) -> Optional[str]:
        t = title.lower()
        # Regra de Segurança: Só categoriza se houver indício de ser PlayStation
        if not self.is_raw_match(t):
            return None

        if any(x in t for x in ["console ", "pacote ", "bundle", "edição digital", "digital edition", "disc edition", "disc console"]) and "para console" not in t:
            return "Consoles"
        if "playstation 5 slim" in t or "playstation®5" in t or "playstation 5 pro" in t or "ps5 digital" in t:
            return "Consoles"
        if any(x in t for x in ["controle", "dualsense", "controller", "mando", "joystick"]):
            return "Controles"
        if any(x in t for x in ["jogo", "spider-man", "gran turismo", "ghost of", "resident evil", "pragmata", "mega man", "collection", "game"]):
            return "Jogos"
        if any(x in t for x in ["cabo", "cable", "usb", "suporte", "base", "carregamento", "ssd", "unidade de disco", "vr2", "portal remote", "lcd"]):
            return "Acessórios & Hardware"
        return None

    def normalize_variant(self, title: str, category: str) -> Optional[str]:
        t = title.lower()
        
        if category == "Consoles":
            if "pro" in t:
                return "Console PlayStation 5 PRO"
            elif "slim" in t:
                if "digital" in t or "edição digital" in t or "disk" not in t and "disco" not in t:
                    if "digital" in t or "edição digital" in t:
                        return "Console PlayStation 5 Slim Digital"
                return "Console PlayStation 5 Slim Standard (Disco)"
            elif "digital" in t or "edição digital" in t:
                return "Console PlayStation 5 Base Digital"
            else:
                return "Console PlayStation 5 Standard (Base/Fat)"
                
        elif category == "Controles":
            if "edge" in t or "pro " in t:
                return "Controle DualSense Edge (Pro)"
            elif "dualsense" in t or "controle" in t:
                return "Controle DualSense Padrão"

        elif category == "Acessórios & Hardware":
            if "portal" in t:
                return "PlayStation Portal"
            elif "vr2" in t:
                return "PlayStation VR2"
            elif "unidade de disco" in t or "drive" in t.replace("direct drive", ""):
                return "Leitor de Disco Avulso PS5"
            elif "base de carregamento" in t or "carregador" in t:
                return "Base de Carregamento DualSense"
            elif "cabo" in t or "cable" in t:
                return "Cabo HDMI / USB"
            elif "ssd" in t or "firecuda" in t:
                return "SSD Interno M.2"
            elif "suporte" in t:
                return "Suporte Vertical Console"
                
        elif category == "Jogos":
            if "spider-man" in t:
                return "Jogo: Marvel's Spider-Man 2"
            elif "gran turismo" in t:
                return "Jogo: Gran Turismo 7"
            elif "ghost of" in t:
                return "Jogo: Ghost of Tsushima/Yōtei"
            elif "resident evil" in t:
                return "Jogo: Resident Evil"
            elif "pragmata" in t:
                return "Jogo: Pragmata"
            elif "mega man" in t:
                return "Jogo: Mega Man Collection"
            elif "ea sports" in t or "fc" in t:
                return "Jogo: EA Sports FC"
        
        return None
