# Entrega para AWS

Esta versión conserva el funcionamiento local con Ollama y agrega soporte configurable para Amazon Bedrock.

## Variables locales

```env
LLM_PROVIDER=ollama
EMBEDDING_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b
EMBEDDING_MODEL=nomic-embed-text
```

## Variables AWS

```env
LLM_PROVIDER=bedrock
EMBEDDING_PROVIDER=bedrock
AWS_REGION=us-east-1
BEDROCK_MODEL_ID=amazon.nova-lite-v1:0
BEDROCK_EMBEDDING_MODEL_ID=amazon.titan-embed-text-v2:0
DEMO_MODE=false
ALLOWED_ORIGINS=https://DOMINIO-FRONTEND
```

No se deben subir claves AWS al repositorio. ECS debe usar un Task Role con permiso `bedrock:InvokeModel`.

## Pasos del compañero

1. Habilitar los modelos escogidos en Bedrock en la región configurada.
2. Crear el repositorio ECR y construir la imagen desde la raíz del proyecto.
3. Crear una tarea ECS/Fargate con el puerto 8000.
4. Configurar las variables AWS en la tarea ECS.
5. Publicar el frontend en S3/CloudFront y definir su dominio en `ALLOWED_ORIGINS`.
6. Probar `GET /health`, `POST /api/predict` y `POST /api/chat`.
7. Si la rúbrica exige SageMaker, reemplazar posteriormente la inferencia local del predictor por el endpoint de SageMaker.

## Nota sobre Chroma

Chroma utiliza almacenamiento local. Para una demo inicial se puede reconstruir el índice al desplegar. Para producción, se debe usar almacenamiento persistente o reconstruir el índice desde los documentos al iniciar el servicio.
