"""«Герои» — базовый каркас цифровой настольной игры на Streamlit.

Прототип без базы данных: комнаты живут в памяти процесса сервера,
а состояние текущего игрока — в st.session_state.
"""

import random
import string

import streamlit as st

st.set_page_config(page_title="Герои — прототип", page_icon="🛡️", layout="wide")


@st.cache_resource
def get_rooms():
    """Общее хранилище комнат для всех сессий (живет, пока работает сервер)."""
    return {}


# Комнаты хранятся в памяти процесса. При перезапуске сервера они исчезают.
ROOMS = get_rooms()

FACTIONS = {
    "Люди": {
        "bonus": "+1 золота при добыче ресурсов",
        "gold": 1,
        "wood": 0,
        "iron": 0,
        "attack": 0,
    },
    "Нежить": {
        "bonus": "+1 к силе атаки",
        "gold": 0,
        "wood": 0,
        "iron": 0,
        "attack": 1,
    },
    "Эльфы": {
        "bonus": "+1 дерева при добыче ресурсов",
        "gold": 0,
        "wood": 1,
        "iron": 0,
        "attack": 0,
    },
    "Орки": {
        "bonus": "+1 железа при добыче ресурсов",
        "gold": 0,
        "wood": 0,
        "iron": 1,
        "attack": 0,
    },
}

MONSTER_POWER = 3

MAP_SIZE = 3
TERRAIN_ICONS = {
    "Лес": "🌲",
    "Горы": "⛰️",
    "Поле": "🌾",
    "Деревня": "🏠",
    "Пещера": "🕳️",
}
MONSTER_TYPES = [("Гоблин", 1), ("Скелет", 2), ("Волк", 3)]
TREASURE_GOLD = 5


def new_player(name, faction, is_host=False):
    """Создает чистый планшет игрока."""
    return {
        "name": name,
        "faction": faction,
        "gold": 5,
        "wood": 5,
        "iron": 5,
        "buildings": 0,
        "army": 0,
        "kills": 0,
        "blocked": False,
        "is_host": is_host,
    }


def create_map():
    """Создает карту 3x3: случайная местность, 3 монстра и 1 сокровище."""
    coords = [(x, y) for y in range(MAP_SIZE) for x in range(MAP_SIZE)]
    free_cells = [coord for coord in coords if coord != (1, 1)]
    random.shuffle(free_cells)

    monster_cells = dict(zip(free_cells[:3], random.sample(MONSTER_TYPES, 3)))
    treasure_cell = free_cells[3]

    cells = {}
    for coord in coords:
        terrain = "Поле" if coord == (1, 1) else random.choice(list(TERRAIN_ICONS))
        cells[coord] = {"terrain": terrain, "monster": None, "treasure": 0}

    for coord, (name, power) in monster_cells.items():
        cells[coord]["monster"] = {"name": name, "power": power}
    cells[treasure_cell]["treasure"] = TREASURE_GOLD
    return cells


def ensure_room_map(room):
    """Добавляет карту и позиции игроков в комнату, созданную старой версией."""
    if "map" not in room:
        room["map"] = create_map()
    room.setdefault("player_positions", {})
    for player_name in room["players"]:
        room["player_positions"].setdefault(player_name, (1, 1))


def neighbors(coord):
    """Возвращает соседние клетки по вертикали и горизонтали."""
    x, y = coord
    result = []
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        nx, ny = x + dx, y + dy
        if 0 <= nx < MAP_SIZE and 0 <= ny < MAP_SIZE:
            result.append((nx, ny))
    return result


def player_attack(player):
    """Сила атаки: базовая 1 + войска + бонус фракции."""
    return 1 + player["army"] + FACTIONS[player["faction"]]["attack"]


def generate_room_code():
    """Генерирует уникальный четырехсимвольный код комнаты."""
    alphabet = string.ascii_uppercase + string.digits
    while True:
        code = "".join(random.choice(alphabet) for _ in range(4))
        if code not in ROOMS:
            return code


def reset_session():
    """Забывает комнату и игрока в текущей сессии."""
    for key in ("room_code", "player_name"):
        st.session_state.pop(key, None)


def finish(new_flash=None):
    """Сохраняет сообщение и перерисовывает страницу."""
    if new_flash:
        st.session_state["flash"] = new_flash
    st.rerun()


def mine(player):
    """Добыча ресурсов: +2 золота, +1 дерево, +1 железо и фракционные бонусы."""
    faction = FACTIONS[player["faction"]]
    gold = 2 + faction["gold"] + player["buildings"]
    wood = 1 + faction["wood"]
    iron = 1 + faction["iron"]
    player["gold"] += gold
    player["wood"] += wood
    player["iron"] += iron
    return f"Добыча: +{gold} золота, +{wood} дерева, +{iron} железа."


def build(player):
    """Постройка здания: стоит 3 дерева и 2 железа, дает +1 золота при добыче."""
    if player["wood"] < 3 or player["iron"] < 2:
        return "Не хватает ресурсов: нужно 3 дерева и 2 железа."
    player["wood"] -= 3
    player["iron"] -= 2
    player["buildings"] += 1
    return "Построено здание. Теперь добыча приносит +1 золота."


def hire(player):
    """Наем войск: стоит 2 золота и 1 железо, дает +1 войско и +1 к атаке."""
    if player["gold"] < 2 or player["iron"] < 1:
        return "Не хватает ресурсов: нужно 2 золота и 1 железо."
    player["gold"] -= 2
    player["iron"] -= 1
    player["army"] += 1
    return "Нанято войско. Сила атаки выросла на 1."


def attack_monster(player):
    """Атака монстра: сила атаки игрока против силы монстра."""
    if player["army"] < 1:
        return "Нужно хотя бы 1 войско. Сначала наймите войска."
    power = player_attack(player)
    player["army"] -= 1
    if power >= MONSTER_POWER:
        player["gold"] += 3
        player["kills"] += 1
        return "Победа над монстром! +3 золота, +1 трофей, потеряно 1 войско."
    return "Монстр оказался сильнее. Потеряно 1 войско."


ACTIONS = {
    "Добыть ресурсы": mine,
    "Построить здание": build,
    "Нанять войска": hire,
    "Атаковать монстра": attack_monster,
}


def map_cell_label(cell):
    """Короткая подпись клетки для кнопки перемещения."""
    lines = [f"{TERRAIN_ICONS[cell['terrain']]} {cell['terrain']}"]
    if cell["monster"]:
        monster = cell["monster"]
        lines.append(f"👹 {monster['name']} ({monster['power']})")
    if cell["treasure"]:
        lines.append(f"💰 +{cell['treasure']} золота")
    return "\n".join(lines)


def move_player(room, player, coord):
    """Перемещает игрока, собирает сокровище или запускает встречу с монстром."""
    if player.get("blocked"):
        return

    cell = room["map"][coord]
    if cell["monster"]:
        player["blocked"] = True
        st.rerun()
        return

    room["player_positions"][player["name"]] = coord
    message = f"Вы переместились: {cell['terrain']}."
    if cell["treasure"]:
        gold = cell["treasure"]
        player["gold"] += gold
        cell["treasure"] = 0
        message += f" Найдено сокровище: +{gold} золота."
    finish(message)


def show_map(room, player):
    """Карта игрока с туманом войны и кнопками перемещения."""
    st.write("## Карта")
    st.write("Видна текущая клетка и соседи. Остальные клетки скрыты туманом войны.")

    position = room["player_positions"][player["name"]]
    st.write(f"Ваша позиция: **({position[0]}, {position[1]})**")

    if player.get("blocked"):
        st.warning("Вы встретили монстра! Бой будет добавлен позже.")

    adjacent = set(neighbors(position))
    blocked = player.get("blocked", False)
    room_code = st.session_state.get("room_code", "")

    for y in range(MAP_SIZE):
        columns = st.columns(MAP_SIZE)
        for x in range(MAP_SIZE):
            coord = (x, y)
            cell = room["map"][coord]
            if coord == position:
                label = "🧙 Вы здесь"
                disabled = True
            elif coord not in adjacent:
                label = "?"
                disabled = True
            else:
                label = map_cell_label(cell)
                disabled = blocked

            clicked = columns[x].button(
                label,
                key=f"map_{room_code}_{player['name']}_{x}_{y}",
                disabled=disabled,
                use_container_width=True,
            )
            if clicked:
                move_player(room, player, coord)


def show_full_map(room, title="Карта ведущего"):
    """Полная карта без тумана войны: клетки, монстры и все игроки."""
    st.write(f"### {title}")
    st.write("Видны все клетки, монстры и позиции игроков.")

    positions = room["player_positions"]
    for y in range(MAP_SIZE):
        columns = st.columns(MAP_SIZE)
        for x in range(MAP_SIZE):
            coord = (x, y)
            cell = room["map"][coord]
            with columns[x]:
                st.write(f"**{TERRAIN_ICONS[cell['terrain']]} {cell['terrain']}**")
                if cell["monster"]:
                    monster = cell["monster"]
                    st.write(f"👹 {monster['name']} (сила {monster['power']})")
                if cell["treasure"]:
                    st.write(f"💰 Сокровище (+{cell['treasure']} золота)")
                players_here = [name for name, pos in positions.items() if pos == coord]
                if players_here:
                    st.write("🧙 " + ", ".join(players_here))
                else:
                    st.write("—")



def show_login():
    """Экран входа: имя, фракция, создание или присоединение к комнате."""
    st.write("## 🛡️ Герои")
    st.write("Цифровая настольная игра. Введите имя и создайте комнату или присоединитесь к существующей.")

    name = st.text_input("Имя игрока", max_chars=20).strip()
    faction = st.selectbox("Фракция", list(FACTIONS))
    st.write(f"Бонус фракции: {FACTIONS[faction]['bonus']}")

    create_col, join_col = st.columns(2)

    with create_col:
        st.write("### Создать комнату")
        st.write("Вы станете ведущим и будете переключать раунды.")
        if st.button("Создать комнату", use_container_width=True):
            if not name:
                st.error("Сначала введите имя игрока.")
            else:
                code = generate_room_code()
                ROOMS[code] = {
                    "host": name,
                    "round": 1,
                    "players": {name: new_player(name, faction, is_host=True)},
                    "map": create_map(),
                    "player_positions": {name: (1, 1)},
                    "reveal_map": False,
                }
                st.session_state["room_code"] = code
                st.session_state["player_name"] = name
                finish(f"Комната создана! Код для друзей: {code}")

    with join_col:
        st.write("### Присоединиться")
        code = st.text_input("Код комнаты", max_chars=4).strip().upper()
        if st.button("Присоединиться", use_container_width=True):
            if not name:
                st.error("Сначала введите имя игрока.")
            elif code not in ROOMS:
                st.error("Комната с таким кодом не найдена.")
            elif name in ROOMS[code]["players"]:
                st.error("Игрок с таким именем уже есть в комнате.")
            else:
                ROOMS[code]["players"][name] = new_player(name, faction)
                ensure_room_map(ROOMS[code])
                ROOMS[code]["player_positions"][name] = (1, 1)
                st.session_state["room_code"] = code
                st.session_state["player_name"] = name
                finish(f"Вы присоединились к комнате {code}.")


def show_board(room, player):
    """Планшет игрока и кнопки действий."""
    st.write(f"## Планшет: {player['name']}")
    st.write(f"Фракция: **{player['faction']}** — {FACTIONS[player['faction']]['bonus']}")

    gold_col, wood_col, iron_col = st.columns(3)
    gold_col.write(f"**Золото:** {player['gold']}")
    wood_col.write(f"**Дерево:** {player['wood']}")
    iron_col.write(f"**Железо:** {player['iron']}")

    army_col, build_col, attack_col = st.columns(3)
    army_col.write(f"**Войска:** {player['army']}")
    build_col.write(f"**Здания:** {player['buildings']}")
    attack_col.write(f"**Сила атаки:** {player_attack(player)}")

    st.write(f"**Трофеи:** {player['kills']} · **Сила монстра:** {MONSTER_POWER}")

    st.write("### Действия")
    action_cols = st.columns(4)
    for column, (label, action) in zip(action_cols, ACTIONS.items()):
        if column.button(label, use_container_width=True):
            finish(action(player))


def show_common_screen(room, player):
    """Общий экран: все игроки, их ресурсы и переключение раунда."""
    st.write("## Общий экран")
    st.write(f"Раунд: **{room['round']}** · Игроков в комнате: {len(room['players'])}")

    headers = st.columns([2, 2, 1, 1, 1, 1, 1, 1])
    for column, title in zip(
        headers, ["Игрок", "Фракция", "Золото", "Дерево", "Железо", "Здания", "Войска", "Трофеи"]
    ):
        column.write(f"**{title}**")

    for name, other in room["players"].items():
        row = st.columns([2, 2, 1, 1, 1, 1, 1, 1])
        values = [
            name + (" 👑" if other["is_host"] else ""),
            other["faction"],
            other["gold"],
            other["wood"],
            other["iron"],
            other["buildings"],
            other["army"],
            other["kills"],
        ]
        for column, value in zip(row, values):
            column.write(value)

    if player["is_host"]:
        if st.button("Следующий раунд"):
            room["round"] += 1
            for other in room["players"].values():
                other["blocked"] = False
            finish(f"Начался раунд {room['round']}. Блокировка перемещения снята.")
    else:
        st.write("Раунды переключает ведущий (создатель комнаты).")


def show_game():
    """Основной экран: планшет игрока и общий экран."""
    code = st.session_state.get("room_code")
    name = st.session_state.get("player_name")
    room = ROOMS.get(code)

    if not room or name not in room["players"]:
        reset_session()
        st.warning("Комната больше недоступна. Создайте новую или присоединитесь заново.")
        return

    ensure_room_map(room)
    player = room["players"][name]

    flash = st.session_state.pop("flash", None)
    if flash:
        st.success(flash)

    title_col, leave_col = st.columns([4, 1])
    title_col.write(f"## 🛡️ Герои · комната {code}")
    if leave_col.button("Выйти из комнаты", use_container_width=True):
        del room["players"][name]
        room["player_positions"].pop(name, None)
        if not room["players"]:
            ROOMS.pop(code, None)
        elif room["host"] == name:
            room["host"] = next(iter(room["players"]))
            room["players"][room["host"]]["is_host"] = True
        reset_session()
        finish("Вы вышли из комнаты.")

    show_board(room, player)
    st.write("---")
    show_map(room, player)
    st.write("---")

    if player["is_host"]:
        show_full_map(room)
        if room.get("reveal_map"):
            if st.button("Скрыть карту от игроков"):
                room["reveal_map"] = False
                finish("Карта снова скрыта туманом войны.")
        else:
            if st.button("Показать карту всем"):
                room["reveal_map"] = True
                finish("Карта открыта всем игрокам.")
        st.write("---")
    elif room.get("reveal_map"):
        show_full_map(room, title="Карта, открытая ведущим")
        st.write("---")

    show_common_screen(room, player)


if "room_code" in st.session_state and "player_name" in st.session_state:
    show_game()
else:
    show_login()
