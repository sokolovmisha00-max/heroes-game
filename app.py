"""«Герои» — базовый каркас цифровой настольной игры на Streamlit.

Прототип без базы данных: комнаты живут в памяти процесса сервера,
а состояние текущего игрока — в st.session_state.
"""

import html
import random
import string

import streamlit as st

st.set_page_config(page_title="Герои — прототип", page_icon="🛡️", layout="wide")


def apply_custom_styles():
    """Подключает темную фэнтезийную тему приложения."""
    st.markdown(
        """
<style>
/* Фон и базовый текст */
.stApp,
[data-testid="stAppViewContainer"] {
    background-color: #1a1a1e;
    color: #e0e0e0;
}
[data-testid="stHeader"] {
    background: rgba(26, 26, 30, 0.92);
}
.block-container {
    padding-top: 2.2rem;
}
p, li, label, .stMarkdown {
    color: #e0e0e0;
}

/* Заголовки */
h1, h2, h3, h4 {
    color: #fca311 !important;
    font-family: 'Georgia', 'Times New Roman', serif !important;
    letter-spacing: 0.02em;
}
h1 {
    text-shadow: 0 0 18px rgba(252, 163, 17, 0.25);
}

/* Поля ввода */
[data-testid="stTextInput"] input,
[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    background-color: #2b2b36 !important;
    color: #e0e0e0 !important;
    border-color: #3a3a44 !important;
}

/* Кнопки */
.stButton > button {
    background-color: #fca311;
    color: #1a1a1e;
    border: 1px solid #fca311;
    border-radius: 10px;
    font-weight: 700;
    padding: 0.45rem 1rem;
    transition: transform 0.15s ease, background-color 0.15s ease,
        box-shadow 0.15s ease;
}
.stButton > button:hover {
    background-color: #ffc04d;
    border-color: #ffc04d;
    color: #1a1a1e;
    transform: translateY(-1px) scale(1.02);
    box-shadow: 0 6px 16px rgba(252, 163, 17, 0.3);
}
.stButton > button:active {
    transform: scale(0.99);
}
.stButton > button:disabled {
    background-color: #34343f;
    border-color: #34343f;
    color: #8b8b98;
    box-shadow: none;
    transform: none;
    opacity: 1;
}

/* Карточка планшета игрока */
.player-card {
    background-color: #2b2b36;
    border-left: 4px solid #fca311;
    border-radius: 12px;
    padding: 18px 22px;
    margin: 10px 0 18px;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.35);
}
.player-card h4 {
    margin: 0 0 4px;
    color: #fca311 !important;
    font-family: 'Georgia', serif !important;
    font-size: 1.45rem;
}
.player-faction {
    color: #b9b9c6;
    margin-bottom: 14px;
}
.stats-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
    gap: 10px;
}
.stat {
    background-color: #22222a;
    border: 1px solid #3a3a44;
    border-radius: 10px;
    padding: 10px 12px;
}
.stat-label {
    display: block;
    color: #a7a7b4;
    font-size: 0.78rem;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}
.stat-value {
    color: #f5e6c8;
    font-size: 1.2rem;
    font-weight: 700;
}

/* Клетки карты */
.map-cell {
    min-height: 142px;
    box-sizing: border-box;
    padding: 12px 14px;
    border-radius: 12px;
    background: linear-gradient(160deg, #262630 0%, #202028 100%);
    border: 1px solid #3a3a44;
    box-shadow: inset 0 0 24px rgba(0, 0, 0, 0.2),
        0 4px 12px rgba(0, 0, 0, 0.25);
    display: flex;
    flex-direction: column;
    gap: 6px;
    color: #e0e0e0;
}
.map-cell.current {
    border: 2px solid #fca311;
    box-shadow: 0 0 18px rgba(252, 163, 17, 0.55),
        inset 0 0 20px rgba(252, 163, 17, 0.08);
}
.map-cell.fog {
    align-items: center;
    justify-content: center;
    color: #777783;
    border-style: dashed;
    background: #202028;
    font-style: italic;
}
.map-terrain {
    color: #f5e6c8;
    font-family: 'Georgia', serif;
    font-size: 1.03rem;
    font-weight: 700;
}
.map-monster {
    color: #ff8f6b;
    font-size: 0.9rem;
}
.map-treasure {
    color: #ffd166;
    font-size: 0.9rem;
}
.map-players {
    color: #9fd8ff;
    font-size: 0.9rem;
    margin-top: auto;
}
.map-empty {
    color: #666674;
}

/* Таблица игроков */
.players-table-wrap {
    border: 1px solid #3a3a44;
    border-radius: 12px;
    overflow: hidden;
    background-color: #2b2b36;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
    margin: 10px 0 18px;
}
.players-table {
    width: 100%;
    border-collapse: collapse;
}
.players-table th {
    background-color: #22222a;
    color: #fca311;
    font-family: 'Georgia', serif;
    text-align: left;
    padding: 10px 12px;
    border-bottom: 1px solid #3a3a44;
    font-size: 0.92rem;
}
.players-table td {
    padding: 10px 12px;
    border-bottom: 1px solid #32323c;
    color: #e0e0e0;
    font-size: 0.95rem;
}
.players-table tr:last-child td {
    border-bottom: none;
}
.players-table tbody tr:hover td {
    background-color: #32323c;
}

/* Прочее */
hr {
    border-color: #3a3a44;
}
[data-testid="stAlert"] {
    background-color: #2b2b36;
    color: #f5e6c8;
    border: 1px solid #3a3a44;
}
</style>
""",
        unsafe_allow_html=True,
    )


apply_custom_styles()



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


def map_cell_html(cell, players, current=False, fog=False):
    """Возвращает HTML-блок клетки карты."""
    if fog:
        return '<div class="map-cell fog">❓ Туман</div>'

    css_class = "map-cell current" if current else "map-cell"
    parts = [
        f'<div class="map-terrain">{TERRAIN_ICONS[cell["terrain"]]} '
        f"{html.escape(cell['terrain'])}</div>"
    ]
    if cell["monster"]:
        monster = cell["monster"]
        parts.append(
            f'<div class="map-monster">👹 {html.escape(monster["name"])} '
            f"· сила {monster['power']}</div>"
        )
    if cell["treasure"]:
        parts.append(
            f'<div class="map-treasure">💰 +{cell["treasure"]} золота</div>'
        )
    if players:
        names = ", ".join(html.escape(name) for name in players)
        parts.append(f'<div class="map-players">🧙 {names}</div>')
    else:
        parts.append('<div class="map-players map-empty">—</div>')
    return f'<div class="{css_class}">' + "".join(parts) + "</div>"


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
    """Карта игрока: туман войны и кнопки перемещения к соседним клеткам."""
    st.write("## Карта")
    st.write("Видна текущая клетка и соседи. Остальные клетки скрыты туманом войны.")

    position = room["player_positions"][player["name"]]
    positions = room["player_positions"]
    st.write(f"Ваша позиция: **({position[0]}, {position[1]})**")

    if player.get("blocked"):
        st.warning("Вы встретили монстра! Бой будет добавлен позже.")

    adjacent = set(neighbors(position))
    blocked = player.get("blocked", False)
    room_code = st.session_state.get("room_code", "")

    for y in range(MAP_SIZE):
        columns = st.columns(MAP_SIZE, gap="small")
        for x in range(MAP_SIZE):
            coord = (x, y)
            cell = room["map"][coord]
            is_visible = coord == position or coord in adjacent
            players_here = [
                name for name, pos in positions.items() if pos == coord
            ]
            cell_markup = map_cell_html(
                cell,
                players_here if is_visible else [],
                current=coord == position,
                fog=not is_visible,
            )
            columns[x].markdown(cell_markup, unsafe_allow_html=True)

            if coord in adjacent:
                if columns[x].button(
                    "Перейти",
                    key=f"map_{room_code}_{player['name']}_{x}_{y}",
                    disabled=blocked,
                    use_container_width=True,
                ):
                    move_player(room, player, coord)
        st.write("")


def show_full_map(room, title="Карта ведущего"):
    """Полная карта без тумана войны: сетка 3x3 из HTML-карточек."""
    st.write(f"### {title}")
    st.write("Видны все клетки, монстры и позиции игроков.")

    positions = room["player_positions"]
    for y in range(MAP_SIZE):
        row = st.columns(MAP_SIZE, gap="small")
        for x in range(MAP_SIZE):
            coord = (x, y)
            cell = room["map"][coord]
            players_here = [
                name for name, pos in positions.items() if pos == coord
            ]
            row[x].markdown(
                map_cell_html(cell, players_here),
                unsafe_allow_html=True,
            )
        st.write("")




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
    """Планшет игрока в виде HTML-карточки и кнопки действий."""
    faction = FACTIONS[player["faction"]]
    crown = " 👑" if player["is_host"] else ""

    st.write("## Планшет игрока")
    st.markdown(
        f"""
<div class="player-card">
  <h4>{html.escape(player['name'])}{crown}</h4>
  <div class="player-faction">
    Фракция: <b>{html.escape(player['faction'])}</b> — {html.escape(faction['bonus'])}
  </div>
  <div class="stats-grid">
    <div class="stat"><span class="stat-label">💰 Золото</span><span class="stat-value">{player['gold']}</span></div>
    <div class="stat"><span class="stat-label">🌲 Дерево</span><span class="stat-value">{player['wood']}</span></div>
    <div class="stat"><span class="stat-label">⛏️ Железо</span><span class="stat-value">{player['iron']}</span></div>
    <div class="stat"><span class="stat-label">🛡️ Войска</span><span class="stat-value">{player['army']}</span></div>
    <div class="stat"><span class="stat-label">🏰 Здания</span><span class="stat-value">{player['buildings']}</span></div>
    <div class="stat"><span class="stat-label">⚔️ Сила атаки</span><span class="stat-value">{player_attack(player)}</span></div>
    <div class="stat"><span class="stat-label">🏆 Трофеи</span><span class="stat-value">{player['kills']}</span></div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

    st.write("### Действия")
    action_cols = st.columns(4)
    for column, (label, action) in zip(action_cols, ACTIONS.items()):
        if column.button(label, use_container_width=True):
            finish(action(player))


def show_common_screen(room, player):
    """Общий экран: таблица игроков и переключение раунда."""
    st.write("## Общий экран")
    st.write(f"Раунд: **{room['round']}** · Игроков в комнате: {len(room['players'])}")

    rows = []
    for name, other in room["players"].items():
        crown = " 👑" if other["is_host"] else ""
        rows.append(
            "<tr>"
            f"<td>{html.escape(name)}{crown}</td>"
            f"<td>{html.escape(other['faction'])}</td>"
            f"<td>{other['gold']}</td>"
            f"<td>{other['wood']}</td>"
            f"<td>{other['iron']}</td>"
            f"<td>{other['buildings']}</td>"
            f"<td>{other['army']}</td>"
            f"<td>{other['kills']}</td>"
            "</tr>"
        )

    st.markdown(
        '<div class="players-table-wrap"><table class="players-table">'
        "<thead><tr>"
        "<th>Игрок</th><th>Фракция</th><th>Золото</th><th>Дерево</th>"
        "<th>Железо</th><th>Здания</th><th>Войска</th><th>Трофеи</th>"
        "</tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table></div>",
        unsafe_allow_html=True,
    )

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
