#!/usr/bin/env bash
source .env

BACKEND_DIR="./services/fastapi"
DOCKER_BACKEND_CONTAINER="$PROJECT_NAME-service.backend-1"
PROJECT_ROOT_DIR=$(pwd)

GREEN='\033[0;32m'; BLUE='\033[0;34m'; NC='\033[0m'

# Что показываем в меню
declare -A MENU=(
  [1]="ruff check --statistics"
  [2]="ruff check"
  [3]="ruff check --fix"
  [4]="git push github / gitlab"
  [5]="Gen docker-compose.yaml (compose-viz)"
  [6]="Make migrations (alembic revision --autogenerate)"
  [7]="Apply migrations (alembic upgrade head)"
  [8]="uv add"
  [9]="uv remove"
  [10]="Сгенерировать тестовые данные"
)

# Описания (необязательные)
declare -A DESCS=(
  [5]="Генерация визуализации docker-compose.yaml"
  [6]="Создание миграции. В контейнере ${DOCKER_BACKEND_CONTAINER}"
  [7]="Применение миграции. В контейнере ${DOCKER_BACKEND_CONTAINER}"
  [10]="Выполняется в контейнере ${DOCKER_BACKEND_CONTAINER}"
)

# Что выполняем
declare -A COMMANDS=(
  [1]="run_ruff_check_statistics"
  [2]="run_ruff_check"
  [3]="ruff check --fix"
  [4]="git push github"
  [5]="docker run --rm -v \$(pwd):/cwd pmsipilot/docker-compose-viz render -m"
  [6]="docker compose exec ${DOCKER_BACKEND_CONTAINER} uv run alembic revision --autogenerate -m"
  [7]="docker compose exec ${DOCKER_BACKEND_CONTAINER} uv run alembic upgrade head"
)


line() {
    cols=$(tput cols)
    for ((i=1; i<=cols; i++)); do echo -en "\u2500"; done
    echo
}

continue() {
    line
    read -p "Нажмите Enter для продолжения, любую другую клавишу — выход: " -n 1 -r key
    echo
    line

    if [[ -z "$key" ]]; then
        draw_menu
    else
        # echo "Выход."
        exit 0
    fi
}
run_ruff_check_statistics() {
    clear
    cd $PROJECT_ROOT_DIR
    cd $BACKEND_DIR
    uv run ruff check --statistics
    cd $PROJECT_ROOT_DIR
    continue
}

run_ruff_check() {
    clear
    cd $PROJECT_ROOT_DIR
    cd $BACKEND_DIR
    uv run ruff check
    cd $PROJECT_ROOT_DIR
    continue
}

# Печать меню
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

    for i in $(seq 1 10); do
      printf "  ${GREEN}%s${NC} - ${BLUE}%s${NC}\n" "$i" "${MENU[$i]}"
      [[ -n "${DESCS[$i]}" ]] && printf "      %s\n" "${DESCS[$i]}"
    done

    line
    read -rp "Введите номер: " choice

    if [[ -n "$choice" && "$choice" =~ ^[0-9]+$ ]] && (( choice < ${#COMMANDS[@]} )); then
      "${COMMANDS[$choice]}"     # вызов по имени
    else
      exit 0
    fi
}

draw_menu
