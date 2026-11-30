COMPOSE := docker compose
DB ?= odoo_dev
MOD ?= biblioteca

.PHONY: help up build down logs restart recreate shell install update reset scaffold psql test

help: ## Muestra esta ayuda
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

up: ## Arranca el entorno (con rebuild)
	$(COMPOSE) up -d --build

build: ## Reconstruye la imagen de Odoo (tras cambiar el Dockerfile)
	$(COMPOSE) build

down: ## Para los contenedores (conserva los volúmenes)
	$(COMPOSE) down

logs: ## Sigue los logs de Odoo
	$(COMPOSE) logs -f odoo

restart: ## Reinicia Odoo (necesario tras cambios en .py)
	$(COMPOSE) restart odoo

recreate: ## Recrea contenedores para aplicar cambios de .env / docker-compose.yml (conserva volúmenes)
	$(COMPOSE) up -d --force-recreate

shell: ## Abre una shell dentro del contenedor de Odoo
	$(COMPOSE) exec odoo bash

install: ## Instala un módulo: make install MOD=mi_modulo
	$(COMPOSE) exec -T odoo odoo -d $(DB) -i $(MOD) --stop-after-init --no-http
	$(COMPOSE) restart odoo

update: ## Actualiza un módulo: make update MOD=mi_modulo
	$(COMPOSE) exec -T odoo odoo -d $(DB) -u $(MOD) --stop-after-init --no-http
	$(COMPOSE) restart odoo

test: ## Ejecuta los tests de un módulo: make test MOD=biblioteca
	# --test-enable fuerza el arranque HTTP aunque se pase --no-http,
	# por eso usamos otro puerto para no chocar con el servidor principal.
	$(COMPOSE) exec -T odoo odoo -d $(DB) -u $(MOD) --test-enable --stop-after-init --http-port=8169
	$(COMPOSE) restart odoo

reset: ## ⚠️ Borra TODAS las bases de datos y volúmenes y vuelve a arrancar
	$(COMPOSE) down -v
	$(COMPOSE) up -d --build

scaffold: ## Genera un módulo vacío: make scaffold MOD=mi_modulo
	# Executamos con el UID/GID del host para que los archivos creados sean editables.
	$(COMPOSE) exec --user $$(id -u):$$(id -g) odoo odoo scaffold $(MOD) /mnt/extra-addons

psql: ## Abre psql contra la BD de desarrollo
	$(COMPOSE) exec db psql -U odoo -d $(DB)
