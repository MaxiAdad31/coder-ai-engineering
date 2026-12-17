# Quickstart — procedimiento objetivo (después de implementación)

Este documento es un contrato de ejecución previsto; los archivos productivos y dependencias aún no existen necesariamente. No ejecutar pruebas reales hasta completar etapas 07–08 y autorizar consumo.

```bash
cd "$HOME/Documents/coder/coder-ai-engineering/pre-entrega-01"
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest --cov=llm_client --cov=main --cov-report=term-missing --cov-fail-under=85
python -m ruff check .
cp -n .env.example .env
```

requirements-dev.txt incluye requirements.txt. Versiones reproducibles se fijan en etapa 07. Editar .env local con proveedor, modelo compatible habilitado, y credencial correspondiente; no compartir ni versionar. Comprobar `git check-ignore .env` antes de introducir secretos. No sobrescribir .env existente. Configurar max_tokens=256 y max_retries=0 para smoke tests reales si se desea limitar consumo. No usar claves reales en CI.

```bash
python main.py
```

Resultado esperado: respuesta completa y texto incremental a «¿Qué es la entropía?», identificación de proveedor y modo, diagnóstico seguro y salida no cero ante fallo esperado. Repetir con el otro proveedor cambiando únicamente configuración; variables exportadas en shell prevalecen sobre dotenv. Registrar fecha, commit, proveedor, modelo, modo, PASS/FAIL y categoría segura de error si aplica; no registrar claves ni payloads sensibles.

| Prueba manual | Estado inicial |
|---|---|
| OpenAI completa | PENDING |
| OpenAI streaming | PENDING |
| Anthropic completa | PENDING |
| Anthropic streaming | PENDING |

Antes de entregar: instalación limpia, pytest offline, Ruff, cobertura ≥85%, CI verde, cuatro pruebas reales, revisión de secretos y rúbrica, aprobación humana en PR. README final debe reflejar comandos realmente probados.
