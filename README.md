# DummyJSON Pytest Suite

Сценарии:
1. /users — в списке есть email emily.johnson@x.dummyjson.com
2. /auth/login → токен → /auth/me — авторизация
3. /products — ≥ 5 продуктов с title/description/price
4. /products/search — поиск по 5 ключевым словам

## Запуск локально
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest -q
```

## CI
Запуск через GitHub Actions (см .github/workflows/ci.yml) — каждый push/PR и по расписанию раз в день.
