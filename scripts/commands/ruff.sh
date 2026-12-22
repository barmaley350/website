run_ruff_check_statistics() {
    # clear
    cd $PROJECT_ROOT_DIR
    cd $BACKEND_DIR
    uv run ruff check --statistics
    cd $PROJECT_ROOT_DIR
    continue
}

run_ruff_check() {
    # clear
    cd $PROJECT_ROOT_DIR
    cd $BACKEND_DIR
    uv run ruff check
    cd $PROJECT_ROOT_DIR
    continue
}

run_ruff_check_fix() {
    # clear
    cd $PROJECT_ROOT_DIR
    cd $BACKEND_DIR
    uv run ruff check --fix
    cd $PROJECT_ROOT_DIR
    continue
}
