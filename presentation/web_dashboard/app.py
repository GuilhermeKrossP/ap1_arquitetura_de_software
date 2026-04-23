import json
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

# Import ports and use cases
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from plugins.storage_sqlite.sqlite_adapter import SQLiteQueryAdapter
from core.application.use_cases import GetPriceHistoryUseCase

# Setup
query_adapter = SQLiteQueryAdapter()
use_case = GetPriceHistoryUseCase(query_port=query_adapter)

class DashboardHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed_url = urlparse(self.path)
        
        # 1. API: Lista todos os produtos únicos
        if parsed_url.path == '/api/variants':
            try:
                products = query_adapter.get_all_variants()
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps(products).encode('utf-8'))
            except Exception as e:
                print(f"Erro em /api/variants: {e}")
                self.send_error(500)
            return
            
        # 2. API: Histórico de Preço por ASIN
        elif parsed_url.path == '/api/history':
            try:
                query_params = parse_qs(parsed_url.query)
                asin = query_params.get('asin', [''])[0]
                
                stats = use_case.execute(asin)
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps(stats).encode('utf-8'))
            except Exception as e:
                print(f"Erro em /api/history para ASIN {asin}: {e}")
                self.send_error(500)
            return
        
        elif parsed_url.path == '/':
            self.path = '/static/index.html'
            return super().do_GET()
            
        else:
            # Garante que arquivos estáticos sejam servidos corretamente
            if not self.path.startswith('/static/') and not os.path.exists(os.path.join(os.getcwd(), self.path.strip('/'))):
                self.path = '/static' + self.path
            return super().do_GET()

if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    port = 8080
    
    try:
        # Usando ThreadingHTTPServer para lidar com requisições concorrentes do dashboard
        server_address = ('', port)
        httpd = ThreadingHTTPServer(server_address, DashboardHandler)
        print("🚀 Servidor Analytics Web (THREADED) inicializado!")
        print(f"👉 ACESSE: http://localhost:{port}")
        httpd.serve_forever()
    except Exception as e:
        print(f"Erro ao iniciar servidor: {e}")
