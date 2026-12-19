# syntax=docker/dockerfile:1

FROM node:24-bookworm-slim AS build
WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

# Vite embeds these public settings in the bundle at build time.
ARG VITE_API_BASE_URL_CLOUD
ARG VITE_GOOGLE_CLIENT_ID
ARG VITE_MICROSOFT_CLIENT_ID
ENV VITE_API_BASE_URL_CLOUD=${VITE_API_BASE_URL_CLOUD} \
    VITE_API_BASE_URL=${VITE_API_BASE_URL_CLOUD} \
    VITE_GOOGLE_CLIENT_ID=${VITE_GOOGLE_CLIENT_ID} \
    VITE_MICROSOFT_CLIENT_ID=${VITE_MICROSOFT_CLIENT_ID}

RUN test -n "$VITE_API_BASE_URL_CLOUD" || \
    (echo "Set the VITE_API_BASE_URL_CLOUD build argument to the API origin." >&2; exit 1)
RUN npm run build

FROM nginx:stable-alpine AS runtime
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD wget -q -O /dev/null http://127.0.0.1:8080/health || exit 1

CMD ["nginx", "-g", "daemon off;"]
