git_push_github() {
    # clear
    cd "$PROJECT_ROOT_DIR"
    git push github main
    local status=$?
    # git push gitlab main
    cd "$PROJECT_ROOT_DIR"
    continue $status
}


git_push_gitlab() {
    # clear
    cd "$PROJECT_ROOT_DIR"
    git push gitlab main
    local status=$?
    cd "$PROJECT_ROOT_DIR"
    continue $status
}

git_push_github_gitlab() {
    # clear
    cd "$PROJECT_ROOT_DIR"
    git push github main
    git push gitlab main
    local status=$?
    cd "$PROJECT_ROOT_DIR"
    continue $status
}
