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
    """Подключает светлую тему «пергамент и картон»."""
    st.markdown(
        """
<style>
/* Фон-пергамент и базовый текст */
.stApp,
[data-testid="stAppViewContainer"] {
    background-color: #f4ecd8;
    background-image:
        radial-gradient(circle at 18% 22%, rgba(139, 90, 43, 0.05) 0, transparent 42%),
        radial-gradient(circle at 82% 78%, rgba(139, 90, 43, 0.06) 0, transparent 40%),
        repeating-linear-gradient(0deg, rgba(139, 90, 43, 0.02) 0 1px, transparent 1px 4px);
    background-attachment: fixed;
    color: #3b2a1a;
    font-family: 'Arial', 'Helvetica', sans-serif;
}
[data-testid="stHeader"] {
    background: rgba(244, 236, 216, 0.94);
    border-bottom: 1px solid #d8c3a0;
}
.block-container {
    padding-top: 2.2rem;
}
p, li, label, .stMarkdown, [data-testid="stWidgetLabel"] {
    color: #3b2a1a;
    font-family: 'Arial', 'Helvetica', sans-serif;
}

/* Заголовки */
h1, h2, h3, h4 {
    color: #6b4423 !important;
    font-family: 'Georgia', 'Times New Roman', serif !important;
    letter-spacing: 0.02em;
}
h1, h2 {
    border-bottom: 2px solid #d8c3a0;
    padding-bottom: 6px;
}
h1 {
    text-shadow: 0 1px 0 rgba(255, 255, 255, 0.7);
}
a {
    color: #8b5a2b;
}

/* Поля ввода */
[data-testid="stTextInput"] input,
[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    background-color: #fffaf0 !important;
    color: #3b2a1a !important;
    border: 2px solid #b8874a !important;
    border-radius: 6px !important;
}

/* Кнопки-фишки */
.stButton > button {
    background-color: #d9c8a9;
    color: #3b2a1a !important;
    border: 2px solid #8b5a2b;
    border-radius: 6px;
    font-weight: 700;
    padding: 0.45rem 1rem;
    box-shadow: 0 3px 0 #8b5a2b, 0 4px 8px rgba(90, 58, 26, 0.18);
    transition: background-color 0.12s ease, transform 0.08s ease,
        box-shadow 0.08s ease;
}
.stButton > button:hover {
    background-color: #e6d6b8;
    color: #3b2a1a !important;
    border-color: #8b5a2b;
}
.stButton > button:active {
    transform: translateY(2px);
    box-shadow: 0 1px 0 #8b5a2b, 0 2px 4px rgba(90, 58, 26, 0.18);
}
.stButton > button:disabled {
    background-color: #e8dfc9;
    border-color: #c4b394;
    color: #9c8f78 !important;
    box-shadow: 0 3px 0 #c4b394;
    opacity: 1;
}

/* Карточки на столе */
.player-card {
    background-color: #fffaf0;
    border: 2px solid #b8874a;
    border-left: 8px solid #d4a017;
    border-radius: 10px;
    padding: 16px 20px;
    margin: 10px 0 18px;
    box-shadow: 0 6px 14px rgba(90, 58, 26, 0.18);
}
.player-card h4 {
    margin: 0 0 4px;
    color: #6b4423 !important;
    font-family: 'Georgia', 'Times New Roman', serif !important;
    font-size: 1.45rem;
}
.player-faction {
    color: #7a6a54;
    margin-bottom: 14px;
}
.board-panel {
    background-color: #fffaf0;
    border: 2px solid #c9a877;
    border-radius: 10px;
    padding: 14px 16px;
    margin-bottom: 14px;
    box-shadow: 0 6px 14px rgba(90, 58, 26, 0.16);
    min-height: 330px;
}
.player-card.board-panel {
    border-left: 8px solid #d4a017;
    margin: 0 0 14px;
}
.board-section-title {
    color: #8b5a2b;
    font-family: 'Georgia', 'Times New Roman', serif;
    font-size: 0.82rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    margin: 4px 0 10px;
    border-bottom: 1px dashed #c9a877;
    padding-bottom: 5px;
}
.board-panel .board-section-title:not(:first-child) {
    margin-top: 16px;
}
.faction-name {
    color: #4a3320;
    font-family: 'Georgia', 'Times New Roman', serif;
    font-size: 1.15rem;
    font-weight: 700;
    margin-bottom: 8px;
}
.faction-bonus {
    background-color: #f6ecd7;
    border: 1px dashed #c9a877;
    border-radius: 6px;
    padding: 8px 10px;
    color: #5a3a1a;
    font-size: 0.9rem;
    line-height: 1.35;
}
.paper-chip {
    display: inline-block;
    margin-top: 12px;
    background-color: #f6ecd7;
    border: 1px solid #c9a877;
    border-radius: 999px;
    padding: 4px 10px;
    color: #7a6a54;
    font-size: 0.82rem;
}
.resource-grid {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}
.resource-grid.two .resource-card {
    width: 104px;
    height: 104px;
}
.resource-card {
    width: 92px;
    height: 92px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 6px;
}
.resource-icon {
    font-size: 1.7rem;
    line-height: 1;
    margin-bottom: 4px;
}
.building-row {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(96px, 1fr));
    gap: 8px;
}
.building-card {
    background-color: #fffdf7;
    border: 2px solid #c9a877;
    border-radius: 6px;
    padding: 8px 6px;
    text-align: center;
    font-size: 0.82rem;
    font-family: 'Georgia', 'Times New Roman', serif;
    color: #4a3320;
    box-shadow: 0 3px 6px rgba(90, 58, 26, 0.14);
}
.building-icon {
    display: block;
    font-size: 1.3rem;
    margin-bottom: 2px;
}
.empty-slot {
    border: 2px dashed #c9a877;
    border-radius: 6px;
    padding: 12px;
    text-align: center;
    color: #9c8f78;
    font-style: italic;
    background-color: #fdf6e7;
}
.stats-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
    gap: 10px;
}
.stat {
    background-color: #fffdf7;
    border: 2px solid #c9a877;
    border-radius: 8px;
    padding: 10px 12px;
    box-shadow: 0 3px 6px rgba(90, 58, 26, 0.14);
}
.stat-label {
    display: block;
    color: #8b5a2b;
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    font-family: 'Arial', 'Helvetica', sans-serif;
    font-weight: 700;
}
.stat-value {
    color: #3b2a1a;
    font-size: 1.35rem;
    font-weight: 700;
    font-family: 'Georgia', 'Times New Roman', serif;
}

/* Клетки карты — картонные тайлы */
.map-cell {
    position: relative;
    min-height: 150px;
    box-sizing: border-box;
    padding: 10px 12px;
    border-radius: 8px;
    background-color: #fffaf0;
    border: 2px solid #8b5a2b;
    box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.35),
        inset 0 -8px 14px rgba(90, 58, 26, 0.16),
        0 5px 10px rgba(90, 58, 26, 0.2);
    display: flex;
    flex-direction: column;
    gap: 4px;
    color: #3b2a1a;
    overflow: hidden;
}
.map-cell.current {
    border: 3px solid #d4a017;
    outline: 2px solid rgba(212, 160, 23, 0.45);
    outline-offset: 2px;
    box-shadow: inset 0 -8px 14px rgba(90, 58, 26, 0.16),
        0 0 16px rgba(212, 160, 23, 0.65);
}
.map-cell.fog {
    align-items: center;
    justify-content: center;
    text-align: center;
    color: #8a7a63;
    border-style: dashed;
    background-color: #efe6d2;
    background-image: repeating-linear-gradient(
        45deg,
        rgba(139, 90, 43, 0.06) 0 8px,
        transparent 8px 16px
    );
    font-style: italic;
}
.tile-forest {
    background-color: #8fbc8f;
}
.tile-mountain {
    background-color: #b8b8b8;
}
.tile-field {
    background-color: #e6d690;
}
.tile-water {
    background-color: #87ceeb;
}
.tile-village {
    background-color: #d9b98c;
}
.tile-cave {
    background-color: #b9a08e;
}
.tile-icon {
    font-size: 2.2rem;
    line-height: 1;
    filter: drop-shadow(0 2px 1px rgba(255, 255, 255, 0.4));
}
.map-terrain {
    color: #3f2d1d;
    font-family: 'Georgia', 'Times New Roman', serif;
    font-size: 0.95rem;
    font-weight: 700;
}
.monster-seal {
    align-self: flex-start;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    background: rgba(178, 34, 34, 0.14);
    border: 2px solid #b22222;
    color: #7b1e1e;
    border-radius: 999px;
    padding: 2px 9px;
    font-size: 0.8rem;
    font-weight: 700;
    box-shadow: inset 0 0 6px rgba(178, 34, 34, 0.3);
    transform: rotate(-2deg);
}
.map-treasure {
    align-self: flex-start;
    background: rgba(212, 160, 23, 0.18);
    border: 1px solid #d4a017;
    border-radius: 6px;
    padding: 2px 7px;
    color: #7a5200;
    font-size: 0.8rem;
    font-weight: 700;
}
.map-players {
    color: #1f4e79;
    font-size: 0.85rem;
    font-weight: 700;
    margin-top: auto;
    background: rgba(255, 255, 255, 0.45);
    border-radius: 6px;
    padding: 2px 6px;
    align-self: flex-start;
}
.map-players.map-empty {
    background: transparent;
    color: #7a6a54;
    font-weight: 400;
}
.map-empty {
    color: #7a6a54;
}

/* Таблица игроков — старый бухгалтерский журнал */
.players-table-wrap {
    border: 2px solid #8b5a2b;
    border-radius: 6px;
    overflow: hidden;
    background-color: #fffaf0;
    box-shadow: 0 6px 14px rgba(90, 58, 26, 0.18);
    margin: 10px 0 18px;
}
.players-table {
    width: 100%;
    border-collapse: collapse;
    font-family: 'Georgia', 'Times New Roman', serif;
}
.players-table th {
    background-color: #e8d9b8;
    color: #5a3a1a;
    font-family: 'Georgia', 'Times New Roman', serif;
    text-align: left;
    padding: 10px 12px;
    border-bottom: 2px solid #8b5a2b;
    font-size: 0.9rem;
    letter-spacing: 0.03em;
}
.players-table td {
    padding: 9px 12px;
    border-bottom: 1px solid #d8c3a0;
    color: #3b2a1a;
    font-size: 0.95rem;
    background-color: #fffaf0;
}
.players-table tbody tr:nth-child(even) td {
    background-color: #fbf3e3;
}
.players-table tbody tr:hover td {
    background-color: #f3e7cd;
}
.players-table tr:last-child td {
    border-bottom: none;
}

/* Экран боя */
.combat-card {
    margin-top: 14px;
}
.combat-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 12px;
    margin: 14px 0;
}
.combat-grid .map-cell {
    min-height: 118px;
}
.combat-monster {
    border-color: #b22222;
    background-color: #f7e3e0;
    box-shadow: inset 0 -8px 14px rgba(178, 34, 34, 0.18),
        0 5px 10px rgba(90, 58, 26, 0.2);
}
.combat-hint {
    color: #7a6a54;
    font-style: italic;
    margin-top: 6px;
}

/* Прочее */
hr {
    border-color: #d8c3a0;
}
[data-testid="stAlert"] {
    border-radius: 8px;
    font-family: 'Arial', 'Helvetica', sans-serif;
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
WIN_SCORE = 10

MAP_SIZE = 3
TERRAIN_ICONS = {
    "Лес": "https://img.icons8.com/color/512/forest.png",
    "Горы": "https://img.icons8.com/color/512/mountain.png",
    "Поле": "https://img.icons8.com/color/512/wheat.png",
    "Вода": "https://img.icons8.com/color/512/water.png",
    "Деревня": "https://img.icons8.com/color/512/village.png",
    "Пещера": "https://img.icons8.com/color/512/cave.png",
}
TERRAIN_CLASSES = {
    "Лес": "tile-forest",
    "Горы": "tile-mountain",
    "Поле": "tile-field",
    "Вода": "tile-water",
    "Деревня": "tile-village",
    "Пещера": "tile-cave",
}
MONSTER_ICONS = {
    "Гоблин": "https://img.icons8.com/color/512/orc.png",
    "Скелет": "https://img.icons8.com/color/512/skeleton.png",
    "Волк": "https://img.icons8.com/color/512/wolf.png",
}
BUILDING_ICONS = {
    "Хижина": "https://img.icons8.com/color/512/hut.png",
    "Казармы": "https://img.icons8.com/color/512/tent.png",
    "Ратуша": "https://img.icons8.com/color/512/city-hall.png",
    "Башня": "https://img.icons8.com/color/512/tower.png",
    "Постройка": "https://img.icons8.com/color/512/building.png",
}
MONSTER_TYPES = [
    {
        "name": "Гоблин",
        "power": 1,
        "reward_gold": 3,
        "reward_trophy": 1,
    },
    {
        "name": "Скелет",
        "power": 2,
        "reward_gold": 5,
        "reward_trophy": 2,
    },
    {
        "name": "Волк",
        "power": 3,
        "reward_gold": 8,
        "reward_trophy": None,
    },
]
TREASURE_TYPES = [
    {"reward_gold": 5, "reward_type": "золото"},
    {"reward_gold": 0, "reward_type": "артефакт"},
]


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
        "artifacts": 0,
        "blocked": False,
        "is_host": is_host,
        "score": 0,
    }


def create_map():
    """Создает карту 3x3: случайная местность, 3 монстра и 1 сокровище."""
    coords = [(x, y) for y in range(MAP_SIZE) for x in range(MAP_SIZE)]
    free_cells = [coord for coord in coords if coord != (1, 1)]
    random.shuffle(free_cells)

    monsters = random.sample(MONSTER_TYPES, 3)
    treasure = random.choice(TREASURE_TYPES)
    treasure_cell = free_cells[3]

    cells = {}
    for coord in coords:
        terrain = "Поле" if coord == (1, 1) else random.choice(list(TERRAIN_ICONS))
        cells[coord] = {"terrain": terrain, "monster": None, "treasure": None}

    for coord, monster in zip(free_cells[:3], monsters):
        cells[coord]["monster"] = dict(monster)
    cells[treasure_cell]["treasure"] = dict(treasure)
    return cells


def ensure_room_map(room):
    """Добавляет карту и позиции игроков в комнату, созданную старой версией."""
    if "map" not in room:
        room["map"] = create_map()

    for cell in room["map"].values():
        monster = cell.get("monster")
        if monster:
            default = next(
                (m for m in MONSTER_TYPES if m["name"] == monster.get("name")),
                MONSTER_TYPES[0],
            )
            monster.setdefault("reward_gold", default["reward_gold"])
            monster.setdefault("reward_trophy", default["reward_trophy"])

        treasure = cell.get("treasure")
        if isinstance(treasure, int):
            cell["treasure"] = (
                {"reward_gold": treasure, "reward_type": "золото"}
                if treasure > 0
                else None
            )
        elif isinstance(treasure, dict):
            treasure.setdefault("reward_gold", 0)
            treasure.setdefault("reward_type", "золото")
        else:
            cell["treasure"] = None

    room.setdefault("player_positions", {})
    for player_name, other in room["players"].items():
        room["player_positions"].setdefault(player_name, (1, 1))
        other.setdefault("artifacts", 0)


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
    """Забывает комнату, игрока и бой в текущей сессии."""
    for key in ("room_code", "player_name", "combat", "flash", "flash_type"):
        st.session_state.pop(key, None)


def finish(new_flash=None, flash_type="success"):
    """Сохраняет сообщение (успех или ошибку) и перерисовывает страницу."""
    if new_flash:
        st.session_state["flash"] = new_flash
        st.session_state["flash_type"] = flash_type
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
    player["score"] += 3
    return "Построено здание. (+3 очка) Теперь добыча приносит +1 золота."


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

BUILDING_TYPES = ["Хижина", "Казармы", "Ратуша", "Башня"]


def get_img_html(img_url, size="60px", alt=""):
    """Возвращает безопасный HTML-тег png-иконки."""
    if not img_url:
        return ""
    return (
        f'<img src="{html.escape(img_url)}" alt="{html.escape(alt)}" '
        f'loading="lazy" draggable="false" '
        f'style="width: {size}; height: {size}; object-fit: contain; '
        f'margin-bottom: 5px; filter: drop-shadow(0px 3px 3px rgba(0,0,0,0.3));">'
    )


def map_cell_html(cell, players, current=False, fog=False):
    """Возвращает HTML-блок клетки карты в виде картонного тайла."""
    if fog:
        return '<div class="map-cell fog">❓ Туман</div>'

    css_class = "map-cell current" if current else "map-cell"
    terrain_class = TERRAIN_CLASSES.get(cell["terrain"], "tile-field")
    parts = [
        f'<div class="tile-icon">'
        f'{get_img_html(TERRAIN_ICONS[cell["terrain"]], "50px", cell["terrain"])}'
        f"</div>",
        f'<div class="map-terrain">{html.escape(cell["terrain"])}</div>',
    ]
    if cell["monster"]:
        monster = cell["monster"]
        img_html = get_img_html(
            MONSTER_ICONS.get(monster["name"], ""), "30px", monster["name"]
        )
        parts.append(
            f'<div class="monster-seal">{img_html} {html.escape(monster["name"])} '
            f"· сила {monster['power']}</div>"
        )
    if cell["treasure"]:
        treasure = cell["treasure"]
        if treasure["reward_type"] == "артефакт":
            parts.append('<div class="map-treasure">🔮 Артефакт</div>')
        else:
            parts.append(
                f'<div class="map-treasure">💰 +{treasure["reward_gold"]} золота</div>'
            )
    if players:
        names = ", ".join(html.escape(name) for name in players)
        parts.append(f'<div class="map-players">🧙 {names}</div>')
    else:
        parts.append('<div class="map-players map-empty">—</div>')
    return f'<div class="{css_class} {terrain_class}">' + "".join(parts) + "</div>"


def move_player(room, player, coord):
    """Перемещает игрока, собирает сокровище или начинает бой с монстром."""
    if player.get("blocked"):
        return

    cell = room["map"][coord]
    if cell["monster"]:
        st.session_state["combat"] = {
            "player": player["name"],
            "target_pos": coord,
            "monster": dict(cell["monster"]),
        }
        st.rerun()
        return

    room["player_positions"][player["name"]] = coord
    message = f"Вы переместились: {cell['terrain']}."
    treasure = cell["treasure"]
    if treasure:
        reward_gold = treasure.get("reward_gold", 0) or 0
        if reward_gold:
            player["gold"] += reward_gold
            message += f" Найдено сокровище: +{reward_gold} золота."
        if treasure.get("reward_type") == "артефакт":
            player["artifacts"] = player.get("artifacts", 0) + 1
            player["score"] += 5
            message += " Найден артефакт! (+5 очков)"
        cell["treasure"] = None
    check_win(room, player)
    finish(message)


def resolve_combat(room, player):
    """Проводит PvE-бой: начисляет награду или обнуляет войска игрока."""
    combat = st.session_state.get("combat")
    if not combat or combat.get("player") != player["name"]:
        st.session_state.pop("combat", None)
        st.rerun()
        return

    target_pos = tuple(combat["target_pos"])
    cell = room["map"].get(target_pos)
    monster = cell["monster"] if cell else None
    if not monster:
        st.session_state.pop("combat", None)
        finish("Монстр уже побежден.")
        return

    attack = player_attack(player)
    if attack > monster["power"]:
        reward_gold = monster.get("reward_gold", 0) or 0
        reward_trophy = monster.get("reward_trophy") or 0
        player["gold"] += reward_gold
        player["kills"] += reward_trophy
        player["score"] += 2
        cell["monster"] = None
        room["player_positions"][player["name"]] = target_pos

        parts = [f"Победа! Вы получили {reward_gold} золота."]
        if reward_trophy:
            parts.append(f"Трофеи: +{reward_trophy}.")
        st.session_state.pop("combat", None)
        check_win(room, player)
        finish(" ".join(parts))
        return

    player["army"] = 0
    st.session_state.pop("combat", None)
    finish("Поражение! Вы потеряли войска.", flash_type="error")


def show_combat(room, player):
    """Показывает блок боя с монстром и кнопками решений."""
    combat = st.session_state.get("combat")
    if not combat or combat.get("player") != player["name"]:
        st.session_state.pop("combat", None)
        st.rerun()
        return

    target_pos = tuple(combat["target_pos"])
    cell = room["map"].get(target_pos)
    monster = cell["monster"] if cell else None
    if not monster:
        st.session_state.pop("combat", None)
        st.rerun()
        return

    rewards = []
    if monster.get("reward_gold"):
        rewards.append(f"{monster['reward_gold']} золота")
    if monster.get("reward_trophy"):
        rewards.append(f"{monster['reward_trophy']} трофей")
    reward_text = " и ".join(rewards) if rewards else "без награды"
    monster_img = get_img_html(
        MONSTER_ICONS.get(monster["name"], ""), "48px", monster["name"]
    )

    st.markdown(
        f"""
<div class="player-card combat-card">
  <h4>⚔️ Бой с монстром</h4>
  <div class="combat-grid">
    <div class="map-cell">
      <div class="map-terrain">🧙 {html.escape(player['name'])}</div>
      <div class="map-players">🛡️ Войска: {player['army']}</div>
      <div class="map-players">⚔️ Сила атаки: {player_attack(player)}</div>
    </div>
    <div class="map-cell combat-monster">
      <div class="tile-icon">{monster_img}</div>
      <div class="map-terrain">{html.escape(monster['name'])}</div>
      <div class="map-monster">Сила: {monster['power']}</div>
      <div class="map-treasure">Награда: {html.escape(reward_text)}</div>
    </div>
  </div>
  <div class="combat-hint">
    Победа, если сила атаки игрока больше силы монстра.
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

    fight_col, retreat_col = st.columns(2)
    if fight_col.button("⚔️ В бой!", use_container_width=True):
        resolve_combat(room, player)
    if retreat_col.button("🛡️ Отступить", use_container_width=True):
        st.session_state.pop("combat", None)
        finish("Вы отступили и остались на месте.")


def show_map(room, player):
    """Карта игрока: туман войны и кнопки перемещения к соседним клеткам."""
    st.write("## Карта")
    st.write("Видна текущая клетка и соседи. Остальные клетки скрыты туманом войны.")

    position = room["player_positions"][player["name"]]
    positions = room["player_positions"]
    st.write(f"Ваша позиция: **({position[0]}, {position[1]})**")

    if player.get("blocked"):
        st.warning("Перемещение заблокировано до начала следующего раунда.")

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
    """Планшет игрока: три колонки картонных карточек и действия."""
    faction = FACTIONS[player["faction"]]
    crown = " 👑" if player["is_host"] else ""
    role = "Ведущий" if player["is_host"] else "Игрок"

    building_cards = []
    for index in range(player["buildings"]):
        if index < len(BUILDING_TYPES):
            name = BUILDING_TYPES[index]
            fallback_name = name
        else:
            name = f"Постройка {index + 1}"
            fallback_name = "Постройка"

        img_url = BUILDING_ICONS.get(name, BUILDING_ICONS[fallback_name])
        building_cards.append(
            f'<div class="building-card">'
            f'{get_img_html(img_url, "40px", name)}'
            f"<div>{html.escape(name)}</div></div>"
        )
    buildings_html = (
        "".join(building_cards)
        if building_cards
        else '<div class="empty-slot">Пока нет построек</div>'
    )

    st.write("## Планшет игрока")
    left, center, right = st.columns([1, 1.4, 1], gap="medium")

    with left:
        st.markdown(
            f"""
<div class="player-card board-panel">
  <div class="board-section-title">Фракция</div>
  <h4>{html.escape(player['name'])}{crown}</h4>
  <div class="faction-name">{html.escape(player['faction'])}</div>
  <div class="faction-bonus">✨ {html.escape(faction['bonus'])}</div>
  <div class="paper-chip">🎲 {role} · Раунд {room['round']}</div>
</div>
""",
            unsafe_allow_html=True,
        )

    with center:
        st.markdown(
            f"""
<div class="board-panel">
  <div class="board-section-title">Ресурсы</div>
  <div class="resource-grid">
    <div class="stat resource-card"><span class="resource-icon">💰</span><span class="stat-label">Золото</span><span class="stat-value">{player['gold']}</span></div>
    <div class="stat resource-card"><span class="resource-icon">🌲</span><span class="stat-label">Дерево</span><span class="stat-value">{player['wood']}</span></div>
    <div class="stat resource-card"><span class="resource-icon">⛏️</span><span class="stat-label">Железо</span><span class="stat-value">{player['iron']}</span></div>
  </div>
  <div class="board-section-title">Здания</div>
  <div class="building-row">{buildings_html}</div>
</div>
""",
            unsafe_allow_html=True,
        )

    with right:
        st.markdown(
            f"""
<div class="board-panel">
  <div class="board-section-title">Войско</div>
  <div class="resource-grid two">
    <div class="stat resource-card"><span class="resource-icon">🛡️</span><span class="stat-label">Войска</span><span class="stat-value">{player['army']}</span></div>
    <div class="stat resource-card"><span class="resource-icon">⚔️</span><span class="stat-label">Сила атаки</span><span class="stat-value">{player_attack(player)}</span></div>
  </div>
  <div class="board-section-title">Трофеи</div>
  <div class="resource-grid two">
    <div class="stat resource-card"><span class="resource-icon">🏆</span><span class="stat-label">Трофеи</span><span class="stat-value">{player['kills']}</span></div>
    <div class="stat resource-card" style="border-color: #d4a017;"><span class="resource-icon">⭐</span><span class="stat-label">Очки</span><span class="stat-value">{player.get('score', 0)}</span></div>
    <div class="stat resource-card"><span class="resource-icon">🔮</span><span class="stat-label">Артефакты</span><span class="stat-value">{player.get('artifacts', 0)}</span></div>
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
            f"<td>{other.get('artifacts', 0)}</td>"
            "</tr>"
        )

    st.markdown(
        '<div class="players-table-wrap"><table class="players-table">'
        "<thead><tr>"
        "<th>Игрок</th><th>Фракция</th><th>Золото</th><th>Дерево</th>"
        "<th>Железо</th><th>Здания</th><th>Войска</th><th>Трофеи</th>"
        "<th>Артефакты</th>"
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



def check_win(room, player):
    if player["score"] >= WIN_SCORE and not room.get("game_over"):
        room["game_over"] = True
        room["winner"] = player["name"]
        finish(f"🏆 {player['name']} достигает {WIN_SCORE} очков и побеждает!")

def show_game_over(room):
    st.markdown(
        f"""
<div class="player-card" style="text-align: center; padding: 40px;">
  <h1 style="font-size: 3rem; margin-bottom: 10px;">🏆 Игра окончена!</h1>
  <h2 style="color: #d4a017;">Победитель: {html.escape(room['winner'])}</h2>
  <p style="font-size: 1.2rem;">Поздравляем с блестящей победой!</p>
</div>
""",
        unsafe_allow_html=True,
    )

    rows = []
    for name, p in room["players"].items():
        rows.append(f"<tr><td>{html.escape(name)}</td><td>{p['faction']}</td><td>{p.get('score', 0)}</td></tr>")
    
    st.markdown(
        '<div class="players-table-wrap"><table class="players-table">'
        "<thead><tr><th>Игрок</th><th>Фракция</th><th>Очки</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table></div>",
        unsafe_allow_html=True,
    )
    
    if st.button("Выйти в главное меню"):
        reset_session()
        st.rerun()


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

    if room.get("game_over"):
        show_game_over(room)
        return

    flash = st.session_state.pop("flash", None)
    flash_type = st.session_state.pop("flash_type", "success")
    if flash:
        if flash_type == "error":
            st.error(flash)
        else:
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

    if st.session_state.get("combat"):
        show_combat(room, player)
        st.stop()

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
