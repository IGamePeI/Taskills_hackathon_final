#!/bin/sh
set -eu

BASE_URL="${API_URL:-http://backend:8090/v1}"
COOKIE_JAR="/tmp/cookies.txt"
TMP_DIR="/tmp/seed_files"

mkdir -p "$TMP_DIR"
rm -f "$COOKIE_JAR"

ADMIN_PHONE="79990000001"
ADMIN_PASS="AdminPass123!"

# 1. Создание администратора и авторизация
HTTP_CODE=$(curl -s -o /tmp/admin_res.json -w "%{http_code}" -X POST "$BASE_URL/users/" \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"Алексей\",
    \"last_name\": \"Смирнов\",
    \"patronymic\": \"Сергеевич\",
    \"email\": \"admin@company.ru\",
    \"phone_number\": \"$ADMIN_PHONE\",
    \"password\": \"$ADMIN_PASS\",
    \"position\": \"Руководитель портала\",
    \"role\": \"admin\",
    \"subdivision\": \"Администрация\",
    \"birth_date\": \"1988-05-15\"
  }")

if [ "$HTTP_CODE" != "201" ] && [ "$HTTP_CODE" != "403" ] && [ "$HTTP_CODE" != "400" ]; then
  cat /tmp/admin_res.json >&2
  exit 1
fi

sleep 0.5

LOGIN_CODE=$(curl -s -o /tmp/login_res.json -w "%{http_code}" -c "$COOKIE_JAR" -X POST "$BASE_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d "{\"phone_number\": \"$ADMIN_PHONE\", \"password\": \"$ADMIN_PASS\"}")

if [ "$LOGIN_CODE" != "200" ]; then
  cat /tmp/login_res.json >&2
  exit 1
fi

# 2. Создание сотрудников (4 подразделения)
create_user() {
  curl -s -o /dev/null -b "$COOKIE_JAR" -X POST "$BASE_URL/users/" \
    -H "Content-Type: application/json" \
    -d "{
      \"name\": \"$1\",
      \"last_name\": \"$2\",
      \"patronymic\": \"$3\",
      \"email\": \"$4\",
      \"phone_number\": \"$5\",
      \"password\": \"WorkerPass123!\",
      \"position\": \"$6\",
      \"role\": \"worker\",
      \"subdivision\": \"$7\",
      \"birth_date\": \"$8\"
    }"
  sleep 0.25
}

NOW_TS=$(date +%s)
BDAY_1=$(date -d "@$((NOW_TS + 172800))" +"1994-%m-%d" 2>/dev/null || echo "1994-12-30")
BDAY_2=$(date -d "@$((NOW_TS + 604800))" +"1992-%m-%d" 2>/dev/null || echo "1992-01-04")
BDAY_3=$(date -d "@$((NOW_TS + 1036800))" +"1997-%m-%d" 2>/dev/null || echo "1997-01-09")

# Отдел разработки
create_user "Иван" "Петров" "Александрович" "i.petrov@company.ru" "79990000002" "Team Lead" "Отдел разработки" "$BDAY_1"
create_user "Мария" "Соколова" "Дмитриевна" "m.sokolova@company.ru" "79990000003" "Senior Backend-разработчик" "Отдел разработки" "1996-09-12"
create_user "Артём" "Морозов" "Викторович" "a.morozov@company.ru" "79990000004" "Frontend-разработчик" "Отдел разработки" "1995-04-19"
create_user "Ольга" "Новикова" "Андреевна" "o.novikova@company.ru" "79990000005" "QA-инженер" "Отдел разработки" "$BDAY_2"

# Отдел кадров
create_user "Елена" "Кузнецова" "Игоревна" "e.kuznetsova@company.ru" "79990000006" "Руководитель HR" "Отдел кадров" "1991-03-24"
create_user "Дмитрий" "Волков" "Олегович" "d.volkov@company.ru" "79990000007" "Специалист по кадрам" "Отдел кадров" "1993-11-08"

# Отдел маркетинга
create_user "Анна" "Лебедева" "Сергеевна" "a.lebedeva@company.ru" "79990000008" "Маркетолог" "Отдел маркетинга" "$BDAY_3"
create_user "Максим" "Козлов" "Павлович" "m.kozlov@company.ru" "79990000009" "Контент-менеджер" "Отдел маркетинга" "1998-07-02"

# Бухгалтерия
create_user "Татьяна" "Павлова" "Николаевна" "t.pavlova@company.ru" "79990000010" "Главный бухгалтер" "Бухгалтерия" "1985-08-30"
create_user "Наталья" "Семёнова" "Владимировна" "n.semenova@company.ru" "79990000011" "Бухгалтер" "Бухгалтерия" "1990-02-14"

USERS_JSON=$(curl -s -b "$COOKIE_JAR" "$BASE_URL/users/")
get_uid() {
  echo "$USERS_JSON" | jq -r ".[] | select(.last_name==\"$1\") | .id"
}

PETROV_ID=$(get_uid "Петров")
SOKOLOVA_ID=$(get_uid "Соколова")
MOROZOV_ID=$(get_uid "Морозов")
NOVIKOVA_ID=$(get_uid "Новикова")
KUZNETSOVA_ID=$(get_uid "Кузнецова")
VOLKOV_ID=$(get_uid "Волков")
LEBEDEVA_ID=$(get_uid "Лебедева")
KOZLOV_ID=$(get_uid "Козлов")
PAVLOVA_ID=$(get_uid "Павлова")
SEMENOVA_ID=$(get_uid "Семёнова")

# 3. Создание статей базы знаний
EXISTING_ARTICLES=$(curl -s -b "$COOKIE_JAR" "$BASE_URL/articles/" | jq 'length')

create_article() {
  curl -s -b "$COOKIE_JAR" -X POST "$BASE_URL/articles/" \
    -H "Content-Type: application/json" \
    -d "{\"category\": \"$1\", \"title\": \"$2\", \"content\": \"$3\"}" | jq -r '.id'
  sleep 0.25
}

if [ "$EXISTING_ARTICLES" -eq 0 ]; then
  ART1_ID=$(create_article "Онбординг" "Добро пожаловать в компанию: первые шаги" "Базовая инструкция для новых сотрудников: получение пропуска, настройка почты и Slack.")
  curl -s -o /dev/null -b "$COOKIE_JAR" -X PATCH "$BASE_URL/articles/$ART1_ID" \
    -H "Content-Type: application/json" \
    -d '{"content": "Базовая инструкция для новых сотрудников: получение пропуска, настройка корпоративной почты, подключение к VPN и встреча с наставником."}'
  sleep 0.25

  ART2_ID=$(create_article "IT и безопасность" "Регламент информационной безопасности" "Требования к парольной политике, использованию 2FA и работе с конфиденциальными данными.")
  ART3_ID=$(create_article "IT и безопасность" "Настройка корпоративного VPN и доступа к серверам" "Пошаговое руководство по установке WireGuard и получению SSH-ключей для доступа к тестовым стендам.")
  ART4_ID=$(create_article "HR и отпуска" "Правила оформления ежегодного отпуска" "Заявка подаётся за 14 календарных дней до начала отпуска с обязательным выбором заместителя из вашего отдела.")
  ART5_ID=$(create_article "HR и отпуска" "Компенсация ДМС и спортивных абонементов" "Порядок подключения полиса ДМС после испытательного срока и возмещения расходов на фитнес.")
  ART6_ID=$(create_article "Офис и регламенты" "Бронирование переговорных комнат и работа офиса" "Правила пользования переговорными, график работы кухни и порядок заказа канцелярии.")
else
  ART1_ID=$(curl -s -b "$COOKIE_JAR" "$BASE_URL/articles/" | jq -r '.[0].id')
  ART2_ID=$(curl -s -b "$COOKIE_JAR" "$BASE_URL/articles/" | jq -r '.[1].id // empty')
fi

# 4. Загрузка документов в S3 и БД
EXISTING_DOCS=$(curl -s -b "$COOKIE_JAR" "$BASE_URL/docs/" | jq 'length')

if [ "$EXISTING_DOCS" -eq 0 ]; then
  printf "Шаблон заявления на ежегодный оплачиваемый отпуск.\n\nГенеральному директору ООО «Компания»\nОт сотрудника: _______________________\n" > "$TMP_DIR/vacation_template.txt"
  printf "Заявление на отпуск без сохранения заработной платы.\n\nПрошу предоставить отпуск без сохранения ЗП на ___ календарных дней.\n" > "$TMP_DIR/unpaid_leave.txt"
  printf "ID;Показатель;Норма\n1;Рабочий день;09:00 - 18:00\n2;Обеденный перерыв;13:00 - 14:00\n" > "$TMP_DIR/schedule.csv"
  printf "Должность;Оклад_мин;Оклад_макс\nJunior;120000;160000\nMiddle;180000;250000\nSenior;260000;360000\n" > "$TMP_DIR/grades.csv"
  printf "Инструкция по эвакуации и пожарной безопасности в офисе.\n1. Сохраняйте спокойствие.\n2. Следуйте к запасному выходу.\n" > "$TMP_DIR/fire_safety.txt"

  upload_doc() {
    curl -s -b "$COOKIE_JAR" -X POST "$BASE_URL/docs/" \
      -F "title=$1" \
      -F "category=$2" \
      -F "description=$3" \
      -F "file=@$4;type=$5" | jq -r '.id'
    sleep 0.35
  }

  DOC1_ID=$(upload_doc "Шаблон заявления на отпуск" "Кадровые шаблоны" "Бланк на ежегодный оплачиваемый отпуск" "$TMP_DIR/vacation_template.txt" "text/plain")
  DOC2_ID=$(upload_doc "Шаблон заявления на отгул (без ЗП)" "Кадровые шаблоны" "Бланк на отпуск за свой счёт" "$TMP_DIR/unpaid_leave.txt" "text/plain")
  DOC3_ID=$(upload_doc "График работы офиса" "Регламенты" "Внутренний распорядок и часы работы" "$TMP_DIR/schedule.csv" "text/csv")
  DOC4_ID=$(upload_doc "Матрица грейдов разработки" "HR и развитие" "Требования и вилки по грейдам" "$TMP_DIR/grades.csv" "text/csv")
  DOC5_ID=$(upload_doc "Инструкция по пожарной безопасности" "Охрана труда" "Обязательный инструктаж для всех сотрудников" "$TMP_DIR/fire_safety.txt" "text/plain")
else
  DOC1_ID=$(curl -s -b "$COOKIE_JAR" "$BASE_URL/docs/" | jq -r '.[0].id')
  DOC2_ID=$(curl -s -b "$COOKIE_JAR" "$BASE_URL/docs/" | jq -r '.[1].id // empty')
fi

# 5. Создание отпусков (активный сейчас, будущие approved, planned и rejected)
EXISTING_VACS=$(curl -s -b "$COOKIE_JAR" "$BASE_URL/vacations/" | jq 'length')

create_vac() {
  curl -s -o /dev/null -b "$COOKIE_JAR" -X POST "$BASE_URL/vacations/" \
    -H "Content-Type: application/json" \
    -d "{
      \"user_id\": $1,
      \"deputy_user_id\": $2,
      \"start_date\": \"$3\",
      \"end_date\": \"$4\",
      \"status\": \"$5\"
    }"
  sleep 0.25
}

if [ "$EXISTING_VACS" -eq 0 ] && [ -n "$PETROV_ID" ] && [ -n "$SOKOLOVA_ID" ]; then
  TODAY=$(date +"%Y-%m-%d")
  PLUS_5D=$(date -d "@$((NOW_TS + 432000))" +"%Y-%m-%d" 2>/dev/null || echo "2027-01-05")

  # Активный отпуск прямо сейчас (для проверки /vacations/status/{id} -> on_vacation)
  create_vac "$MOROZOV_ID" "$NOVIKOVA_ID" "$TODAY" "$PLUS_5D" "approved"

  # Будущие утверждённые и запланированные отпуска
  create_vac "$PETROV_ID" "$SOKOLOVA_ID" "2027-02-01" "2027-02-14" "approved"
  create_vac "$SOKOLOVA_ID" "$PETROV_ID" "2027-03-10" "2027-03-24" "planned"
  create_vac "$KUZNETSOVA_ID" "$VOLKOV_ID" "2027-04-05" "2027-04-18" "approved"
  create_vac "$LEBEDEVA_ID" "$KOZLOV_ID" "2027-05-12" "2027-05-22" "planned"

  # Отклонённый отпуск
  create_vac "$PAVLOVA_ID" "$SEMENOVA_ID" "2027-06-01" "2027-06-10" "rejected"
fi

# 6. Избранное для администратора
add_fav() {
  if [ -n "${2:-}" ] && [ "$2" != "null" ]; then
    curl -s -o /dev/null -b "$COOKIE_JAR" -X POST "$BASE_URL/favorites/toggle" \
      -H "Content-Type: application/json" \
      -d "{\"target_type\": \"$1\", \"target_id\": $2}"
    sleep 0.2
  fi
}

add_fav "article" "${ART1_ID:-}"
add_fav "article" "${ART2_ID:-}"
add_fav "document" "${DOC1_ID:-}"
add_fav "document" "${DOC2_ID:-}"

rm -rf "$TMP_DIR" "$COOKIE_JAR" /tmp/admin_res.json /tmp/login_res.json

echo "seed complete"
echo "login: $ADMIN_PHONE"
echo "password: $ADMIN_PASS"
