#!/bin/sh
set -e

API_URL="http://backend:8090"

until curl -sf "$API_URL/v1/articles/" >/dev/null 2>&1; do
  sleep 2
done

COUNT=$(curl -sf "$API_URL/v1/articles/" | jq 'length')
if [ "$COUNT" -gt 0 ]; then
  exit 0
fi

post() {
  sleep 0.3
  curl -sf -X POST "$API_URL$1" \
    -H "Content-Type: application/json" \
    -d "$2"
}

post_file() {
  sleep 0.3
  curl -sf -X POST "$API_URL$1" \
    -F "title=$2" \
    -F "category=$3" \
    -F "description=$4" \
    -F "file=@$5"
}

post "/v1/users/" '{
  "name": "Алексей",
  "last_name": "Смирнов",
  "patronymic": "Викторович",
  "email": "admin@ecology-corp.ru",
  "phone_number": "+79990000001",
  "password": "AdminPassword123!",
  "position": "Руководитель ИТ-отдела",
  "role": "admin",
  "subdivision": "Департамент цифровизации"
}' >/dev/null

USER2=$(post "/v1/users/" '{
  "name": "Елена",
  "last_name": "Кузнецова",
  "patronymic": "Сергеевна",
  "email": "kuznetsova@ecology-corp.ru",
  "phone_number": "+79990000002",
  "password": "WorkerPassword123!",
  "position": "Ведущий эколог",
  "role": "worker",
  "subdivision": "Отдел экологического контроля"
}')
USER2_ID=$(echo "$USER2" | jq -r '.id')

USER3=$(post "/v1/users/" '{
  "name": "Дмитрий",
  "last_name": "Попов",
  "patronymic": "Андреевич",
  "email": "popov@ecology-corp.ru",
  "phone_number": "+79990000003",
  "password": "WorkerPassword123!",
  "position": "Специалист по кадрам",
  "role": "worker",
  "subdivision": "Отдел кадров и HR"
}')
USER3_ID=$(echo "$USER3" | jq -r '.id')

USER4=$(post "/v1/users/" '{
  "name": "Мария",
  "last_name": "Соколова",
  "patronymic": "Олеговна",
  "email": "sokolova@ecology-corp.ru",
  "phone_number": "+79990000004",
  "password": "WorkerPassword123!",
  "position": "Логист",
  "role": "worker",
  "subdivision": "Управление логистики"
}')
USER4_ID=$(echo "$USER4" | jq -r '.id')

post "/v1/articles/" '{
  "category": "Онбординг",
  "title": "Памятка нового сотрудника АО Экология",
  "content": "В первый рабочий день получите пропуск в каб. 102 и настройте корпоративную почту."
}' >/dev/null

post "/v1/articles/" '{
  "category": "Регламенты",
  "title": "Порядок оформления ежегодного отпуска",
  "content": "Заявление на отпуск подается в отдел кадров не позднее чем за 14 календарных дней до начала отпуска."
}' >/dev/null

post "/v1/articles/" '{
  "category": "ИТ-поддержка",
  "title": "Подключение к корпоративному VPN",
  "content": "Для удаленной работы используйте клиент WireGuard. Конфигурацию можно запросить в ИТ-отделе."
}' >/dev/null

post "/v1/vacations/" "{
  \"user_id\": $USER2_ID,
  \"start_date\": \"2026-12-14\",
  \"end_date\": \"2026-12-28\",
  \"status\": \"approved\"
}" >/dev/null

post "/v1/vacations/" "{
  \"user_id\": $USER3_ID,
  \"start_date\": \"2027-01-11\",
  \"end_date\": \"2027-01-25\",
  \"status\": \"planned\"
}" >/dev/null

post "/v1/vacations/" "{
  \"user_id\": $USER4_ID,
  \"start_date\": \"2027-02-01\",
  \"end_date\": \"2027-02-14\",
  \"status\": \"approved\"
}" >/dev/null

cat << 'EOF' > /tmp/doverennost_template.txt
ДОВЕРЕННОСТЬ
на сопровождение несовершеннолетнего ребенка по территории РФ

г. Ульяновск                                            «___» __________ 2026 г.

Я, гр. ______________________________________________________________________,
паспорт серии ______ № ____________, выдан ___________________________________,
доверяю сопровождать моего несовершеннолетнего ребенка _______________________
в поездках по территории Российской Федерации.
EOF

cat << 'EOF' > /tmp/safety_rules.txt
ИНСТРУКЦИЯ ПО ОХРАНЕ ТРУДА И ТЕХНИКЕ БЕЗОПАСНОСТИ № 14-ОТ
Утверждено приказом генерального директора АО «Экология».

1. Общие требования охраны труда.
2. Требования безопасности перед началом работы.
3. Действия в аварийных ситуациях.
EOF

post_file "/v1/docs/" \
  "Бланк доверенности на сопровождение ребенка" \
  "Шаблоны заявлений" \
  "Типовой бланк доверенности для поездок по территории РФ" \
  "/tmp/doverennost_template.txt;type=text/plain" >/dev/null

post_file "/v1/docs/" \
  "Инструкция по охране труда № 14-ОТ" \
  "Охрана труда" \
  "Обязательный внутренний регламент для всех сотрудников" \
  "/tmp/safety_rules.txt;type=text/plain" >/dev/null

rm -f /tmp/doverennost_template.txt /tmp/safety_rules.txt
