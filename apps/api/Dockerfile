FROM node:24-alpine AS frontend-build

WORKDIR /app

COPY package.json package-lock.json ./
COPY apps/web-app/package.json apps/web-app/package.json
COPY apps/portal/package.json apps/portal/package.json
COPY apps/widget/package.json apps/widget/package.json
RUN npm ci

COPY apps/web-app ./apps/web-app
COPY apps/portal ./apps/portal
COPY apps/widget ./apps/widget

ARG VITE_API_BASE=/api
ENV VITE_API_BASE=$VITE_API_BASE

RUN npm run build --workspace @qleap/web-app
RUN npm run build --workspace @qleap/portal
RUN npm run build --workspace @qleap/widget

FROM python:3.13-slim

WORKDIR /app

COPY apps/api/pyproject.toml ./apps/api/pyproject.toml
COPY apps/api/package.json ./apps/api/package.json
COPY apps/api/src ./apps/api/src
RUN python -m pip install --no-cache-dir -e ./apps/api

COPY --from=frontend-build /app/apps/web-app/dist ./apps/web-app/dist
COPY --from=frontend-build /app/apps/portal/dist ./apps/portal/dist
COPY --from=frontend-build /app/apps/widget/dist ./apps/widget/dist

EXPOSE 9010

CMD ["python", "-m", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "9010"]
