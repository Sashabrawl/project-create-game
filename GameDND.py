import random

try:
    import psycopg2
except ImportError:
    psycopg2 = None

# Подключение к PostgreSQL (поменяй пароль на свой)
conn = None
cur = None

if psycopg2:
    try:
        conn = psycopg2.connect(
            dbname="dnd_game",
            user="postgres",
            password="123",
            host="localhost",
            port="5432"
        )
        conn.autocommit = True
        cur = conn.cursor()
    except Exception as e:
        print("Не удалось подключиться к PostgreSQL (игра пойдет без сохранения):", e)
else:
    print("Библиотека psycopg2 не установлена (игра пойдет без сохранения).")

chars = [
    "Вредная девочка",
    "мальчик из леса",
    "биоволк",
    "3 супер качка",
    "Бабушка",
    "петух"
]

steps = [
    "Ты зашел в темный лес и видишь старый мост.",
    "Из кустов вылез гоблин и требует деньги.",
    "На поляне стоит закрытый сундук.",
    "Впереди бурная река, моста нет.",
    "Ты наткнулся на лагерь разбойников.",
    "Вход в пещеру охраняет каменная статуя.",
    "В коридоре на полу ловушки.",
    "Странный торговец предлагает обменять ману на проход.",
    "Перед последней дверью стоит рыцарь.",
    "Финал! В зале проснулся дракон."
]


def get_choice(text, min_v, max_v):
    while True:
        ans = input(text).strip()
        if ans.isdigit():
            num = int(ans)
            if min_v <= num <= max_v:
                return num
        print(f"Неверный ввод, напиши цифру от {min_v} до {max_v}")


def kubik(luck):
    drop = random.randint(1, 21)
    mod = luck // 3
    res = drop + mod
    if res > 21:
        res = 21
    if res < 1:
        res = 1

    if res <= 2:
        status = "эпик фейл"
    elif res <= 5:
        status = "фейл"
    elif res <= 16:
        status = "попал"
    elif res <= 19:
        status = "крит (удача)"
    else:
        status = "эпик крит"
    return drop, mod, res, status


def save_achivka(p_id, title):
    if cur and p_id:
        try:
            cur.execute("SELECT id FROM achievements WHERE title = %s", (title,))
            row = cur.fetchone()
            if row:
                cur.execute(
                    "INSERT INTO player_achievements (player_id, achievement_id) VALUES (%s, %s) ON CONFLICT DO NOTHING",
                    (p_id, row[0])
                )
        except Exception:
            pass


def update_db_inventory(p_id, item_name, qty):
    if cur and p_id:
        try:
            cur.execute("SELECT id FROM items WHERE name = %s", (item_name,))
            row = cur.fetchone()
            if row:
                cur.execute(
                    "UPDATE inventory SET quantity = %s WHERE player_id = %s AND item_id = %s",
                    (qty, p_id, row[0])
                )
        except Exception:
            pass


def main():
    print("--- Игра DND ---")
    name = input("Введи свое имя: ").strip()
    if not name:
        name = "Игрок"

    print("\nВыбери персонажа:")
    for i in range(len(chars)):
        print(f"{i + 1}. {chars[i]}")

    c_num = get_choice("Номер персонажа: ", 1, len(chars))
    hero = chars[c_num - 1]
    print("Твой персонаж:", hero)

    print("\nУ тебя есть 10 очков, распредели их на ХП, МП и удачу.")
    points = 10
    hp_p = get_choice(f"Сколько в ХП (осталось {points}): ", 0, points)
    points -= hp_p
    mp_p = get_choice(f"Сколько в МП (осталось {points}): ", 0, points)
    points -= mp_p
    luck = points
    print("В удачу ушло:", luck)

    hp = 50 + hp_p * 10
    mp = 20 + mp_p * 5

    inv = {
        "Зелье ХП (+15)": 2,
        "Зелье МП (+15)": 1,
        "Пирожок (+25 ХП)": 1
    }
    achivki = []

    player_id = None
    if cur:
        try:
            cur.execute("SELECT id FROM character_classes WHERE name = %s", (hero,))
            row = cur.fetchone()
            class_id = row[0] if row else 1
            cur.execute(
                "INSERT INTO players (player_name, class_id, hp, mp, luck) VALUES (%s, %s, %s, %s, %s) RETURNING id",
                (name, class_id, hp, mp, luck)
            )
            player_id = cur.fetchone()[0]

            for item_name, qty in inv.items():
                cur.execute("SELECT id FROM items WHERE name = %s", (item_name,))
                item_row = cur.fetchone()
                if item_row:
                    cur.execute(
                        "INSERT INTO inventory (player_id, item_id, quantity) VALUES (%s, %s, %s)",
                        (player_id, item_row[0], qty)
                    )
        except Exception as e:
            print("Ошибка записи в БД (проверь, выполнен ли init_db.sql):", e)
            player_id = None

    next_bonus = 0

    for i in range(10):
        if hp <= 0:
            print("\nХП кончилось, ты проиграл.")
            break

        print(f"\nШаг {i + 1}: {steps[i]}")
        if next_bonus > 0:
            print("Ты на кураже после прошлого хода! (+2 к удаче на этот шаг)")
        elif next_bonus < 0:
            print("Ты еще не отошел от прошлой неудачи... (-2 к удаче на этот шаг)")

        print(f"ХП: {hp} | МП: {mp} | Удача: {luck}")

        while True:
            print("1. Действовать")
            print("2. Магия (-5 МП, +3 к удаче на ход)")
            print("3. Инвентарь")
            act = get_choice("Твой выбор: ", 1, 3)

            if act == 3:
                items = [k for k, v in inv.items() if v > 0]
                if len(items) == 0:
                    print("В инвентаре пусто.")
                    continue
                for j in range(len(items)):
                    print(f"{j + 1}. {items[j]} (осталось {inv[items[j]]})")
                print(f"{len(items) + 1}. Назад")
                it_c = get_choice("Что берешь: ", 1, len(items) + 1)
                if it_c <= len(items):
                    chosen = items[it_c - 1]
                    inv[chosen] -= 1
                    update_db_inventory(player_id, chosen, inv[chosen])
                    if "ХП" in chosen:
                        hp += 25 if "Пирожок" in chosen else 15
                    else:
                        mp += 15
                    print(f"Использовано: {chosen}")
                    if "Запасливый" not in achivki:
                        achivki.append("Запасливый")
                        save_achivka(player_id, "Запасливый")
                        print("Получена ачивка: Запасливый!")
                continue

            temp_luck = max(0, luck + next_bonus)
            if act == 2:
                if mp >= 5:
                    mp -= 5
                    temp_luck += 3
                else:
                    print("Маны не хватает, бьешь обычно.")
            break

        drop, mod, total, out = kubik(temp_luck)
        print(f"Выпало {drop} + мод {mod} = {total} -> {out}")

        next_bonus = 0
        if out == "эпик фейл":
            hp -= 20
            mp = max(0, mp - 5)
            next_bonus = -2
            print("Жесткая неудача! -20 ХП и -5 МП")
            if "Невезучий" not in achivki:
                achivki.append("Невезучий")
                save_achivka(player_id, "Невезучий")
                print("Получена ачивка: Невезучий!")
        elif out == "фейл":
            hp -= 10
            print("Не получилось, -10 ХП")
        elif out == "попал":
            print("Нормально, идем дальше.")
        elif out == "крит (удача)":
            mp += 5
            print("Повезло! +5 МП")
        elif out == "эпик крит":
            hp += 10
            mp += 10
            next_bonus = 2
            print("Отличный бросок! +10 ХП и +10 МП")
            if "Везунчик" not in achivki:
                achivki.append("Везунчик")
                save_achivka(player_id, "Везунчик")
                print("Получена ачивка: Везунчик!")

        if cur and player_id:
            try:
                cur.execute(
                    "INSERT INTO game_logs (player_id, step_number, roll_value, modifier, outcome) VALUES (%s, %s, %s, %s, %s)",
                    (player_id, i + 1, drop, mod, out)
                )
                cur.execute(
                    "UPDATE players SET hp = %s, mp = %s, current_step = %s WHERE id = %s",
                    (max(0, hp), mp, i + 1, player_id)
                )
            except Exception:
                pass

    print("\n--- Итоги игры ---")
    if hp > 0:
        print(f"{name} ({hero}) прошел миссию!")
        if "Выживший" not in achivki:
            achivki.append("Выживший")
            save_achivka(player_id, "Выживший")
    else:
        print(f"{name} ({hero}) не дошел до конца.")

    print(f"Конечные статы: ХП={max(0, hp)}, МП={mp}")
    print("Ачивки:", ", ".join(achivki) if achivki else "нет")

    if conn:
        conn.close()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nИгра прервана пользователем.")
