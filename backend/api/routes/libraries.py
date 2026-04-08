from fastapi import APIRouter

router = APIRouter()

# Catálogo de bibliotecas disponíveis para os robôs
AVAILABLE_LIBRARIES = [
    {"id": "playwright", "name": "Playwright", "category": "web", "description": "Automação web moderna — portais, e-CAC, prefeituras", "required": True},
    {"id": "pandas", "name": "Pandas", "category": "data", "description": "Manipulação de planilhas, conciliação bancária, relatórios"},
    {"id": "openpyxl", "name": "OpenPyXL", "category": "data", "description": "Leitura e escrita de arquivos Excel .xlsx"},
    {"id": "nfelib", "name": "nfelib", "category": "fiscal", "description": "Emissão e parsing de NF-e, NFS-e, CT-e (SEFAZ)"},
    {"id": "python_sped", "name": "python-sped", "category": "fiscal", "description": "Geração de EFD ICMS/IPI, EFD-Contribuições, ECD, ECF"},
    {"id": "ofxparse", "name": "ofxparse", "category": "banking", "description": "Leitura de extratos bancários formato OFX"},
    {"id": "capsolver", "name": "CapSolver", "category": "captcha", "description": "Resolução automática de CAPTCHA (reCAPTCHA, hCaptcha)"},
    {"id": "httpx", "name": "HTTPX", "category": "http", "description": "Requisições HTTP assíncronas para APIs externas"},
    {"id": "pycnab240", "name": "pycnab240", "category": "banking", "description": "Geração de arquivos CNAB 240/400 para bancos brasileiros"},
    {"id": "google_drive", "name": "Google Drive API", "category": "integration", "description": "Upload e download de arquivos no Google Drive"},
    {"id": "pywin32", "name": "pywin32", "category": "desktop", "description": "Automação de aplicações Windows desktop"},
    {"id": "pytesseract", "name": "Tesseract OCR", "category": "ai", "description": "Extração de texto de imagens e PDFs escaneados"},
    {"id": "anthropic", "name": "Claude API", "category": "ai", "description": "Processamento inteligente de documentos e decisões"},
]


@router.get("/")
async def list_libraries():
    return AVAILABLE_LIBRARIES


@router.get("/categories")
async def list_categories():
    cats = list(set(lib["category"] for lib in AVAILABLE_LIBRARIES))
    return sorted(cats)
