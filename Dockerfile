FROM nginx:alpine
LABEL org.opencontainers.image.source="https://github.com/FAZuH/fazuh-site"

COPY site.conf /etc/nginx/conf.d/default.conf
COPY public/ /srv/site/
EXPOSE 8080
