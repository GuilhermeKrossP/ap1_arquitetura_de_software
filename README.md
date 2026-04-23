# Antigravity Price Tracker 🚀

Sistema robusto de monitoramento de preços para Amazon (PlayStation & Xbox) utilizando **Arquitetura Hexagonal** e **Playwright**.

## 📌 Funcionalidades
- **Scraper Playwright**: Coleta inteligente de ofertas buscando sempre o menor preço.
- **Monitoramento via CSV**: Gerencie quais produtos rastrear através do arquivo `products_to_monitor.csv`.
- **Integridade ASIN**: Identificação única por SKU da Amazon para evitar dados misturados.
- **Dashboard Web**: Visualização de histórico de preços com gráficos dinâmicos.

## 🛠️ Tecnologias
- **Linguagem**: Python 3.12+
- **Browser Automation**: Playwright
- **Banco de Dados**: SQLite (Persistência Relacional)
- **Frontend**: HTML5, Vanilla CSS, Chart.js

---

## 🚀 Como Rodar

### 1. Preparação do Ambiente (Windows)
```powershell
# Criar ambiente virtual
py -m venv .venv

# Ativar e Instalar dependências
.\.venv\Scripts\activate
pip install playwright pandas playwright-stealth
playwright install chromium
```

### 2. Fluxo de Coleta e Sincronização
```powershell
# 1. Rodar Scraper (Lê o CSV e gera JSON)
.\.venv\Scripts\python.exe plugins/scrapper_amazon/playwright_scraper.py

# 2. Sincronizar com Banco de Dados (SQLite)
py main.py
```

### 3. Iniciar o Dashboard
```powershell
# Iniciar servidor web
py presentation/web_dashboard/app.py
```
👉 Acesse: **[http://localhost:8080](http://localhost:8080)**

---

## 📂 Estrutura do Projeto
- `core/`: Regras de negócio, modelos e portas (Arquitetura Limpa).
- `plugins/`: Adaptadores para Scraper (Playwright) e Banco (SQLite).
- `presentation/`: Servidor web e arquivos do dashboard.
- `products_to_monitor.csv`: Sua lista de produtos de interesse.

---
**Desenvolvido com foco em Integridade de Dados e Performance.**
