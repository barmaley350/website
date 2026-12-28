.PHONY: docker-up docker-down docker-build docker-logs docker-restart docker-ps

COMPOSE_FILE = docker-compose.yaml
COMPOSE_CMD  = docker compose -f $(COMPOSE_FILE)

# begin комманды для docker
docker-up:
	$(COMPOSE_CMD) up -d --build

docker-down:
	$(COMPOSE_CMD) down

docker-build:
	$(COMPOSE_CMD) build

docker-logs:
	$(COMPOSE_CMD) logs -f

docker-restart:
	$(COMPOSE_CMD) down && $(COMPOSE_CMD) up -d --build

docker-ps:
	$(COMPOSE_CMD) ps

# end коммманды для docker

run:
	@bash ./scripts/run.sh $(ARGS)
