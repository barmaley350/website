make_migrations() {
    # Описание можно передать аргументом: ./run.sh m1 "add users table"
    local description="${1:-}"

    cd "$PROJECT_ROOT_DIR" || return 1
    if [[ -z "$description" ]]; then
        read -rp "Описание миграции (флаг -m): " description
    fi
    docker compose exec "$DOCKER_BACKEND_SERVICE" uv run alembic revision --autogenerate -m "$description"
    local status=$?

    cd "$PROJECT_ROOT_DIR"
    continue $status
}

aply_migrations() {
    # Описание можно передать аргументом: ./run.sh m1 "add users table"
    local description="${1:-}"

    cd "$PROJECT_ROOT_DIR" || return 1
    docker compose exec "$DOCKER_BACKEND_SERVICE" uv run alembic upgrade head
    local status=$?

    cd "$PROJECT_ROOT_DIR"
    continue $status
}
