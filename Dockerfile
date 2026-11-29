# Imagen oficial de Odoo 19 + debugpy para depurar desde VS Code.
ARG ODOO_VERSION=19.0
FROM odoo:${ODOO_VERSION}

USER root

# debugpy: depurador remoto compatible con la extensión Python de VS Code.
# --break-system-packages es necesario en Ubuntu 24.04 (noble), base de la imagen.
RUN pip3 install --no-cache-dir --break-system-packages debugpy \
    && printf '%s\n' \
        '#!/bin/bash' \
        'set -e' \
        'ODOO_BIN="$(command -v odoo)"' \
        'exec python3 -X frozen_modules=off -m debugpy --listen 0.0.0.0:5678 "$ODOO_BIN" "$@"' \
        > /usr/local/bin/odoo-debug \
    && chmod +x /usr/local/bin/odoo-debug

# Volvemos al usuario de la imagen oficial (no cambiar el UID de /var/lib/odoo).
USER odoo
