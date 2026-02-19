# Solar Tilt Optimizer (PVGIS Proxy)

MVP para:
- receber latitude/longitude
- obter **tilt** e **azimute (aspect)** ótimos via PVGIS (PVcalc)
- exibir resultado numa UI simples (HTML)

## Rodar localmente

```bash
cd app
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Abra: http://localhost:8000

## Deploy no CapRover

O repo já inclui:
- `Dockerfile`
- `captain-definition`

No CapRover:
1. Create New App
2. Deploy via GitHub (ou "Deploy from Repository")
3. O CapRover fará build do Dockerfile automaticamente

## Notas

- Backend faz proxy para PVGIS para evitar CORS e permitir cache/rate-limit futuramente.
- Convenção PVGIS de orientação (aspect): 0=sul, 90=oeste, -90=leste.
