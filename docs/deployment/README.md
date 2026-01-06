# Deployment Guide

## Docker Deployment

### Building the Image

```bash
docker build -t cookieflow-iprotator:latest .
```

### Running the Container

```bash
docker run -d \
  --name cookieflow \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/config:/app/config \
  -e LUMINATI_API_KEY=your_key \
  -e LUMINATI_CUSTOMER_ID=your_id \
  cookieflow-iprotator:latest
```

### Docker Compose

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  cookieflow:
    build: .
    volumes:
      - ./data:/app/data
      - ./config:/app/config
    environment:
      - LUMINATI_API_KEY=${LUMINATI_API_KEY}
      - LUMINATI_CUSTOMER_ID=${LUMINATI_CUSTOMER_ID}
    restart: unless-stopped
```

## Kubernetes Deployment

### Deployment Manifest

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: cookieflow-deployment
spec:
  replicas: 3
  selector:
    matchLabels:
      app: cookieflow
  template:
    metadata:
      labels:
        app: cookieflow
    spec:
      containers:
      - name: cookieflow
        image: cookieflow-iprotator:latest
        env:
        - name: LUMINATI_API_KEY
          valueFrom:
            secretKeyRef:
              name: proxy-secrets
              key: luminati_api_key
        volumeMounts:
        - name: data
          mountPath: /app/data
        - name: config
          mountPath: /app/config
      volumes:
      - name: data
        persistentVolumeClaim:
          claimName: cookieflow-data
      - name: config
        configMap:
          name: cookieflow-config
```

## Environment Variables

Required:
- `LUMINATI_API_KEY`: Luminati API key
- `LUMINATI_CUSTOMER_ID`: Luminati customer ID

Optional:
- `ENCRYPTION_KEY`: Encryption key for sensitive data
- `COOKIE_ENCRYPTION_KEY`: Cookie encryption key
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)

