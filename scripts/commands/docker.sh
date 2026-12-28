compose_viz() {
    cd "$PROJECT_ROOT_DIR" || return 1
    docker run --rm -v "$(pwd)":/cwd pmsipilot/docker-compose-viz render -m
    local status=$?
    cd "$PROJECT_ROOT_DIR"
    continue $status
}

apply_migrations() {
    cd "$PROJECT_ROOT_DIR" || return 1
    docker compose exec "$DOCKER_BACKEND_SERVICE" uv run alembic upgrade head
    local status=$?
    cd "$PROJECT_ROOT_DIR"
    continue $status
}
