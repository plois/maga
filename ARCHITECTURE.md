# Архітектура платформи турнірів AI-ботів

## Зміст

1. [Огляд проєкту](#огляд-проєкту)
2. [Архітектура системи](#архітектура-системи)
3. [Ключові компоненти](#ключові-компоненти)
4. [Ігрові рушії](#ігрові-рушії)
5. [Виконавці ботів](#виконавці-ботів)
6. [Менеджмент турнірів](#менеджмент-турнірів)
7. [Веб-інтерфейс](#веб-інтерфейс)
8. [Схема бази даних](#схема-бази-даних)
9. [API](#api)
10. [Структура файлів](#структура-файлів)
11. [Робочий процес розробки](#робочий-процес-розробки)
12. [Точки розширення](#точки-розширення)

## Супутня документація

- **[GAME_DEVELOPMENT_GUIDE.md](GAME_DEVELOPMENT_GUIDE.md)** — посібник зі створення ігор, правила та приклади імплементації;
- **[DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md)** — поради для розробників ботів і використання API.

## Огляд проєкту

Платформа турнірів AI-ботів дозволяє створювати, завантажувати й запускати ботів у різних ігрових режимах. Підтримуються кілька мов (Python, Java), типи ігор (Simple Game, Fighting Game), а також наявні візуалізація та реплеї.

### Основні можливості
- **Підтримка кількох мов**: Python і Java;
- **Різні режими**: збір жетонів і бойові арени;
- **Візуалізація**: покроковий реплей із графічною дошкою;
- **Менеджмент турнірів**: створення, запуск, перегляд результатів;
- **Веб-інтерфейс**: зручний UI для завантаження ботів та перегляду матчів;
- **Розширюваність**: модульна архітектура для нових ігор/мов.

## Архітектура системи

```
┌─────────────────────────────────────────────────────────────┐
│                    Web Interface (Flask)                    │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────┐ │
│  │   Tournament    │  │   Bot           │  │   Game       │ │
│  │   Management    │  │   Submission    │  │   Results    │ │
│  └─────────────────┘  └─────────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                    API Layer (Flask)                        │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────┐ │
│  │   Tournament    │  │   Bot           │  │   Game       │ │
│  │   Endpoints     │  │   Endpoints     │  │   Endpoints  │ │
│  └─────────────────┘  └─────────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                 Business Logic Layer                        │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────┐ │
│  │   Tournament    │  │   Bot           │  │   Game       │ │
│  │   Manager       │  │   Executors     │  │   Engines    │ │
│  └─────────────────┘  └─────────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                    Data Layer                               │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────┐ │
│  │   SQLAlchemy    │  │   SQLite        │  │   File       │ │
│  │   ORM           │  │   Database      │  │   Storage    │ │
│  └─────────────────┘  └─────────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## Ключові компоненти

### 1. Базові інтерфейси (`src/core/interfaces.py`)

Фундамент системи — абстрактні контракти, які задають поведінку ключових частин.

#### `GameEngine`
```python
class GameEngine:
    def initialize_game(self, bot_configs: List[Dict[str, Any]]) -> str
    def get_observation(self, bot_id: str) -> GameObservation
    def apply_action(self, action: BotAction) -> bool
    def is_game_finished(self) -> bool
    def get_game_result(self) -> GameResult
    def advance_turn(self)
```

#### `BotInterface`
```python
class BotInterface:
    def initialize(self, bot_id: str, game_config: Dict[str, Any])
    def get_action(self, observation: GameObservation) -> BotAction
    def cleanup(self)
```

#### `BotExecutor`
```python
class BotExecutor:
    def validate_code(self, code: str) -> bool
    def create_bot_instance(self, code: str, bot_id: str) -> BotInterface
    def get_supported_language(self) -> str
```

#### `TournamentManager`
```python
class TournamentManager:
    def create_tournament(self, name: str, game_type: str, bots: List[Dict[str, Any]]) -> str
    def run_tournament(self, tournament_id: str) -> Dict[str, Any]
    def get_tournament(self, tournament_id: str) -> Dict[str, Any]
    def delete_tournament(self, tournament_id: str) -> Dict[str, Any]
    def clear_all_tournaments(self) -> Dict[str, Any]
```

### 2. Дані та моделі (`src/core/models.py`)

Використовується SQLAlchemy ORM з такими сутностями:

#### `Tournament`
- **Призначення**: турнір із кількома ботами
- **Поля**: `id`, `name`, `game_type`, `status`, `created_at`, `finished_at`, `results`
- **Звʼязки**: один-до-багатьох із `Bot`, `Game`, `Replay`

#### `Bot`
- **Призначення**: подання бота
- **Поля**: `id`, `name`, `author`, `language`, `code`, `tournament_id`
- **Звʼязки**: багато-до-одного з `Tournament`

#### `Game`
- **Призначення**: окрема гра в турнірі
- **Поля**: `id`, `tournament_id`, `status`, `scores`, `replay_data`
- **Звʼязки**: багато-до-одного з `Tournament`, один-до-багатьох із `GameParticipation`

#### `GameParticipation`
- **Призначення**: звʼязує бота з грою та зберігає рахунок/позицію
- **Поля**: `id`, `game_id`, `bot_id`, `score`, `position`

#### `Replay`
- **Призначення**: зберігає дані для відтворення
- **Поля**: `id`, `game_id`, `replay_data`, `created_at`

## Ігрові рушії

### 1. Simple Game (`src/games/simple_game.py`)

Збір жетонів на полі 10×10. Боти рухаються, підбирають предмети, можуть атакувати сусідів. Гра триває до 100 ходів або поки предмети не закінчаться.

Основні поля стану:
```python
game_state = {
    'board_size': 10,
    'items': [],  # List of collectible items
    'bot_positions': {},  # Bot positions on the board
    'bot_scores': {},  # Current scores
    'bot_health': {}  # Bot health (100 max)
}
```

#### Деталізація кроків
- фіксує кожну дію з номером ходу й часовою міткою;
- показує переміщення, підбір предметів, набрані очки;
- у середньому створює понад 100 записів за гру.

### 2. Fighting Game (`src/games/fighting_game.py`)

Бойовий режим на арені 15×15 із перешкодами, зброєю та підсилювачами. Мета — залишитись останнім або мати найбільше здоровʼя.

Стан гри:
```python
game_state = {
    'arena_size': 15,
    'bot_positions': {},  # Bot positions
    'bot_health': {},  # Current health
    'bot_energy': {},  # Current energy
    'bot_armor': {},  # Current armor
    'bot_weapons': {},  # Current weapons
    'power_ups': [],  # Available power-ups
    'obstacles': []  # Arena obstacles
}
```

#### Деталізація кроків
- журналює атаки, шкоду, використання бонусів;
- відстежує зміни здоровʼя, енергії, зброї;
- загалом накопичує понад 200 записів за матч.

## Виконавці ботів

### 1. Python Executor (`src/executors/python_executor.py`)

Запускає Python-ботів у середовищі Docker (за можливості) або вбудовано.

Переваги:
- валідація синтаксису та наявності методів;
- ізольоване виконання (контейнери з мостом `bridge.py`);
- акуратне оброблення помилок і логування;
- життєвий цикл: `initialize → get_action → cleanup`.

Інтерфейс:
```python
class PythonBot:
    def initialize(self, bot_id: str, game_config: Dict[str, Any])
    def get_action(self, observation: Dict[str, Any]) -> Dict[str, Any]
    def cleanup(self)
```

Формат спостереження:
```python
observation = {
    'my_position': {'x': 5, 'y': 5},
    'board_size': 10,
    'items': [...],
    'other_bots': [...],
    'turn_number': 1,
    'player_id': 'bot_0',
    'available_actions': ['move', 'collect', 'attack', 'wait']
}
```

### 2. Java Executor (`src/executors/java_executor.py`)

Запускає Java-ботів у Docker. Наразі передбачений мок-режим для середовищ без контейнерів.

Можливості:
- компіляція коду перед запуском;
- перевірка структури класу (наявність `initialize/getAction/cleanup`);
- контейнер із довготривалим процесом та містком;
- fallback-бот (`MockJavaBot`) коли Docker недоступний.

Інтерфейс:
```java
public class JavaBot {
    public void initialize(String botId, Map<String, Object> gameConfig);
    public Map<String, Object> getAction(Map<String, Object> observation);
    public void cleanup();
}
```

Поточний стан:
- у режимі розробки за замовчуванням використовуються моки;
- повна контейнеризація доступна після налаштування Docker;
- планується винести Java-рушій у продакшн після стабілізації.

## Менеджмент турнірів

### Tournament Manager (`src/tournament/tournament_manager.py`)

Керує всім життєвим циклом турніру.

#### Етапи циклу
1. **Створення** — перевірка ботів, запис у БД.
2. **Ініціалізація** — створення рушія й інстансів ботів.
3. **Виконання** — покроковий запуск ігор.
4. **Результати** — підрахунок очок, визначення переможця.
5. **Збереження** — результати й реплеї фіксуються в БД.

#### Перебіг матчу
```python
def _run_tournament_games(self, tournament, bots):
    # 1. Create game engine
    game_engine = self.game_engines[tournament.game_type]()
    
    # 2. Initialize game with bots
    game_id = game_engine.initialize_game(bot_configs)
    
    # 3. Run game loop
    while not game_engine.is_game_finished():
        for bot in bots:
            observation = game_engine.get_observation(bot.id)
            action = bot.get_action(observation)
            game_engine.apply_action(action)
        game_engine.advance_turn()
    
    # 4. Get results
    result = game_engine.get_game_result()
    return result
```

#### Перевірки
- гарантія, що в грі є мінімум один крок;
- фіксація помилок ботів через службові дії;
- логування для аналізу.

## Веб-інтерфейс

### Frontend (`templates/index.html`)

Односторінковий застосунок із секціями:
1. створення турніру;
2. завантаження ботів;
3. список турнірів;
4. панель результатів і аналітики;
5. реплей із контролами.

JavaScript-функції:
```javascript
// Core Functions
function createTournament()           // Create new tournament
function runTournament(id)            // Run tournament
function viewResults(id)              // View tournament results
function displayResults(results)      // Display results with steps
function showGameReplay(results)      // Show interactive replay

// Game Replay System
function initializeGameBoard()        // Set up visual game board
function updateBoardFromStep(step)    // Update board state
function updateBotStats(step)         // Update bot statistics
function toggleReplay()               // Play/pause replay
```

CSS дотримується модульного підходу та адаптивного дизайну для мобільних екранів. Ігрове поле стилізується окремими класами.

### API (`src/api/app.py`)

- `GET /api/tournaments` — список;
- `POST /api/tournaments` — створення;
- `GET /api/tournaments/{id}` — деталі;
- `POST /api/tournaments/{id}/run` — запуск;
- `GET /api/tournaments/{id}/results` — результати;
- `DELETE /api/tournaments/{id}` — видалення;
- `DELETE /api/tournaments/clear-all` — очищення історії.

Бот-ендпоїнти:
- `POST /api/bots/validate` — валідація;
- `GET /api/bots/templates` — приклади.

Утиліти:
- `GET /api/tournament-templates`;
- `GET /api/game-types`.

## Схема бази даних

### ER-діаграма
```
Tournament (1) ──── (N) Bot
    │
    └── (N) Game (1) ──── (N) GameParticipation (N) ──── (1) Bot
    │
    └── (N) Replay
```

### Конфігурація
- SQLite за замовчуванням, можна переключитися на PostgreSQL;
- ORM: SQLAlchemy;
- міграції: Alembic;
- сесії: `sessionmaker`, connection pooling.

## Структура файлів

```
dpl/
├── main.py, config.py, requirements.txt
├── setup.py, Dockerfile, docker-compose.yml
├── README.md, ARCHITECTURE.md
├── tournament.db (SQLite)
├── examples/ — приклади ботів і турнірів
├── src/
│   ├── core/ — інтерфейси й моделі
│   ├── api/ — Flask API
│   ├── executors/ — виконання ботів
│   ├── games/ — ігрові рушії
│   └── tournament/ — менеджер турнірів
└── templates/ — фронтенд (`index.html`)
```

## Робочий процес

### 1. Локальний запуск
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### 2. Новий тип гри
1. Додайте файл у `src/games/`.
2. Реалізуйте всі методи `GameEngine`.
3. Зареєструйте гру у менеджері та фронтенді.

### 3. Нова мова ботів
1. Створіть виконавця в `src/executors/`.
2. Впровадьте `BotExecutor`.
3. Додайте у `TournamentManager.executors` та UI.

### 4. Тести
```bash
pytest
python test_platform.py
python examples/run_test_tournaments.py
```

## Точки розширення

- **Ігрові рушії** — реалізуйте `GameEngine`, зареєструйте в `game_engines`.
- **Виконавці** — реалізуйте `BotExecutor`, додайте до `executors`.
- **Фронтенд** — нові секції, віджети, шаблони турнірів.
- **База даних** — додавайте сутності через SQLAlchemy та міграції Alembic.

## Продуктивність

- ізоляція виконання ботів і обмеження часу/ресурсів;
- оптимізований стан гри та очищення памʼяті після матчу;
- lazy loading у UI, пагінація, кешування;
- підтримка паралельних ігор.

## Безпека

- sandbox-драйвери для ботів, валідація коду, контроль ресурсів;
- захист веб-шару: валідація вводу, CSRF/XSS, rate limiting;
- шифрування чутливих даних, контроль доступу, аудит.

## Моніторинг та логування

- структуровані логи з рівнями DEBUG/INFO/...;
- логування винятків і стек-трейсів;
- метрики продуктивності (API, БД, виконання ботів).

## Майбутні покращення

- реальні онлайн-турніри з трансляцією;
- інтеграція ML для тренування ботів;
- розгалуження на мікросервіси, горизонтальне масштабування;
- мобільні клієнти, рейтинги користувачів, маркетплейс ботів.

---

Документ описує модульну архітектуру платформи та слугує довідником під час розширення системи новими іграми, мовами і функціями.

---

This architecture documentation provides a comprehensive overview of the AI Bots Tournament Platform. The system is designed to be modular, extensible, and maintainable, allowing for easy addition of new game types, bot languages, and features.
