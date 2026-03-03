## Дипломная работа на тему "TB4 Сервис авторизации по номеру телефона". Backend направление.
### Регистрация и авторизация пользователей - неотъемлемая часть проекта, требующего идентификацию пользователя.
### Проект подготовлен для разворачивания через Docker
### Пример API запросов:
1. Запрос кода авторизации по номеру телефона:
`POST http://127.0.0.1:8000/users/auth/request-code/`
```
{
    "phone": "+79998887766"
}
```
ответ:
```
{
    "message": "Код подтверждения отправлен",
    "phone": "+79998887766",
    "code": "9092"
}
```
2. Ввод номера телефона и кода подтверждения для регистрации или авторизации
`POST http://127.0.0.1:8000/users/auth/verify-code/`
```
{
    "phone": "+79998887766",
    "code": "9092"
}
```
ответ (содержит информацию о пользователе и токены для авторизации):
```
{
    "message": "Успешная авторизация",
    "user": {
        "id": 9,
        "phone": "+79062711272",
        "invite_code": "iAEjw7",
        "invited_by": 1,
        "inviter_phone": "+79062711271",
        "invited_users": [
            "+79062711274"
        ],
        "invited_users_count": 1,
        "is_moderator": true,
        "is_staff": true
    },
    "tokens": {
        "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoicmVmcmVzaCIsImV4cCI6MTc3MjY0NzIwMywiaWF0IjoxNzcyNTYwODAzLCJqdGkiOiIwMWIwMzRkYWIxYTg0MGQ5YjgwNDM1ZDljMGI2YmQwYSIsInVzZXJfaWQiOiI5In0.fSisYAwMyiK1EaF8Oql7SlRIznQfbTBtaG_XDvwt1_c",
        "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzcyNTY0NDAzLCJpYXQiOjE3NzI1NjA4MDMsImp0aSI6Ijc4ZTI1OWQxNzNlYzQ5YWJiZjhhMGE5MWM3YWMxMDFkIiwidXNlcl9pZCI6IjkifQ.fUt9aSZ-mxP5YMGdVeakEWACG4KTiYxwLr_8HO3D4v0"
    }
}
```
3. Просмотр информации о себе:
`GET http://127.0.0.1:8000/users/profile/`
пример ответа:
```
{
    "id": 9,
    "phone": "+79062711272",
    "invite_code": "iAEjw7",
    "invited_by": 1,
    "inviter_phone": "+79062711271",
    "invited_users": [
        "+79062711274"
    ],
    "invited_users_count": 1,
    "is_moderator": true,
    "is_staff": true
}
```
4. просмотр всех пользователей (требуются права модератора):
`GET http://127.0.0.1:8000/users/profile/`
ответ:
```
{
    "count": 5,
    "next": "http://127.0.0.1:8000/users/profiles/?page=2",
    "previous": null,
    "results": [
        {
            "id": 12,
            "phone": "+79998887766",
            "invite_code": "sPeZns",
            "invited_by": 1,
            "inviter_phone": "+79062711271",
            "invited_users": [],
            "invited_users_count": 0,
            "is_moderator": true,
            "is_staff": true
        }
    ]
}
```
5. Просмотр информации о другом пользователе (требуются права модератора):
`GET http://127.0.0.1:8000/users/profile/12/`
пример ответа:
```
{
    "id": 12,
    "phone": "+79998887766",
    "invite_code": "sPeZns",
    "invited_by": 1,
    "inviter_phone": "+79062711271",
    "invited_users": [],
    "invited_users_count": 0,
    "is_moderator": true,
    "is_staff": true
}
```
6. Обновление access токена
`POST http://127.0.0.1:8000/users/auth/refresh-token/`
```
{
    "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoicmVmcmVzaCIsImV4cCI6MTc3MjY0MjU5NiwiaWF0IjoxNzcyNTU2MTk2LCJqdGkiOiI4MjBkMGExNjBjMGM0MmZlYTc1ZWZiZGJkNGNjNDg3MSIsInVzZXJfaWQiOiIxMiJ9.yhM5dRqhW8G5FG8v5fmZNjG6UgDGwWBqL857w3xFp68"
}
```
ответ:
```
{
    "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzcyNTY1MTExLCJpYXQiOjE3NzI1NjE1MTEsImp0aSI6ImJlOTc1Y2E2YjM4NzQxOWFiZjIxOTM5YjhmMzg0M2JhIiwidXNlcl9pZCI6IjkifQ.DktrijrWGXducwEWNEdDjmCh8Xz_3YHqPqfcIQGwmgw"
}
```
7. выход из системы:
`POST http://127.0.0.1:8000/users/auth/logout/`
```
{
    "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzcyNTY1MzA3LCJpYXQiOjE3NzI1NjE3MDcsImp0aSI6IjQxYTU2YjE3OWRmNDRmMWM4MjZiNDkwMzYyZWY1OWJmIiwidXNlcl9pZCI6IjkifQ.3E6JsTovs98OcX8MtJmikThi5XO_quVbPavdMp5LAm4"
}
```
ответ:
```
{
    "message": "Успешный выход из системы"
}
```


