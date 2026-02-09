# Docker Setup for XML to Excel Converter

This application can be containerized and run in Docker for easy deployment.

## Quick Start

### Option 1: Using Docker Compose (Recommended)

#### Build and run:
```bash
docker-compose up --build
```

The application will be available at `http://localhost:5000`

#### Run in the background:
```bash
docker-compose up -d --build
```

#### View logs:
```bash
docker-compose logs -f xml-excel-app
```

#### Stop the container:
```bash
docker-compose down
```

---

### Option 2: Using Docker CLI

#### Build the image:
```bash
docker build -t xml-excel-converter:latest .
```

#### Run the container:
```bash
docker run -d \
  -p 5000:5000 \
  -v $(pwd):/app \
  --name xml-excel-app \
  xml-excel-converter:latest
```

#### View logs:
```bash
docker logs -f xml-excel-app
```

#### Stop and remove the container:
```bash
docker stop xml-excel-app
docker rm xml-excel-app
```

---

## Dockerfile Variants

### Development (`Dockerfile`)
- Uses Flask's built-in development server
- Debug mode enabled
- Hot-reload via volume mount
- Suitable for local development

### Production (`Dockerfile.prod`)
- Multi-stage build for smaller image size
- Uses Gunicorn WSGI server
- 4 worker processes
- Optimized for production deployments

#### Build production image:
```bash
docker build -f Dockerfile.prod -t xml-excel-converter:prod .
```

#### Run production container:
```bash
docker run -d \
  -p 5000:5000 \
  --name xml-excel-app-prod \
  xml-excel-converter:prod
```

---

## Environment Variables

The following environment variables can be configured:

| Variable | Default | Description |
|----------|---------|-------------|
| `FLASK_ENV` | development | Flask environment (development/production) |
| `FLASK_DEBUG` | 1 | Enable Flask debug mode (0/1) |
| `FLASK_APP` | app | Flask application module |

#### Set environment variables (Docker Compose):
Edit `docker-compose.yml` and add to the `environment` section:
```yaml
environment:
  - FLASK_ENV=production
  - FLASK_DEBUG=0
```

#### Set environment variables (Docker CLI):
```bash
docker run -d \
  -p 5000:5000 \
  -e FLASK_ENV=production \
  -e FLASK_DEBUG=0 \
  xml-excel-converter:latest
```

---

## Health Check

Both Dockerfiles include a health check that verifies the application is running:

```bash
docker ps --filter "health=healthy"
```

---

## Volume Mounts for Development

To enable hot-reload and edit files without rebuilding:

```bash
docker run -d \
  -p 5000:5000 \
  -v $(pwd):/app \
  xml-excel-converter:latest
```

This mounts your local project directory into the container.

---

## Accessing the Application

Once running, the application is accessible at:

- **Web Interface**: http://localhost:5000
- **API Upload Endpoint**: http://localhost:5000/api/upload
- **Health Check**: http://localhost:5000/api/health

---

## Troubleshooting

### Container won't start
```bash
docker logs xml-excel-app
```

### Port already in use
```bash
docker run -d -p 5001:5000 xml-excel-converter:latest
```
Then access at `http://localhost:5001`

### Rebuild image (after code changes)
```bash
docker-compose down
docker-compose up --build
```

---

## Size Optimization

The production Dockerfile (`Dockerfile.prod`) uses a multi-stage build to reduce image size:
- Builder stage: Installs dependencies
- Final stage: Only includes runtime dependencies

Check image sizes:
```bash
docker images xml-excel-converter
```

---

## Next Steps

- Configure environment variables for your deployment
- Set up volume mounts for persistent file storage if needed
- Integrate with Docker Registry (Docker Hub, Azure Container Registry, etc.)
- Deploy to Kubernetes, AWS ECS, or other orchestration platforms
