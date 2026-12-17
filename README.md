# Проект DND

Консольная текстовая игра на Python с сохранением прогресса в PostgreSQL.

## 1. Функциональные требования
- Игра работает в консоли в текстовом формате.
- Все варианты ответа выбираются вводом цифры. При неверном вводе выводится ошибка и запрос повторяется.
- Реализована одна сюжетная миссия с развитием. Длительность: 10 шагов.
- Игрок выбирает персонажа из списка:
  - Вредная девочка;
  - мальчик из леса;
  - биоволк;
  - 3 супер качка;
  - Бабушка;
  - петух.
- У персонажа есть характеристики: ХП, МП, удача. Игрок сам распределяет между ними пул в 10 очков.
- В игре используется кубик на 21 грань (значения 1–21).
- Модификатор к броску вычисляется автоматически.
- Результат броска определяет исход действия:
  - 1–2: эпик фейл;
  - 3–5: фейл;
  - 6–16: попал;
  - 17–19: крит (удача);
  - 20–21: эпик крит.
- Исход влияет на ХП и МП персонажа и на следующий шаг сюжета.
- За достижения в игре игрок получает ачивку (список ачивок задаётся в сюжете).
- Прогресс и данные персонажа сохраняются в PostgreSQL.
- После 10-го шага выводится финал, итог и полученные ачивки.

## 2. Нефункциональные требования
- Язык: Python (консоль).
- База данных: PostgreSQL.

## 3. User Story
1. Я как игрок хочу получать ачивки.
2. Я как игрок хочу выбрать персонажа из представленных.
3. Я как игрок хочу распределить 10 очков на статы (ХП, МП, удача).
4. Я как игрок хочу делать выбор действия.
5. Я как игрок хочу использовать предметы из инвентаря.

## 4. ER-диаграмма
```mermaid
erDiagram
    character_classes ||--o{ players : "класс"
    players ||--o{ inventory : "инвентарь"
    items ||--o{ inventory : "предмет"
    players ||--o{ player_achievements : "получил"
    achievements ||--o{ player_achievements : "ачивка"
    players ||--o{ game_logs : "ходы"

    character_classes {
        int id PK
        varchar name
    }
    players {
        int id PK
        varchar player_name
        int class_id FK
        int hp
        int mp
        int luck
        int current_step
    }
    items {
        int id PK
        varchar name
        varchar effect_type
        int effect_value
    }
    inventory {
        int id PK
        int player_id FK
        int item_id FK
        int quantity
    }
    achievements {
        int id PK
        varchar title
    }
    player_achievements {
        int id PK
        int player_id FK
        int achievement_id FK
    }
    game_logs {
        int id PK
        int player_id FK
        int step_number
        int roll_value
        int modifier
        varchar outcome
    }
```

## Запуск
1. Установить библиотеку: `pip install psycopg2-binary`
2. Создать БД `dnd_game` в PostgreSQL и выполнить `init_db.sql`.
3. В файле `game.py` указать свой пароль от PostgreSQL и запустить: `python game.py`
