# Meridian target — black-box image. The site is COPIED in, not bind-mounted,
# so students who run the container don't get a readable source folder.
FROM nginx:alpine
COPY site/ /usr/share/nginx/html/
COPY nginx/default.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
# healthcheck so `docker ps` shows the target is serving
HEALTHCHECK --interval=30s --timeout=3s CMD wget -qO- http://127.0.0.1/ >/dev/null || exit 1
