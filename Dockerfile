# Build stage - generate static files
FROM python:3.12-alpine AS builder

WORKDIR /build

COPY data/ data/
COPY templates/ templates/
COPY build.py .

RUN python build.py

# Production stage - serve with nginx
FROM nginx:alpine

# Copy nginx config
COPY deploy/nginx.conf /etc/nginx/conf.d/default.conf

# Copy static files
COPY --from=builder /build/index.html /usr/share/nginx/html/
COPY index.html /usr/share/nginx/html/
COPY impressum.html /usr/share/nginx/html/
COPY css/ /usr/share/nginx/html/css/
COPY assets/ /usr/share/nginx/html/assets/
COPY favicon* /usr/share/nginx/html/

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD wget --quiet --tries=1 --spider http://localhost:80/ || exit 1

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
