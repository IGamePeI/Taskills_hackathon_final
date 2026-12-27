#!/bin/sh
set -e

API_URL="http://backend:8090/v1"

until curl -sf "${API_URL}/users/" > /dev/null 2>&1; do
  sleep 1
done

USERS_COUNT=$(curl -sf "${API_URL}/users/" | jq 'length')
if [ "$USERS_COUNT" -gt 0 ]; then
  echo "Database already seeded"
  exit 0
fi

ADMIN_ID=$(curl -sf -X POST "${API_URL}/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Алексей",
    "last_name": "Смирнов",
    "patronymic": "Викторович",
    "email": "admin@corp.ru",
    "phone_number": "+79990000001",
    "password": "AdminPassword123!",
    "role": "admin",
    "position": "Руководитель ИТ",
    "subdivision": "ИТ-отдел",
    "birth_date": "1990-05-15"
  }' | jq -r '.id')
sleep 0.25

USER_ID=$(curl -sf -X POST "${API_URL}/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Мария",
    "last_name": "Соколова",
    "patronymic": "Андреевна",
    "email": "user@corp.ru",
    "phone_number": "+79990000002",
    "password": "UserPassword123!",
    "role": "worker",
    "position": "Разработчик",
    "subdivision": "ИТ-отдел",
    "birth_date": "1995-12-30"
  }' | jq -r '.id')
sleep 0.25

curl -sf -c /tmp/cookies.txt -X POST "${API_URL}/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+79990000001",
    "password": "AdminPassword123!"
  }' > /dev/null
sleep 0.25

ART_ID=$(curl -sf -b /tmp/cookies.txt -X POST "${API_URL}/articles/" \
  -H "Content-Type: application/json" \
  -d '{
    "category": "Онбординг",
    "title": "Добро пожаловать в команду",
    "content": "Базовая информация для новых сотрудников."
  }' | jq -r '.id')
sleep 0.25

echo "Регламент работы компании" > /tmp/doc.txt
DOC_ID=$(curl -sf -b /tmp/cookies.txt -X POST "${API_URL}/docs/" \
  -F "title=Правила внутреннего распорядка" \
  -F "category=Регламенты" \
  -F "description=Основной документ" \
  -F "file=@/tmp/doc.txt;type=text/plain" | jq -r '.id')
sleep 0.25

curl -sf -b /tmp/cookies.txt -X POST "${API_URL}/vacations/" \
  -H "Content-Type: application/json" \
  -d "{
    \"user_id\": ${USER_ID},
    \"start_date\": \"2027-01-15\",
    \"end_date\": \"2027-01-29\",
    \"status\": \"approved\"
  }" > /dev/null
sleep 0.25

curl -sf -b /tmp/cookies.txt -X POST "${API_URL}/favorites/toggle" \
  -H "Content-Type: application/json" \
  -d "{
    \"target_type\": \"article\",
    \"target_id\": ${ART_ID}
  }" > /dev/null

rm -f /tmp/cookies.txt /tmp/doc.txt
echo "Seed completed"
