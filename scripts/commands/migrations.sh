make_migrations() {
    cd $PROJECT_ROOT_DIR
    read -p "Описание миграции (флаг -m): " description
    docker compose exec ${DOCKER_BACKEND_SERVICE} uv run alembic revision --autogenerate -m "${description}"

    cd $PROJECT_ROOT_DIR
    continue
}
