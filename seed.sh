#!/bin/sh
set -eu

BASE_URL="${BASE_URL:-http://backend:8090/v1}"
ADMIN_PHONE="79990000001"
ADMIN_PASS="Admin12345"
COOKIE_FILE=$(mktemp)
TMP_DIR=$(mktemp -d)

cleanup() {
  rm -f "$COOKIE_FILE"
  rm -rf "$TMP_DIR"
}
trap cleanup EXIT

echo "seed start"

LOGIN_STATUS=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$BASE_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"phone_number": "'"$ADMIN_PHONE"'", "password": "'"$ADMIN_PASS"'"}')

if [ "$LOGIN_STATUS" = "200" ]; then
  echo "database already seeded"
  echo "admin login: $ADMIN_PHONE"
  echo "admin password: $ADMIN_PASS"
  exit 0
fi

curl -fsS -X POST "$BASE_URL/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Александр",
    "last_name": "Смирнов",
    "patronymic": "Викторович",
    "email": "admin@corp-portal.ru",
    "phone_number": "'"$ADMIN_PHONE"'",
    "password": "'"$ADMIN_PASS"'",
    "position": "Руководитель ИТ-департамента",
    "role": "admin",
    "subdivision": "Разработка",
    "birth_date": "1988-05-14"
  }' > /dev/null
sleep 0.3

curl -fsS -c "$COOKIE_FILE" -X POST "$BASE_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"phone_number": "'"$ADMIN_PHONE"'", "password": "'"$ADMIN_PASS"'"}' > /dev/null
sleep 0.3

BDAY_1="1994-$(date -d "+2 days" +%m-%d)"
BDAY_2="1991-$(date -d "+6 days" +%m-%d)"
BDAY_3="1996-$(date -d "+11 days" +%m-%d)"

create_worker() {
  sleep 0.3
  curl -fsS -b "$COOKIE_FILE" -X POST "$BASE_URL/users/" \
    -H "Content-Type: application/json" \
    -d "$1" | jq -r '.id'
}

U_DEV1=$(create_worker '{
  "name": "Елена", "last_name": "Соколова", "patronymic": "Андреевна",
  "email": "sokolova@corp-portal.ru", "phone_number": "79990000002", "password": "User12345",
  "position": "Senior Backend-разработчик", "role": "worker", "subdivision": "Разработка",
  "birth_date": "'"$BDAY_1"'"
}')

U_DEV2=$(create_worker '{
  "name": "Дмитрий", "last_name": "Козлов", "patronymic": "Сергеевич",
  "email": "kozlov@corp-portal.ru", "phone_number": "79990000003", "password": "User12345",
  "position": "Frontend-разработчик", "role": "worker", "subdivision": "Разработка",
  "birth_date": "1995-09-22"
}')

U_HR1=$(create_worker '{
  "name": "Мария", "last_name": "Волкова", "patronymic": "Игоревна",
  "email": "volkova@corp-portal.ru", "phone_number": "79990000004", "password": "User12345",
  "position": "HR-бизнес-партнёр", "role": "worker", "subdivision": "HR и кадры",
  "birth_date": "'"$BDAY_2"'"
}')

U_HR2=$(create_worker '{
  "name": "Ольга", "last_name": "Морозова", "patronymic": "Павловна",
  "email": "morozova@corp-portal.ru", "phone_number": "79990000005", "password": "User12345",
  "position": "Специалист по подбору персонала", "role": "worker", "subdivision": "HR и кадры",
  "birth_date": "1993-02-18"
}')

U_MKT1=$(create_worker '{
  "name": "Артём", "last_name": "Лебедев", "patronymic": "Николаевич",
  "email": "lebedev@corp-portal.ru", "phone_number": "79990000006", "password": "User12345",
  "position": "Руководитель отдела маркетинга", "role": "worker", "subdivision": "Маркетинг",
  "birth_date": "'"$BDAY_3"'"
}')

U_MKT2=$(create_worker '{
  "name": "Анна", "last_name": "Новикова", "patronymic": "Дмитриевна",
  "email": "novikova@corp-portal.ru", "phone_number": "79990000007", "password": "User12345",
  "position": "Контент-менеджер", "role": "worker", "subdivision": "Маркетинг",
  "birth_date": "1997-11-03"
}')

for i in 1 2 3; do
  sleep 0.3
  case $i in
    1) NAME="Иван"; LAST="Петров"; PAT="Олегович"; MAIL="petrov.new@corp-portal.ru"; PHONE="79990000011"; POS="QA-инженер"; SUB="Разработка" ;;
    2) NAME="Светлана"; LAST="Кузнецова"; PAT="Алексеевна"; MAIL="kuznetsova.new@corp-portal.ru"; PHONE="79990000012"; POS="Бухгалтер"; SUB="Финансы" ;;
    3) NAME="Максим"; LAST="Попов"; PAT="Евгеньевич"; MAIL="popov.new@corp-portal.ru"; PHONE="79990000013"; POS="Системный аналитик"; SUB="Разработка" ;;
  esac

  curl -fsS -X POST "$BASE_URL/users/" \
    -H "Content-Type: application/json" \
    -d '{
      "name": "'"$NAME"'", "last_name": "'"$LAST"'", "patronymic": "'"$PAT"'",
      "email": "'"$MAIL"'", "phone_number": "'"$PHONE"'", "password": "User12345",
      "position": "'"$POS"'", "role": "worker", "subdivision": "'"$SUB"'"
    }' > /dev/null
done

create_article() {
  sleep 0.3
  PAYLOAD=$(jq -n --arg cat "$1" --arg title "$2" --arg content "$3" \
    '{category: $cat, title: $title, content: $content}')
  curl -fsS -b "$COOKIE_FILE" -X POST "$BASE_URL/articles/" \
    -H "Content-Type: application/json" \
    -d "$PAYLOAD" | jq -r '.id'
}

ART_1=$(create_article "Онбординг" "Добро пожаловать в компанию: чек-лист первой недели" "В первый рабочий день получите пропуск на ресепшене, настройте корпоративную почту и подключитесь к рабочим чатам. Встреча с наставником запланирована в календаре.")
ART_2=$(create_article "ИТ и безопасность" "Инструкция по настройке корпоративного VPN" "1. Скачайте клиент WireGuard.\n2. Запросите конфигурационный файл у ИТ-отдела.\n3. Включите двухфакторную аутентификацию в личном кабинете.")
ART_3=$(create_article "HR и льготы" "Как оформить полис ДМС и компенсацию спорта" "Полис ДМС оформляется автоматически после прохождения испытательного срока (3 месяца). Для компенсации фитнеса приложите чек в заявке до 25 числа текущего месяца.")
ART_4=$(create_article "Регламенты" "Правила оформления отпусков и назначения заместителей" "Заявка на ежегодный оплачиваемый отпуск подаётся не позднее чем за 14 календарных дней. Обязательно выберите заместителя из вашего подразделения, у которого нет пересечений по датам.")
ART_5=$(create_article "Офис" "График работы офиса, переговорные и парковка" "Офис открыт с 08:00 до 21:00 по будням. Бронирование переговорных комнат осуществляется через корпоративный календарь минимум за 30 минут до встречи.")
ART_6=$(create_article "Разработка" "Стандарты Code Review и релизный цикл" "Все изменения проходят через Pull Request с обязательным ревью минимум от одного коллеги из команды. Релизы в продакшн проводятся по вторникам и четвергам до 16:00.")

sleep 0.3
curl -fsS -b "$COOKIE_FILE" -X PATCH "$BASE_URL/articles/$ART_1" \
  -H "Content-Type: application/json" \
  -d '{"content": "Обновлено: В первый рабочий день получите пропуск на ресепшене, настройте корпоративную почту, VPN и подключитесь к рабочим чатам. Встреча с наставником запланирована в календаре."}' > /dev/null

upload_doc() {
  sleep 0.3
  FILEPATH="$TMP_DIR/$4"
  printf "%b" "$6" > "$FILEPATH"

  curl -fsS -b "$COOKIE_FILE" -X POST "$BASE_URL/docs/" \
    -F "title=$1" \
    -F "category=$2" \
    -F "description=$3" \
    -F "file=@$FILEPATH;type=$5" | jq -r '.id'
}

DOC_1=$(upload_doc "Правила внутреннего трудового распорядка" "Кадровые документы" "Актуальная редакция ПВТР на текущий год" "pvtr_2026.txt" "text/plain" "ПРАВИЛА ВНУТРЕННЕГО ТРУДОВОГО РАСПОРЯДКА\n1. Общие положения.\n2. Режим рабочего времени: с 10:00 до 19:00.")
DOC_2=$(upload_doc "Шаблон заявления на ежегодный отпуск" "Шаблоны заявлений" "Бланк для заполнения при уходе в оплачиваемый отпуск" "vacation_template.txt" "text/plain" "Генеральному директору ООО Корпоративный Портал\nОт: ____________________\nЗАЯВЛЕНИЕ\nПрошу предоставить ежегодный оплачиваемый отпуск...")
DOC_3=$(upload_doc "Справочник внутренних добавочных номеров" "Справочники" "Таблица экстренных и дежурных контактов офиса" "internal_phones.csv" "text/csv" "Отдел;Контакт;Добавочный\nРесепшн;Дежурный администратор;101\nИТ-поддержка;Хелпдеск;202\nБухгалтерия;Расчётный отдел;303")
DOC_4=$(upload_doc "Регламент информационной безопасности" "Безопасность" "Требования к парольной политике и работе с конфиденциальными данными" "security_policy.txt" "text/plain" "РЕГЛАМЕНТ ИБ\n1. Запрещается передавать учётные данные третьим лицам.\n2. Блокировка экрана при уходе с рабочего места обязательна.")
DOC_5=$(upload_doc "Положение о командировках и суточных" "Финансы" "Лимиты на проживание, билеты и порядок сдачи авансового отчёта" "business_trips.txt" "text/plain" "ПОЛОЖЕНИЕ О КОМАНДИРОВКАХ\nСуточные по РФ составляют 1500 руб./день. Авансовый отчёт сдаётся в течение 3 рабочих дней.")
DOC_6=$(upload_doc "Брендбук и гайдлайн по оформлению презентаций" "Маркетинг" "Фирменные цвета, шрифты и правила использования логотипа" "brandbook_summary.txt" "text/plain" "ФИРМЕННЫЙ СТИЛЬ\nОсновной цвет: #1E40AF\nАкцентный цвет: #10B981\nОсновной шрифт: Inter")

create_vacation() {
  sleep 0.3
  D_START=$(date -d "$3 days" +%Y-%m-%d)
  D_END=$(date -d "$4 days" +%Y-%m-%d)

  curl -fsS -b "$COOKIE_FILE" -X POST "$BASE_URL/vacations/" \
    -H "Content-Type: application/json" \
    -d "{
      \"user_id\": $1,
      \"deputy_user_id\": $2,
      \"start_date\": \"$D_START\",
      \"end_date\": \"$D_END\",
      \"status\": \"$5\"
    }" > /dev/null
}

create_vacation "$U_DEV1" "$U_DEV2" "-2" "+5" "approved"
create_vacation "$U_DEV2" "$U_DEV1" "+15" "+28" "approved"
create_vacation "$U_HR1" "$U_HR2" "+10" "+20" "planned"
create_vacation "$U_HR2" "$U_HR1" "+30" "+40" "approved"
create_vacation "$U_MKT1" "$U_MKT2" "+7" "+14" "planned"
create_vacation "$U_MKT2" "null" "+45" "+52" "rejected"

for aid in "$ART_1" "$ART_2" "$ART_4"; do
  sleep 0.2
  curl -fsS -b "$COOKIE_FILE" -X POST "$BASE_URL/favorites/toggle" \
    -H "Content-Type: application/json" \
    -d "{\"target_type\": \"article\", \"target_id\": $aid}" > /dev/null
done

for did in "$DOC_1" "$DOC_3"; do
  sleep 0.2
  curl -fsS -b "$COOKIE_FILE" -X POST "$BASE_URL/favorites/toggle" \
    -H "Content-Type: application/json" \
    -d "{\"target_type\": \"document\", \"target_id\": $did}" > /dev/null
done

echo "seed complete"
echo "admin login: $ADMIN_PHONE"
echo "admin password: $ADMIN_PASS"
