#!/bin/sh
set -eu

# Existing home volumes may contain npm files created by root during older builds.
if [ "$(id -u)" = 0 ]; then
    cache=/home/paseo/.npm
    if [ ! -e "$cache" ]; then
        install -d -m 700 -o paseo -g paseo "$cache"
    fi
    find -P "$cache" -xdev -user root -exec chown -h paseo:paseo {} +
    gosu paseo test -w "$cache"
fi

exec /usr/local/bin/paseo-docker-entrypoint "$@"
