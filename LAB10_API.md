# Laboratorio Semana 10 - API REST de Recomendaciones

## Requisitos
- Python 3.10+ (o compatible con el entorno)
- Dependencias: fastapi, uvicorn

## Estructura usada
- API: api/app.py
- Generador de JSON para el API: api/build_recommendations_json.py
- JSON final esperado por el API:
  outputs/recommender/k_8/recommendations_by_user.json

## Paso 1: Generar el JSON esperado por el API
Este JSON se construye desde el JSONL generado por Spark.

Comando:
```
python api/build_recommendations_json.py
```

Salida esperada:
- outputs/recommender/k_8/recommendations_by_user.json

Formato (ejemplo):
```
[
  {
    "user_id": 123,
    "cluster": 2,
    "recommendations": [
      {"movie_id": 10, "movie_title": "GoldenEye (1995)", "score": 4.8}
    ]
  }
]
```

## Paso 2: Instalar dependencias del API
```
pip install fastapi uvicorn
```

## Paso 3: Levantar el API
```
python -m uvicorn api.app:app --reload --port 8000
```

## Endpoints requeridos
- GET /recommendations
  - Responde con el listado completo de usuarios y recomendaciones.

- GET /recommendations/{user_id}
  - Responde con la informacion de un usuario en particular.
  - Si no existe el usuario, retorna 404.

## Pruebas rapidas
- http://127.0.0.1:8000/recommendations
- http://127.0.0.1:8000/recommendations/1

## Nota
Si necesitas usar otro JSON, puedes definir la variable de entorno:
RECOMMENDATIONS_JSON
Ejemplo en PowerShell:
```
$env:RECOMMENDATIONS_JSON = "outputs/recommender/k_8/recommendations_by_user.json"
python -m uvicorn api.app:app --reload --port 8000
```
