#!/usr/bin/env bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

if [[ -f "$PROJECT_ROOT_DIR/.env" ]]; then
    source "$PROJECT_ROOT_DIR/.env"
else
    echo "WARN: .env не найден — команды с docker/БД работать не будут" >&2
fi

BACKEND_DIR="./services/fastapi"
DOCKER_BACKEND_CONTAINER="${PROJECT_NAME:-app}-service.backend-1"
DOCKER_BACKEND_SERVICE="service.backend"
RED='\033[0;31m'; GREEN='\033[0;32m'; BLUE='\033[0;34m'; NC='\033[0m'

# 1 — интерактивное меню, 0 — команда из аргументов (меню не показываем)
INTERACTIVE=1

source "$SCRIPT_DIR/commands/ruff.sh"
source "$SCRIPT_DIR/commands/git.sh"
source "$SCRIPT_DIR/commands/migrations.sh"
source "$SCRIPT_DIR/commands/docker.sh"
source "$SCRIPT_DIR/commands/seed_data.sh"

# Поддерживаемые ключи — единственный источник истины для --help и валидации
CHOICES=(r1 r2 r3 g1 g2 g3 m1 m2 s1)

# Что и в каком порядке показываем в меню ("line" — горизонтальный разделитель)
MENU_ORDER=(r1 r2 r3 line g1 g2 g3 line m1 m2 line s1)

# Что показываем в меню
declare -A MENU=(
  [r1]="ruff check --statistics"
  [r2]="ruff check"
  [r3]="ruff check --fix"
  [g1]="git push github"
  [g2]="git push gitlab"
  [g3]="git push github / gitlab"
  [m1]="Make migrations (alembic revision --autogenerate)"
  [m2]="Apply migrations (alembic upgrade head)"
  [s1]="Seed data"
)

# Доп. аргументы, которые принимает команда (для --help и подсказки в меню)
declare -A ARGS=(
  [m1]='"<описание миграции>"'
  [m2]=''
  [s1]="--users N --projects N --comments-per-project N --drop"
)

# Описания (необязательные)
declare -A DESCS=(
  [m1]="Создание миграции. Выполняется в контейнере ${DOCKER_BACKEND_CONTAINER}"
  [m2]="Применение миграции. Выполняется в контейнере ${DOCKER_BACKEND_CONTAINER}"
  [s1]="Создание тестовых данных. Выполняется в контейнере ${DOCKER_BACKEND_CONTAINER}"
)


line() {
    cols=$(tput cols)
    for ((i=1; i<=cols; i++)); do echo -en "\u2500"; done
    echo
}

line2() {
    cols=$(tput cols)
    for ((i=1; i<=cols; i++)); do echo -en "-"; done
    echo
}

# Возврат после выполненной команды. В неинтерактивном режиме меню не рисуем,
# а пробрасываем дальше код возврата самой команды.
finish() {
    local status="${1:-0}"

    if [[ "$INTERACTIVE" -eq 0 ]]; then
        return "$status"
    fi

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

usage() {
    cat <<EOF
Usage: $(basename "$0") [command] [args...]

Без аргументов открывает интерактивное меню.

Commands:
EOF

    local key
    for key in "${CHOICES[@]}"; do
        printf "  %-3s %s\n" "$key" "${MENU[$key]}"
        [[ -n "${ARGS[$key]:-}" ]] && printf "      args: %s\n" "${ARGS[$key]}"
        [[ -n "${DESCS[$key]:-}" ]] && printf "      %s\n" "${DESCS[$key]}"
    done

    cat <<EOF

Examples:
  $(basename "$0") s1 --drop
  $(basename "$0") s1 --users 20 --projects 100
  $(basename "$0") m1 "add users table"

Options:
  -h, --help  показать эту справку
EOF
}

# Поддерживается ли такой ключ
is_known() {
    local key
    for key in "${CHOICES[@]}"; do
        [[ "$key" == "$1" ]] && return 0
    done
    return 1
}

# Выполнить команду по ключу. Лишние аргументы уходят в саму команду:
#   ./scripts/run.sh m1 "add users table"
run_choice() {
    local key="$1"
    shift

    # Остаток аргументов ($@) пробрасываем только тем командам,
    # которые их принимают.
    case "$key" in
        r1) run_ruff_check_statistics ;;
        r2) run_ruff_check ;;
        r3) run_ruff_check_fix ;;
        g1) git_push_github ;;
        g2) git_push_gitlab ;;
        g3) git_push_github_gitlab ;;
        m1) make_migrations "$@" ;;
        m2) apply_migrations ;;
        s1) seed_data "$@" ;;
        *)  return 2 ;;
    esac
}

choose_command() {
    line
    local input choice
    local -a parts args
    while true; do
        IFS= read -rp "Введите команду и аргументы (Enter для выхода, ? для справки): " -r input

        if [[ -z "$input" ]]; then
            exit 0
        elif [[ "$input" == "?" ]]; then
            usage
        else
            # Первый токен — команда, остальные — её аргументы.
            read -ra parts <<<"$input"
            choice="${parts[0]}"
            args=("${parts[@]:1}")

            if ! is_known "$choice"; then
                echo -e "${RED}Нет такой команды \"${choice}\", попробуйте ещё раз.${NC}"
            else
                run_choice "$choice" "${args[@]}"
            fi
        fi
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
      if [[ "$i" == "line" ]]; then
          line2
      else
          printf "  ${GREEN}%s${NC} - ${BLUE}%s${NC}\n" "$i" "${MENU[$i]}"
          [[ -n "${DESCS[$i]}" ]] && printf "      %s\n" "${DESCS[$i]}"
      fi
    done

    choose_command

}

case "${1:-}" in
    "")
        draw_menu
        ;;
    -h|--help|help)
        usage
        ;;
    *)
        if ! is_known "$1"; then
            echo -e "${RED}Нет такой команды \"$1\".${NC}" >&2
            echo >&2
            usage >&2
            exit 1
        fi
        INTERACTIVE=0
        run_choice "$@"
        ;;
esac
