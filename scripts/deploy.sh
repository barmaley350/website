#!/bin/bash

source .env

BACKEND_DIR="./services/fastapi"
DOCKER_BACKEND_CONTAINER="$PROJECT_NAME-service.backend-1"
PROJECT_ROOT_DIR=$(pwd)

RED='\033[0;41m'
GREEN='\033[0;32m'
GRAY='\033[0;37m'
BLUE='\033[0;34m'
NC='\033[0m'

options=(
    "  ${GREEN}1${NC} - ${BLUE}ruff check --statistics${NC}"
    "  ${GREEN}2${NC} - ${BLUE}ruff check${NC}"
    "  ${GREEN}3${NC} - ${BLUE}ruff check --fix${NC}"
    "  ${GREEN}4${NC} - ${BLUE}git push github / gitlab${NC}"
    "  ${GREEN}5${NC} - ${BLUE}Gen docker-compose.yaml compose-viz${NC}
    \t Генерация docker-compose.yaml визуализации"
    "  ${GREEN}6${NC} - ${BLUE}Make migrations (alembic revision --autogenerate -m)${NC}
    \t Создание миграции. Выполняется в контейнере ${DOCKER_BACKEND_CONTAINER}"
    "  ${GREEN}7${NC} - ${BLUE}Apply migrations (alembic upgrade head)${NC}
    \t Применение миграции. Выполняется в контейнере ${DOCKER_BACKEND_CONTAINER}"
    "  ${GREEN}8${NC} - ${BLUE}uv add${NC}"
    "  ${GREEN}9${NC} - ${BLUE}uv remove${NC}"
    " ${GREEN}10${NC} - ${BLUE}Сгенерировать тестовые данные${NC}
    \t Выполняется в контейнере ${DOCKER_BACKEND_CONTAINER}"
)

line() {
    cols=$(tput cols)
    for ((i=1; i<=cols; i++)); do echo -en "\u2500"; done
    echo -e ""
}

run_ruff_check_statistics() {
    clear
    cd $PROJECT_ROOT_DIR
    cd $BACKEND_DIR
    uv run ruff check --statistics
    cd $PROJECT_ROOT_DIR
}

run_ruff_check() {
    clear
    cd $PROJECT_ROOT_DIR
    cd $BACKEND_DIR
    uv run ruff check
    cd $PROJECT_ROOT_DIR
}

uv_add() {
    clear
    cd $PROJECT_ROOT_DIR
    cd $BACKEND_DIR
    read -p "Название модуля (uv run add ...): " module_name
    uv run add $module_name
    cd $PROJECT_ROOT_DIR
}

uv_remove() {
    clear
    cd $PROJECT_ROOT_DIR
    cd $BACKEND_DIR
    read -p "Название модуля (uv run remove ...): " module_name
    uv run remove $module_name
    cd $PROJECT_ROOT_DIR
}

select_option() {
    case $selected in
        1) run_ruff_check_statistics;;
        2) run_ruff_check;;
        3) run_ruff_check_fix;;
        4) git_push;;
        5) gen_compose_viz;;
        6) make_mirgations;;
        7) apply_mirgations;;
        8) uv_add;;
        9) uv_remove;;
        10) seed_data;;
        # 7) echo "Выход"; exit 0;;
    esac
}

draw_menu() {
    clear
    line
    echo -e "${GREEN}PROJECT_NAME${NC} - ${BLUE}${PROJECT_NAME}${NC}"
    echo -e "${GREEN}PROJECT_ROOT_DIR${NC} - ${BLUE}${PROJECT_ROOT_DIR}${NC}"
    echo -e "${GREEN}DOCKER_BACKEND_CONTAINER${NC} - ${BLUE}${DOCKER_BACKEND_CONTAINER}${NC}"
    line
    echo "Быстрые команды для работы с проектом"
    echo "Для запуска введите номер и нажмите Enter"
    line
    for i in "${!options[@]}"; do
        echo -e "${options[$i]}"
    done
    line
    read -p "Введите номер: " selected
    select_option
}

draw_menu
