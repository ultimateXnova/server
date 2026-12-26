# ultimateXnova with web server, PHP and MariaDB in one container.
#   standalone  Pelican, Pterodactyl, GameAP, plain Docker
#   amp         CubeCoders AMP (needs their base image)

FROM debian:trixie-slim AS standalone
COPY image/packages.sh /tmp/packages.sh
RUN sh /tmp/packages.sh && rm /tmp/packages.sh \
    && useradd --uid 1000 --home-dir /home/container --create-home --shell /bin/bash container
COPY --chmod=755 image/uxn-start image/uxn-install image/uxn-entry image/mysqldump /usr/local/bin/
COPY image/uxn-setup.php /usr/local/share/uxn/
WORKDIR /home/container
EXPOSE 8080
STOPSIGNAL SIGTERM
ENTRYPOINT ["/usr/bin/tini", "--", "/usr/local/bin/uxn-entry"]
CMD []

FROM cubecoders/ampbase:debian AS amp
COPY image/packages.sh /tmp/packages.sh
RUN sh /tmp/packages.sh && rm /tmp/packages.sh
COPY --chmod=755 image/uxn-start image/uxn-install image/mysqldump /usr/local/bin/
COPY image/uxn-setup.php /usr/local/share/uxn/
# the entry point of the base image starts AMP and has to stay
