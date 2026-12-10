#!/bin/sh
set -e

API_URL="http://backend:8090/v1"
COOKIE_FILE="/tmp/cookies.txt"

until curl -s -f "${API_URL}/articles/" > /dev/null 2>&1; do
  sleep 2
done

EXISTING_USERS=$(curl -s "${API_URL}/users/" | jq 'length')
if [ "$EXISTING_USERS" -gt 0 ]; then
  exit 0
fi

USER1_ID=$(curl -s -X POST "${API_URL}/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+79991112233",
    "password": "Password123!",
    "name": "Алексей",
    "last_name": "Смирнов",
    "patronymic": "Иванович",
    "subdivision": "IT-отдел",
    "position": "Team Lead",
    "role": "admin",
    "email": "smirnov@company.ru",
    "birth_date": "1992-05-15"
  }' | jq -r '.id // 1')

USER2_ID=$(curl -s -X POST "${API_URL}/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+79994445566",
    "password": "Password123!",
    "name": "Мария",
    "last_name": "Кузнецова",
    "patronymic": "Сергеевна",
    "subdivision": "HR-департамент",
    "position": "HR-менеджер",
    "role": "worker",
    "email": "kuznetsova@company.ru",
    "birth_date": "1995-12-20"
  }' | jq -r '.id // 2')

curl -s -c "$COOKIE_FILE" -X POST "${API_URL}/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+79991112233",
    "password": "Password123!"
  }' > /dev/null

ART1_ID=$(curl -s -b "$COOKIE_FILE" -X POST "${API_URL}/articles/" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Онбординг новых сотрудников",
    "category": "HR и адаптация",
    "content": "# Добро пожаловать!\nВ этой статье описаны первые шаги в компании: получение пропусков, настройка почты и знакомство с командой."
  }' | jq -r '.id // 1')

curl -s -b "$COOKIE_FILE" -X POST "${API_URL}/articles/" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Регламент работы с Git и Docker",
    "category": "Разработка",
    "content": "## Основные правила\n1. Используйте feature-ветки.\n2. Перед пушем запускайте линтеры и тесты."
  }' > /dev/null

echo "Регламент информационной безопасности компании v1.0" > /tmp/security_policy.txt
echo "Шаблон заявления на ежегодный оплачиваемый отпуск" > /tmp/vacation_template.txt

DOC1_ID=$(curl -s -b "$COOKIE_FILE" -X POST "${API_URL}/docs/" \
  -F "title=Политика информационной безопасности" \
  -F "category=Безопасность" \
  -F "description=Обязательный к ознакомлению документ для всех сотрудников" \
  -F "file=@/tmp/security_policy.txt;type=text/plain" | jq -r '.id // 1')

curl -s -b "$COOKIE_FILE" -X POST "${API_URL}/docs/" \
  -F "title=Бланк заявления на отпуск" \
  -F "category=Кадры" \
  -F "description=Актуальный шаблон для оформления отпуска" \
  -F "file=@/tmp/vacation_template.txt;type=text/plain" > /dev/null

curl -s -b "$COOKIE_FILE" -X POST "${API_URL}/vacations/" \
  -H "Content-Type: application/json" \
  -d "{\"user_id\": ${USER1_ID}, \"start_date\": \"2027-07-01\", \"end_date\": \"2027-07-14\", \"status\": \"approved\"}" > /dev/null

curl -s -b "$COOKIE_FILE" -X POST "${API_URL}/vacations/" \
  -H "Content-Type: application/json" \
  -d "{\"user_id\": ${USER2_ID}, \"start_date\": \"2027-08-10\", \"end_date\": \"2027-08-24\", \"status\": \"planned\"}" > /dev/null

curl -s -b "$COOKIE_FILE" -X POST "${API_URL}/favorites/toggle" \
  -H "Content-Type: application/json" \
  -d "{\"target_type\": \"article\", \"target_id\": ${ART1_ID}}" > /dev/null

curl -s -b "$COOKIE_FILE" -X POST "${API_URL}/favorites/toggle" \
  -H "Content-Type: application/json" \
  -d "{\"target_type\": \"document\", \"target_id\": ${DOC1_ID}}" > /dev/null

rm -f "$COOKIE_FILE" /tmp/security_policy.txt /tmp/vacation_template.txt
