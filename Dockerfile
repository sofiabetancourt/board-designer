# How the host builds and runs the app.

# Stage 1: build the frontend. Node is only needed for this step.
FROM node:26.14.0-slim AS frontend
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Stage 2: the server that actually runs.
FROM python:3.14.11-slim
WORKDIR /app/backend
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ ./
COPY --from=frontend /app/frontend/dist /app/frontend/dist

# The host says which port to use in PORT. The proxy options make the server
# read each visitor's own address instead of the host's.
CMD uvicorn main:app --host 0.0.0.0 --port ${PORT:-10000} --proxy-headers --forwarded-allow-ips='*'
