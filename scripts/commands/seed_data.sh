seed_data() {
    # Все аргументы пробрасываем в Typer: --users, --projects, --drop и т.д.
    # Пример: ./scripts/run.sh s1 --drop
    cd "$PROJECT_ROOT_DIR" || return 1
    docker compose exec "$DOCKER_BACKEND_SERVICE" uv run -m app.scripts.seed_data "$@"
    local status=$?
    finish $status
}
