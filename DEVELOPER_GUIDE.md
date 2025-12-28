# Посібник розробника

## Швидкий старт

### Необхідні інструменти
- Python 3.8+
- Віртуальне середовище (`venv`)
- Docker (для запуску Java-ботів)

### Встановлення
```bash
git clone <repository>
cd dpl
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### Доступ
- веб-інтерфейс: http://localhost:5252
- REST API: ті ж хост і порт, усі маршрути починаються з `/api/`

## Створення бота

### Шаблон Python-бота
```python
class MyBot:
    def __init__(self):
        self.name = "My Awesome Bot"
    
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
        print(f"Бот {bot_id} ініціалізовано")
    
    def get_action(self, observation):
        # observation містить:
        # - my_position: {'x': 5, 'y': 5}
        # - board_size: 10
        # - items: [{'x': 3, 'y': 7, 'type': 'coin'}]
        # - other_bots: [{'id': 'bot_1', 'position': {'x': 2, 'y': 3}}]
        # - turn_number: 1
        # - available_actions: ['move', 'collect', 'attack', 'wait']
        
        # Стратегія: рух до найближчого предмета
        my_pos = observation['my_position']
        items = observation['items']
        
        if items:
            nearest_item = min(
                items,
                key=lambda item: abs(item['x'] - my_pos['x']) + abs(item['y'] - my_pos['y'])
            )
            
            if nearest_item['x'] > my_pos['x']:
                return {'action_type': 'move', 'parameters': {'direction': 'right'}}
            if nearest_item['x'] < my_pos['x']:
                return {'action_type': 'move', 'parameters': {'direction': 'left'}}
            if nearest_item['y'] > my_pos['y']:
                return {'action_type': 'move', 'parameters': {'direction': 'down'}}
            if nearest_item['y'] < my_pos['y']:
                return {'action_type': 'move', 'parameters': {'direction': 'up'}}
                return {'action_type': 'collect', 'parameters': {}}
        
        return {'action_type': 'wait', 'parameters': {}}
    
    def cleanup(self):
        print(f"Бот {self.bot_id} завершує роботу")
```

### Шаблон Java-бота
```java
import java.util.*;

public class MyJavaBot {
    private String botId;
    private String name = "My Java Bot";
    
    public void initialize(String botId, Map<String, Object> gameConfig) {
        this.botId = botId;
        System.out.println("Java-бот " + botId + " ініціалізовано");
    }
    
    public Map<String, Object> getAction(Map<String, Object> observation) {
        Map<String, Object> myPosition = (Map<String, Object>) observation.get("my_position");
        List<Map<String, Object>> items = (List<Map<String, Object>>) observation.get("items");
        
        Map<String, Object> action = new HashMap<>();
        if (!items.isEmpty()) {
            Map<String, Object> nearestItem = items.get(0);
            int minDistance = Integer.MAX_VALUE;
            
            for (Map<String, Object> item : items) {
                int distance = Math.abs((Integer) item.get("x") - (Integer) myPosition.get("x")) +
                              Math.abs((Integer) item.get("y") - (Integer) myPosition.get("y"));
                if (distance < minDistance) {
                    minDistance = distance;
                    nearestItem = item;
                }
            }
            
            if ((Integer) nearestItem.get("x") > (Integer) myPosition.get("x")) {
                action.put("action_type", "move");
                action.put("parameters", Map.of("direction", "right"));
            } else if ((Integer) nearestItem.get("x") < (Integer) myPosition.get("x")) {
                action.put("action_type", "move");
                action.put("parameters", Map.of("direction", "left"));
            } else if ((Integer) nearestItem.get("y") > (Integer) myPosition.get("y")) {
                action.put("action_type", "move");
                action.put("parameters", Map.of("direction", "down"));
            } else if ((Integer) nearestItem.get("y") < (Integer) myPosition.get("y")) {
                action.put("action_type", "move");
                action.put("parameters", Map.of("direction", "up"));
            } else {
                action.put("action_type", "collect");
                action.put("parameters", new HashMap<>());
            }
        } else {
            action.put("action_type", "wait");
            action.put("parameters", new HashMap<>());
        }
        return action;
    }
    
    public void cleanup() {
        System.out.println("Java-бот " + botId + " завершує роботу");
    }
}
```

## Типи ігор

### Simple Game
- мета: збір жетонів і максимізація очок;
- поле 10×10, дії `move/collect/attack/wait`;
- кожен предмет = 10 очок;
- ліміт 100 ходів або поки предмети не зникнуть.

### Fighting Game
- мета: перемогти суперників або зберегти найбільше здоровʼя;
- арена 15×15, перешкоди й power-up-и;
- доступні ресурси: здоровʼя, енергія, броня, зброя;
- дії: `move`, `attack`, `defend`, `use_power_up`, `wait`.

## Додавання нового типу гри

### 1. Створіть рушій
```python
# src/games/my_game.py
from src.core.interfaces import GameEngine, GameState, GameObservation, BotAction, GameResult

class MyGame(GameEngine):
    def __init__(self):
        self.game_id = None
        self.bots = {}
        self.game_state = {}
        self.turn_number = 0
        self.max_turns = 50
        self.current_state = GameState.WAITING
        self.replay_data = []
        self.detailed_steps = []
    
    def initialize_game(self, bot_configs):
        # Ініціалізуємо стан гри
        ...
    
    def get_observation(self, bot_id):
        # Повертаємо видимий стан
        ...
    
    def apply_action(self, action):
        # Застосовуємо дію
        ...
    
    def is_game_finished(self):
        # Перевіряємо завершення
        ...
    
    def get_game_result(self):
        # Формуємо результат
        ...
    
    def advance_turn(self):
        # Переходимо до наступного ходу
        ...
```

### 2. Зареєструйте рушій
```python
# src/tournament/tournament_manager.py
from src.games.my_game import MyGame

        self.game_engines = {
            'simple_game': SimpleGame,
            'fighting_game': FightingGame,
    'my_game': MyGame,
        }
```

### 3. Оновіть веб-інтерфейс
```html
<select id="gameType" name="game_type">
    <option value="simple_game">Simple Game</option>
    <option value="fighting_game">Fighting Game</option>
    <option value="my_game">My Game</option>
</select>
```

## Додавання нової мови ботів

### 1. Створіть виконавець
```python
# src/executors/my_language_executor.py
from src.core.interfaces import BotExecutor, BotInterface

class MyLanguageExecutor(BotExecutor):
    def validate_code(self, code: str) -> bool:
        # Перевіряємо синтаксис і структуру
        ...
    
    def create_bot_instance(self, code: str, bot_id: str) -> BotInterface:
        # Повертаємо інстанс бота
        ...
    
    def get_supported_language(self) -> str:
        return "my_language"
```

### 2. Зареєструйте виконавець
```python
# src/tournament/tournament_manager.py
from src.executors.my_language_executor import MyLanguageExecutor

        self.executors = {
            'python': PythonExecutor(),
            'java': JavaExecutor(),
    'my_language': MyLanguageExecutor(),
        }
```

## Використання API

### Створення турніру
```bash
curl -X POST http://localhost:5252/api/tournaments \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Tournament",
    "game_type": "simple_game",
    "bots": [
      {
        "name": "Bot 1",
        "author": "Developer",
        "language": "python",
        "code": "class MyBot: ..."
      }
    ]
  }'
```

### Запуск турніру
```bash
curl -X POST http://localhost:5252/api/tournaments/1/run
```

### Отримання результатів
```bash
curl http://localhost:5252/api/tournaments/1/results
```

## Тестування

### Приклади з директорії `examples/`
```bash
python examples/run_test_tournaments.py
```

### Перевірка окремої гри
```bash
python examples/manual_test_tournaments.py
```

### Кастомний сценарій
```python
from examples.test_tournaments import BASIC_PYTHON_TOURNAMENT
from src.tournament.tournament_manager import TournamentManagerImpl

tm = TournamentManagerImpl(db_session)

tournament_id = tm.create_tournament(
    "Test Tournament",
    "simple_game",
    BASIC_PYTHON_TOURNAMENT['bots']
)

results = tm.run_tournament(tournament_id)
print(f"Переможець: {results['winner']}")
print(f"Очки: {results['scores']}")
```

## Налагодження

### Увімкнення `debug`
```python
# main.py
app.run(host='0.0.0.0', port=5252, debug=True)
```

### Де шукати логи
- термінал із Flask — повідомлення про ініціалізацію, дії ботів, помилки;
- браузерна консоль — JavaScript/мережеві збої;
- вкладка Network — тіла запитів/відповідей.

### Часті проблеми
1. Помилки коду ботів (немає необхідних методів).
2. Некоректна реалізація рушія (не оновлюється стан, не завершується гра).
3. Невірні виклики API (URL, заголовки, тіло).
4. Питання з БД (недоступний файл, конфігурація `DATABASE_URL`).

## Рекомендації з продуктивності

### Боти
- використовуйте ефективні структури даних;
- завершуйте обчислення якомога швидше;
- уникайте глобального стану, що накопичується між матчами.

### Ігрові рушії
- кешуйте повторювані розрахунки;
- готуйте дані для реплеїв у міру виконання, без копіювання зайвого;
- очищайте `self.replay_data` та метрики після гри.

### База даних
- додавайте індекси для часто використовуваних колонок;
- використовуйте пакетні операції при масовому створенні записів;
- застосовуйте connection pooling.

## Безпека

### Код ботів
- перевіряйте вхідні дані, не довіряйте користувацькому вводу;
- опрацьовуйте винятки без витоку чутливої інформації;
- дотримуйтеся лімітів часу та памʼяті у контейнері.

### API
- санітизуйте всі запити;
- обмежуйте кількість звернень (rate limiting);
- не повертаєте стек-трейс у відповідях клієнту.

## Корисні ресурси

- `ARCHITECTURE.md` — архітектурний огляд;
- `GAME_DEVELOPMENT_GUIDE.md` — розробка ігор;
- директорія `examples/` — готові боти й конфігурації;
- Issues/Discussions у репозиторії — питання, бага-репорти, пропозиції.

---

Користуйтесь цим посібником як чеклістом під час додавання нових ботів, ігор чи мов. Для детальнішого опису внутрішньої будови звертайтесь до `ARCHITECTURE.md`.
