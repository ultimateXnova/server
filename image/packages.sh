#!/bin/sh
# packages of both images
set -e
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends \
    apache2 libapache2-mod-php8.4 php8.4-cli php8.4-mysql php8.4-mbstring php8.4-gd php8.4-curl php8.4-xml php8.4-zip php8.4-bcmath php8.4-intl php8.4-opcache \
    mariadb-server mariadb-client ca-certificates curl unzip tini tzdata util-linux procps
# the game brings its own data directory
rm -rf /var/lib/mysql/* /var/lib/apt/lists/* /var/www/html/*
apt-get clean
