run_ruff_check_statistics() {
    # clear
    cd "$PROJECT_ROOT_DIR"
    cd "$BACKEND_DIR"
    uv run ruff check --statistics
    local status=$?
    cd "$PROJECT_ROOT_DIR"
    continue $status
}

run_ruff_check() {
    # clear
    cd "$PROJECT_ROOT_DIR"
    cd "$BACKEND_DIR"
    uv run ruff check
    local status=$?
    cd "$PROJECT_ROOT_DIR"
    continue $status
}

run_ruff_check_fix() {
    # clear
    cd "$PROJECT_ROOT_DIR"
    cd "$BACKEND_DIR"
    uv run ruff check --fix
    local status=$?
    cd "$PROJECT_ROOT_DIR"
    continue $status
}
