#!/bin/sh
set -e

API="http://backend:8090/v1"
ADMIN_PHONE="79990000001"
ADMIN_PASS="AdminPass123!"
COOKIE_JAR="/tmp/cookies.txt"

echo "seed start"

curl -s -o /dev/null -X POST "$API/users/" \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"Александр\",
    \"last_name\": \"Смирнов\",
    \"patronymic\": \"Сергеевич\",
    \"email\": \"a.smirnov@example.com\",
    \"phone_number\": \"$ADMIN_PHONE\",
    \"password\": \"$ADMIN_PASS\",
    \"position\": \"Руководитель портала\",
    \"subdivision\": \"Администрация\",
    \"birth_date\": \"1988-05-14\"
  }"

curl -s -o /dev/null -c "$COOKIE_JAR" -X POST "$API/auth/login" \
  -H "Content-Type: application/json" \
  -d "{\"phone_number\": \"$ADMIN_PHONE\", \"password\": \"$ADMIN_PASS\"}"

create_user() {
  curl -s -b "$COOKIE_JAR" -X POST "$API/users/" \
    -H "Content-Type: application/json" \
    -d "$1" | jq -r '.id'
}

U2=$(create_user '{"name":"Елена","last_name":"Кузнецова","patronymic":"Андреевна","email":"e.kuznetsova@example.com","phone_number":"79990000002","password":"UserPass123!","position":"HR-директор","role":"worker","permissions":["users:manage","vacations:manage","vacations:export"],"subdivision":"Отдел кадров","birth_date":"1990-08-22"}')
U3=$(create_user '{"name":"Дмитрий","last_name":"Попов","patronymic":"Игоревич","email":"d.popov@example.com","phone_number":"79990000003","password":"UserPass123!","position":"Специалист по кадрам","role":"worker","permissions":["vacations:manage"],"subdivision":"Отдел кадров","birth_date":"1994-11-03"}')
U4=$(create_user '{"name":"Ольга","last_name":"Васильева","patronymic":"Николаевна","email":"o.vasilieva@example.com","phone_number":"79990000004","password":"UserPass123!","position":"Ведущий документовед","role":"worker","permissions":["docs:create","docs:update","docs:delete"],"subdivision":"Канцелярия","birth_date":"1987-02-19"}')
U5=$(create_user '{"name":"Максим","last_name":"Соколов","patronymic":"Викторович","email":"m.sokolov@example.com","phone_number":"79990000005","password":"UserPass123!","position":"Старший разработчик","role":"worker","permissions":["articles:delete","articles:restore"],"subdivision":"ИТ-отдел","birth_date":"1992-07-11"}')

sleep 1

U6=$(create_user '{"name":"Анна","last_name":"Морозова","patronymic":"Дмитриевна","email":"a.morozova@example.com","phone_number":"79990000006","password":"UserPass123!","position":"Системный аналитик","role":"worker","permissions":[],"subdivision":"ИТ-отдел","birth_date":"1995-03-28"}')
U7=$(create_user '{"name":"Игорь","last_name":"Новиков","patronymic":"Олегович","email":"i.novikov@example.com","phone_number":"79990000007","password":"UserPass123!","position":"DevOps-инженер","role":"worker","permissions":[],"subdivision":"ИТ-отдел","birth_date":"1991-12-05"}')
U8=$(create_user '{"name":"Наталья","last_name":"Федорова","patronymic":"Павловна","email":"n.fedorova@example.com","phone_number":"79990000008","password":"UserPass123!","position":"Главный бухгалтер","role":"worker","permissions":["docs:create","docs:update"],"subdivision":"Бухгалтерия","birth_date":"1985-09-17"}')
U9=$(create_user '{"name":"Сергей","last_name":"Волков","patronymic":"Алексеевич","email":"s.volkov@example.com","phone_number":"79990000009","password":"UserPass123!","position":"Бухгалтер","role":"worker","permissions":[],"subdivision":"Бухгалтерия","birth_date":"1993-04-09"}')

sleep 1

U10=$(create_user '{"name":"Татьяна","last_name":"Лебедева","patronymic":"Юрьевна","email":"t.lebedeva@example.com","phone_number":"79990000010","password":"UserPass123!","position":"Менеджер по продажам","role":"worker","permissions":[],"subdivision":"Отдел продаж","birth_date":"1996-06-30"}')
U11=$(create_user '{"name":"Павел","last_name":"Козлов","patronymic":"Евгеньевич","email":"p.kozlov@example.com","phone_number":"79990000011","password":"UserPass123!","position":"Руководитель продаж","role":"worker","permissions":["vacations:export"],"subdivision":"Отдел продаж","birth_date":"1989-01-12"}')
U12=$(create_user '{"name":"Мария","last_name":"Егорова","patronymic":"Сергеевна","email":"m.egorova@example.com","phone_number":"79990000012","password":"UserPass123!","position":"Юрист","role":"worker","permissions":["docs:create"],"subdivision":"Юридический отдел","birth_date":"1991-10-25"}')

sleep 1

curl -s -o /dev/null -X POST "$API/users/" -H "Content-Type: application/json" -d '{"name":"Кирилл","last_name":"Зайцев","patronymic":"Романович","email":"k.zaytsev@example.com","phone_number":"79990000013","password":"UserPass123!","position":"Стажер-разработчик","subdivision":"ИТ-отдел","birth_date":"2001-05-04"}'
curl -s -o /dev/null -X POST "$API/users/" -H "Content-Type: application/json" -d '{"name":"Виктория","last_name":"Павлова","patronymic":"Ивановна","email":"v.pavlova@example.com","phone_number":"79990000014","password":"UserPass123!","position":"Маркетолог","subdivision":"Отдел продаж","birth_date":"1998-08-15"}'

create_article() {
  curl -s -b "$COOKIE_JAR" -X POST "$API/articles/" \
    -H "Content-Type: application/json" \
    -d "$1" | jq -r '.id'
}

A1=$(create_article '{"category":"Онбординг","title":"Добро пожаловать в компанию","content":"В этой статье собраны первые шаги для нового сотрудника: получение пропусков, настройка корпоративной почты, знакомство с командой и график адаптации на испытательный срок."}')
A2=$(create_article '{"category":"ИТ и доступ","title":"Настройка VPN и рабочих сервисов","content":"Для подключения к внутреннему контуру используйте корпоративный клиент WireGuard. Конфигурационный файл запрашивается через заявку в ИТ-отдел."}')
A3=$(create_article '{"category":"Кадры","title":"Правила оформления отпусков и отгулов","content":"Заявка на ежегодный оплачиваемый отпуск подается не позднее чем за 14 календарных дней. Перед отправкой обязательно согласуйте заместителя из своего подразделения."}')
A4=$(create_article '{"category":"Безопасность","title":"Политика информационной безопасности","content":"Запрещается передавать пароли третьим лицам, использовать личные облачные хранилища для рабочих документов и подключать неизвестные USB-носители."}')

sleep 1

A5=$(create_article '{"category":"Финансы","title":"Компенсация командировочных расходов","content":"Для возмещения расходов на проезд и проживание предоставьте оригиналы чеков и посадочных талонов в бухгалтерию в течение 3 рабочих дней после возвращения."}')
A6=$(create_article '{"category":"Офис","title":"Регламент бронирования переговорных комнат","content":"Бронирование осуществляется в корпоративном календаре. Если встреча отменяется, пожалуйста, освободите слот минимум за 30 минут до начала."}')

curl -s -o /dev/null -b "$COOKIE_JAR" -X PATCH "$API/articles/$A3" \
  -H "Content-Type: application/json" \
  -d '{"content":"Заявка на ежегодный оплачиваемый отпуск подается не позднее чем за 14 календарных дней. Перед отправкой обязательно выберите заместителя из своего подразделения в графике отпусков."}'

printf "Правила внутреннего трудового распорядка организации.\nРабочий день с 09:00 до 18:00, перерыв на обед 1 час." > /tmp/doc1.txt
printf "Инструкция по охране труда и технике безопасности на рабочем месте.\nОбязательна к ознакомлению всем сотрудникам." > /tmp/doc2.txt
printf "Шаблон заявления на предоставление ежегодного оплачиваемого отпуска.\nЗаполняется в электронном виде." > /tmp/doc3.txt
printf "Положение о премировании и материальном стимулировании работников компании." > /tmp/doc4.txt
printf "Регламент работы с персональными данными клиентов и сотрудников (152-ФЗ)." > /tmp/doc5.txt
printf "График дежурств службы технической поддержки на текущий квартал." > /tmp/doc6.txt

upload_doc() {
  curl -s -b "$COOKIE_JAR" -X POST "$API/docs/" \
    -F "title=$1" \
    -F "category=$2" \
    -F "description=$3" \
    -F "file=@$4;type=text/plain" | jq -r '.id'
}

D1=$(upload_doc "Правила трудового распорядка" "Регламенты" "Базовый регламент рабочего времени и дисциплины" "/tmp/doc1.txt")
D2=$(upload_doc "Инструкция по охране труда" "Безопасность" "Обязательный инструктаж для всех подразделений" "/tmp/doc2.txt")
D3=$(upload_doc "Шаблон заявления на отпуск" "Кадры" "Актуальный бланк для оформления отпуска" "/tmp/doc3.txt")
D4=$(upload_doc "Положение о премировании" "Финансы" "Порядок начисления квартальных и годовых премий" "/tmp/doc4.txt")

sleep 1

D5=$(upload_doc "Политика обработки ПДн" "Юридические" "Требования по защите персональных данных" "/tmp/doc5.txt")
D6=$(upload_doc "График дежурств ИТ-поддержки" "ИТ" "Контакты дежурных инженеров в нерабочее время" "/tmp/doc6.txt")

create_vacation() {
  curl -s -o /dev/null -b "$COOKIE_JAR" -X POST "$API/vacations/" \
    -H "Content-Type: application/json" \
    -d "$1"
}

create_vacation "{\"user_id\":$U5,\"deputy_user_id\":$U6,\"start_date\":\"2027-01-11\",\"end_date\":\"2027-01-24\",\"status\":\"approved\"}"
create_vacation "{\"user_id\":$U6,\"deputy_user_id\":$U7,\"start_date\":\"2027-02-01\",\"end_date\":\"2027-02-14\",\"status\":\"approved\"}"
create_vacation "{\"user_id\":$U7,\"deputy_user_id\":$U5,\"start_date\":\"2027-03-10\",\"end_date\":\"2027-03-23\",\"status\":\"planned\"}"
create_vacation "{\"user_id\":$U2,\"deputy_user_id\":$U3,\"start_date\":\"2027-01-18\",\"end_date\":\"2027-01-31\",\"status\":\"approved\"}"

sleep 1

create_vacation "{\"user_id\":$U3,\"deputy_user_id\":$U2,\"start_date\":\"2027-02-15\",\"end_date\":\"2027-02-28\",\"status\":\"planned\"}"
create_vacation "{\"user_id\":$U8,\"deputy_user_id\":$U9,\"start_date\":\"2027-04-05\",\"end_date\":\"2027-04-18\",\"status\":\"approved\"}"
create_vacation "{\"user_id\":$U9,\"deputy_user_id\":$U8,\"start_date\":\"2027-05-10\",\"end_date\":\"2027-05-23\",\"status\":\"planned\"}"
create_vacation "{\"user_id\":$U10,\"deputy_user_id\":$U11,\"start_date\":\"2027-03-01\",\"end_date\":\"2027-03-14\",\"status\":\"approved\"}"

sleep 1

create_vacation "{\"user_id\":$U11,\"deputy_user_id\":$U10,\"start_date\":\"2027-06-01\",\"end_date\":\"2027-06-14\",\"status\":\"planned\"}"
create_vacation "{\"user_id\":$U4,\"start_date\":\"2027-04-12\",\"end_date\":\"2027-04-25\",\"status\":\"approved\"}"
create_vacation "{\"user_id\":$U12,\"start_date\":\"2027-05-17\",\"end_date\":\"2027-05-30\",\"status\":\"planned\"}"

curl -s -o /dev/null -b "$COOKIE_JAR" -X POST "$API/favorites/toggle" -H "Content-Type: application/json" -d "{\"target_type\":\"article\",\"target_id\":$A1}"
curl -s -o /dev/null -b "$COOKIE_JAR" -X POST "$API/favorites/toggle" -H "Content-Type: application/json" -d "{\"target_type\":\"article\",\"target_id\":$A3}"
curl -s -o /dev/null -b "$COOKIE_JAR" -X POST "$API/favorites/toggle" -H "Content-Type: application/json" -d "{\"target_type\":\"document\",\"target_id\":$D1}"
curl -s -o /dev/null -b "$COOKIE_JAR" -X POST "$API/favorites/toggle" -H "Content-Type: application/json" -d "{\"target_type\":\"document\",\"target_id\":$D3}"

rm -f "$COOKIE_JAR" /tmp/doc1.txt /tmp/doc2.txt /tmp/doc3.txt /tmp/doc4.txt /tmp/doc5.txt /tmp/doc6.txt

echo "seed compleate"
echo "admin login: $ADMIN_PHONE"
echo "admin password: $ADMIN_PASS"
