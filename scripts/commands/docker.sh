compose_viz() {
    cd "$PROJECT_ROOT_DIR" || return 1
    docker run --rm -v "$(pwd)":/cwd pmsipilot/docker-compose-viz render -m
    local status=$?
    cd "$PROJECT_ROOT_DIR"
    finish $status
}
