FROM node:22-alpine AS assets
WORKDIR /ui
COPY src/frontend/angular.json src/frontend/tsconfig.json src/frontend/package*.json ./
RUN npm ci --no-audit --no-fund --ignore-scripts
COPY src/frontend/web/ web/
RUN npm run build

FROM caddy:2.10-alpine
LABEL org.opencontainers.image.source="https://github.com/Endeavoury/ArchiYAML"
ENV XDG_DATA_HOME=/tmp/data XDG_CONFIG_HOME=/tmp/config
RUN setcap -r /usr/bin/caddy
COPY src/frontend/Caddyfile /etc/caddy/Caddyfile
COPY LICENSE.md /srv/LICENSE
COPY --from=assets /ui/dist/build/browser/ /srv/
USER 65534:65534
EXPOSE 8080
HEALTHCHECK --interval=20s --timeout=4s --start-period=5s CMD wget -q -O /dev/null http://127.0.0.1:8080/ || exit 1
