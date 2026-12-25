#!/usr/bin/env bash
source .env

BACKEND_DIR="./services/fastapi"
DOCKER_BACKEND_CONTAINER="$PROJECT_NAME-service.backend-1"
DOCKER_BACKEND_SERVICE="service.backend"

PROJECT_ROOT_DIR=$(pwd)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RED='\033[0;31m'; GREEN='\033[0;32m'; BLUE='\033[0;34m'; NC='\033[0m'

source "$SCRIPT_DIR/commands/ruff.sh"
source "$SCRIPT_DIR/commands/git.sh"
source "$SCRIPT_DIR/commands/migrations.sh"

MENU_ORDER=(r1 r2 r3 g1 g2 g3 m1)
# Что показываем в меню
declare -A MENU=(
  [r1]="ruff check --statistics"
  [r2]="ruff check"
  [r3]="ruff check --fix"
  [g1]="git push github"
  [g2]="git push gitlab"
  [g3]="git push github / gitlab"
  [5]="Gen docker-compose.yaml (compose-viz)"
  [m1]="Make migrations (alembic revision --autogenerate)"
  [7]="Apply migrations (alembic upgrade head)"
  [8]="uv add"
  [9]="uv remove"
  [10]="Сгенерировать тестовые данные"
)

# Описания (необязательные)
declare -A DESCS=(
  [5]="Генерация визуализации docker-compose.yaml"
  [m1]="Создание миграции. В контейнере ${DOCKER_BACKEND_CONTAINER}"
  [7]="Применение миграции. В контейнере ${DOCKER_BACKEND_CONTAINER}"
  [10]="Выполняется в контейнере ${DOCKER_BACKEND_CONTAINER}"
)

# Что выполняем
declare -A COMMANDS=(
  [r1]="run_ruff_check_statistics"
  [r2]="run_ruff_check"
  [r3]="run_ruff_check_fix"
  [g1]="git_push_github"
  [g2]="git_push_gitlab"
  [g3]="git_push_github_gitlab"
  [m1]="make_migrations"
  [5]="docker run --rm -v \$(pwd):/cwd pmsipilot/docker-compose-viz render -m"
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
        exit 0
    fi
}

choose_command() {
    line
    while true; do
        IFS= read -rp "Введите команду (Enter для выхода): " choice

        if [[ -z "$choice" ]]; then
            exit 0
        fi

        if [[ -n "${COMMANDS[$choice]:-}" ]]; then
          "${COMMANDS[$choice]}"     # вызов по имени
        fi

        echo -e "${RED}Нет такой команды \"${choice}\", попробуйте ещё раз.${NC}"
    done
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

    for i in "${MENU_ORDER[@]}"; do
      printf "  ${GREEN}%s${NC} - ${BLUE}%s${NC}\n" "$i" "${MENU[$i]}"
      [[ -n "${DESCS[$i]}" ]] && printf "      %s\n" "${DESCS[$i]}"
    done

    choose_command

}

draw_menu
