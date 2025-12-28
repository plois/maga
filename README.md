# Платформа турнірів AI-ботів

Масштабована платформа для запуску турнірів ботів із підтримкою кількох мов програмування та різних типів ігор.

## Можливості

- **Підтримка кількох мов**: Python і Java (легко доповнюється)
- **Масштабована архітектура**: модульний дизайн для додавання ігор і мов
- **Веб-інтерфейс**: зручний UI для створення турнірів і перегляду результатів
- **Система ігрових рушіїв**: підключувані рушії для різних режимів
- **Реплеї**: збереження та перегляд повторів
- **Менеджмент турнірів**: створення, запуск і адміністрування змагань

## Швидкий старт

### Необхідні інструменти

- Python 3.8+
- Docker (для запуску Java-ботів)
- pip

### Встановлення

1. **Клонування репозиторію**
   ```bash
   git clone <repository-url>
   cd dpl
   ```

2. **Створення віртуального середовища**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

3. **Встановлення залежностей**
   ```bash
   pip install -r requirements.txt
   ```

4. **Запуск застосунку**
   ```bash
   python main.py
   ```

5. **Відкрийте браузер**
   Перейдіть за адресою `http://localhost:5252`

## Документація

- **[ARCHITECTURE.md](ARCHITECTURE.md)** — детальний опис архітектури
- **[DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md)** — гайд для розробників з прикладами
- **[GAME_DEVELOPMENT_GUIDE.md](GAME_DEVELOPMENT_GUIDE.md)** — поради щодо розробки ігор, правила й інтерфейси
- **[THESIS_DESCRIPTION.md](THESIS_DESCRIPTION.md)** — опис дипломної роботи (українською)
- **[THESIS_STRUCTURE.md](THESIS_STRUCTURE.md)** — структура дипломної (українською)
- **[API Documentation](#api-endpoints)** — REST API та способи використання

## Архітектура

### Основні компоненти

```
src/
├── core/                 # Core interfaces and models
│   ├── interfaces.py     # Abstract base classes
│   └── models.py        # Database models
├── executors/           # Bot execution engines
│   ├── python_executor.py
│   └── java_executor.py
├── games/               # Game engines
│   └── simple_game.py
├── tournament/          # Tournament management
│   └── tournament_manager.py
└── api/                 # Web API
    └── app.py
```

### Ключові інтерфейси

- **BotInterface**: контракт для всіх реалізацій ботів
- **GameEngine**: абстрактна база для ігрових рушіїв
- **BotExecutor**: відповідає за запуск ботів на певній мові
- **TournamentManager**: керує життєвим циклом турніру

## Створення ботів

### Приклад Python-бота

```python
class MyBot:
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
        # Ініціалізуємо бота
    
    def get_action(self, observation):
        # Обробляємо спостереження й повертаємо дію
        return {
            'action_type': 'move',
            'parameters': {'direction': 'up'}
        }
    
    def cleanup(self):
        # Прибираємо ресурси
        pass
```

### Приклад Java-бота

```java
public class MyBot {
    public void initialize(String botId, Map<String, Object> gameConfig) {
        this.botId = botId;
        // Ініціалізуємо бота
    }
    
    public Map<String, Object> getAction(Map<String, Object> observation) {
        // Обробляємо спостереження й повертаємо дію
        Map<String, Object> action = new HashMap<>();
        action.put("action_type", "move");
        Map<String, Object> params = new HashMap<>();
        params.put("direction", "up");
        action.put("parameters", params);
        return action;
    }
    
    public void cleanup() {
        // Прибираємо ресурси
    }
}
```

## Типи ігор

### Simple Game

Покрокове змагання, де боти:
- рухаються по сітці 10×10;
- збирають жетони задля очок;
- можуть атакувати суперників;
- намагаються максимізувати рахунок.

**Доступні дії:**
- `move` — рух у напрямку (up, down, left, right);
- `collect` — підбір предмета;
- `attack` — атака сусіднього бота;
- `wait` — пропустити хід.

## API

- `GET /api/tournaments` — список турнірів;
- `POST /api/tournaments` — створити турнір;
- `POST /api/tournaments/{id}/run` — запустити турнір;
- `GET /api/tournaments/{id}/status` — стан турніру;
- `GET /api/tournaments/{id}/results` — результати.

## Додавання нових типів ігор

1. Створіть клас рушія, наслідуючи `GameEngine`.
2. Реалізуйте всі абстрактні методи.
3. Зареєструйте гру в менеджері турнірів.
4. Оновіть UI, щоб обрати новий режим.

## Додавання нових мов програмування

1. Створіть виконавець, наслідуючи `BotExecutor`.
2. Реалізуйте логіку запуску ботів цією мовою.
3. Додайте виконавець у менеджер турнірів.
4. Оновіть UI для вибору мови.

## Розробка

### Структура проєкту

```
dpl/
├── src/                 # Source code
├── templates/           # Web UI templates
├── examples/           # Sample bot implementations
├── requirements.txt    # Python dependencies
├── main.py            # Application entry point
└── README.md          # This file
```

### База даних

За замовчуванням використовується SQLite (можна змінити через `DATABASE_URL`). Схема БД створюється автоматично під час першого запуску.

### Підтримка Docker

Java-боти виконуються в Docker-контейнерах для безпеки та ізоляції. Переконайтеся, що Docker встановлено й запущено.

## Контрибуції

1. Зробіть fork репозиторію.
2. Створіть гілку для фічі.
3. Внесіть зміни.
4. Додайте тести (за потреби).
5. Надішліть pull request.

## Підтримка

Питання та пропозиції надсилайте через Issues у репозиторії.
