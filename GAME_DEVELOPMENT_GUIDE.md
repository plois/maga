# Посібник з розробки ігор

Цей документ пояснює, як створювати та інтегрувати нові ігрові рушії в платформу турнірів. Тут зібрані правила наявних ігор, рекомендації з реалізації та тестування, а також типові помилки, яких варто уникати.

## Зміст

1. [Інтерфейс ігрового рушія](#інтерфейс-ігрового-рушія)
2. [Робочий процес розробки](#робочий-процес-розробки)
3. [Simple Game](#simple-game)
4. [Fighting Game](#fighting-game)
5. [Створення нової гри](#створення-нової-гри)
6. [Стан гри та реплеї](#стан-гри-та-реплеї)
7. [Взаємодія ботів](#взаємодія-ботів)
8. [Тестування](#тестування)
9. [Рекомендації](#рекомендації)
10. [Типові помилки](#типові-помилки)

## Інтерфейс ігрового рушія

Гра наслідує `GameEngine` із `src/core/interfaces.py`. Необхідно реалізувати методи:

- `initialize_game(bot_configs)` — готує гру та повертає ID;
- `get_observation(bot_id)` — формує спостереження для конкретного бота;
- `apply_action(action)` — застосовує дію та оновлює стан;
- `is_game_finished()` — повідомляє про завершення;
- `get_game_result()` — повертає результат (`GameResult`);
- `advance_turn()` — викликається після дій усіх ботів.

Допоміжні класи (`GameObservation`, `BotAction`, `GameResult`) описують стандартні структури даних, які варто використовувати без змін: це гарантує сумісність із менеджером турнірів та фронтендом.

## Робочий процес розробки

1. **Проєктування**
   - опишіть правила, умови перемоги та обмеження;
   - спроєктуйте структуру стану (поле, предмети, характеристики ботів);
   - визначте перелік дій та параметрів.
2. **Реалізація**
   - створіть клас у `src/games/`, наслідуючи `GameEngine`;
   - збережіть мінімальний стан у `self.game_state`;
   - реалізуйте `_process_action` із приватними обробниками (`_handle_move`, `_handle_attack` тощо);
   - додавайте записи до реплеїв та деталізованих кроків.
3. **Тестування**
   - юніт-тести для компонентів;
   - інтеграційні запуски з ботами з `examples/test_tournaments.py`;
   - тести на стійкість (кілька матчів поспіль).
4. **Інтеграція**
   - додайте рушій у `TournamentManager.game_engines`;
   - оновіть шаблони турнірів та фронтенд (легенда, опис, легенда поля);
   - задокументуйте правила в README/доках.

## Simple Game

**Суть:** боти змагаються на полі 10×10, збираючи жетони. Перемагає той, хто набрав найбільше очок. Гра завершується після 100 ходів або коли жетони закінчились.

**Дії:**

- `move` — переміститися на клітинку в одному з чотирьох напрямків;
- `collect` — підняти предмет, якщо він під ботом;
- `attack` — атакувати сусіднього бота, завдаючи 20 шкоди;
- `wait` — пропустити хід (зручно для позиціонування).

**Рекомендації з реалізації:**

- поле, позиції ботів, предмети та рахунки зберігайте в `self.game_state`;
- під час ініціалізації генеруйте предмети випадково (уникайте дублювань координат);
- `_handle_move` має перевіряти межі поля й колізії;
- `_handle_collect` оновлює рахунок і видаляє предмет зі списку;
- `get_game_result` зручно будувати через базову суму очок мінус штрафи (наприклад, за невдалі дії).

## Fighting Game

**Суть:** боти бʼються на арені 15×15 із перешкодами, підсилювачами та різною зброєю. Перемагає останній живий або той, у кого більше здоровʼя після 200 ходів.

**Властивості:**

- здоровʼя й енергія (потрібні для атак і спецздібностей);
+- броня (зменшує шкоду та поступово спадає);
- поточна зброя (кулак, меч, лук, посох із різними дальностями та витратами енергії).

**Типові дії:**

- `move` — пересування з урахуванням перешкод;
- `attack` / `special_attack` — атака з перевіркою дальності та наявності енергії;
- `defend` — тимчасове підвищення броні;
- `use_power_up` — активація бонусів на полі;
- `wait` — відпочинок і регенерація енергії.

## Створення нової гри

1. Створіть файл у `src/games/`, опишіть клас-рушій.
2. Задайте структуру стану (`board_size`, `items`, `bot_positions`, тощо).
3. Реалізуйте обробники для кожного типу дій.
4. Додайте журнал кроків (`_add_detailed_step_from_action`) для зручного відображення в UI.
5. Зареєструйте гру в `tournament_manager.py`, додайте шаблон турніру та опис у фронтенді (`static/js/games/...`).

## Стан гри та реплеї

- `self.replay_data` — знімки стану після кожного ходу; використовуються в UI для відтворення.
- `self.detailed_steps` — тексти для секції “Ходи та дії”.
- `_record_action` привʼязує дії до конкретного знімка, щоб реплей знав, хто що зробив на цьому кроці.

## Взаємодія ботів

- Обмежуйте видимість (наприклад, радіус у Simple Game або довжина огляду в Fighting Game) — це робить стратегії різноманітнішими.
- Не передавайте зайвих даних у спостереження (координати всіх предметів, якщо за правилами бот не має їх бачити).
- Вказуйте доступні дії в `available_actions`, щоб бот міг розуміти свій набір у конкретному режимі.

## Тестування

1. **Юніт-тести** — перевіряйте окремі обробники дій та допоміжні функції.
2. **Інтеграційні сценарії** — використовуйте готові конфігурації з `examples/test_tournaments.py`.
3. **Тести на стійкість** — проганяйте кілька матчів поспіль, очищайте стан між ними та стежте за таймерами/штрафами.

## Рекомендації

- Розділяйте логіку: `_process_action` тільки визначає тип дії, а всі перевірки виконують `_handle_*` методи.
- Використовуйте `copy.deepcopy` при збереженні стану для реплеїв.
- Не забувайте про штрафи/метрики (`bot_metrics`), вони корисні для тай-брейків і UI.
- Якщо гра має нестандартні умови перемоги — збережіть їх у метаданих результату, щоб фронтенд міг відобразити пояснення.

## Типові помилки

- відсутність обробки некоректних параметрів дій (наприклад, рух за межі поля);
- забуті скидання стану в `initialize_game`, що призводить до витоку даних між матчами;
- відсутність запису в `replay_data`, через що інтерфейс не може відтворити гру;
- непослідовне оновлення `bot_metrics`, що ускладнює підрахунок штрафів і статистики.

Дотримуйтесь цих рекомендацій, і гра легко інтегрується у веб-інтерфейс платформи та працюватиме стабільно як у локальних тестах, так і в реальних турнірах.

```python
from abc import ABC, abstractmethod
from typing import Dict, List, Any
from enum import Enum

class GameState(Enum):
    WAITING = "waiting"
    RUNNING = "running"
    FINISHED = "finished"
    ERROR = "error"

class GameEngine(ABC):
    """Abstract base class for all game engines."""
    
    @abstractmethod
    def initialize_game(self, bot_configs: List[Dict[str, Any]]) -> str:
        """
        Initialize a new game with the given bot configurations.
        
        Args:
            bot_configs: List of bot configuration dictionaries
            
        Returns:
            str: Unique game ID
        """
        pass
    
    @abstractmethod
    def get_observation(self, bot_id: str) -> GameObservation:
        """
        Get the current observation for a specific bot.
        
        Args:
            bot_id: Unique identifier for the bot
            
        Returns:
            GameObservation: Current game state visible to the bot
        """
        pass
    
    @abstractmethod
    def apply_action(self, action: BotAction) -> bool:
        """
        Apply a bot's action to the game state.
        
        Args:
            action: Bot action to apply
            
        Returns:
            bool: True if action was successful, False otherwise
        """
        pass
    
    @abstractmethod
    def is_game_finished(self) -> bool:
        """
        Check if the game has finished.
        
        Returns:
            bool: True if game is finished, False otherwise
        """
        pass
    
    @abstractmethod
    def get_game_result(self) -> GameResult:
        """
        Get the final result of the game.
        
        Returns:
            GameResult: Final game results including winner and scores
        """
        pass
    
    @abstractmethod
    def advance_turn(self):
        """
        Advance the game to the next turn.
        This method is called after all bots have taken their actions.
        """
        pass
```

### Supporting Classes

#### GameObservation
```python
@dataclass
class GameObservation:
    game_state: Dict[str, Any]  # Game state visible to the bot
    turn_number: int            # Current turn number
    player_id: str              # Bot's unique identifier
    available_actions: List[str] # List of available actions
    metadata: Dict[str, Any]    # Additional game-specific metadata
```

#### BotAction
```python
@dataclass
class BotAction:
    bot_id: str                 # Bot's unique identifier
    action_type: str            # Type of action (move, attack, etc.)
    parameters: Dict[str, Any]  # Action-specific parameters
```

#### GameResult
```python
@dataclass
class GameResult:
    winner: str                 # ID of the winning bot
    scores: Dict[str, float]    # Final scores for all bots
    game_duration: float        # Game duration in seconds
    total_turns: int            # Total number of turns played
    replay_data: List[Dict]     # Game replay data for visualization
    metadata: Dict[str, Any]    # Additional game-specific metadata
```

## 🔄 Game Development Workflow

### 1. Design Phase
- **Define Game Rules**: What are the objectives, mechanics, and win conditions?
- **Design Game State**: What data structures represent the game world?
- **Plan Bot Actions**: What actions can bots take and what parameters do they need?
- **Consider Turn Structure**: How do turns work and when does the game end?

### 2. Implementation Phase
- **Create Game Class**: Implement the `GameEngine` interface
- **Define Game State**: Create data structures for game world
- **Implement Actions**: Handle all possible bot actions
- **Add Validation**: Ensure game rules are enforced
- **Create Replay Data**: Generate data for visualization

### 3. Testing Phase
- **Unit Tests**: Test individual game mechanics
- **Integration Tests**: Test with actual bots
- **Edge Cases**: Test boundary conditions and error cases
- **Performance Tests**: Ensure game runs efficiently

### 4. Integration Phase
- **Register Game**: Add to `TournamentManager.game_engines`
- **Update UI**: Add game type to web interface
- **Create Templates**: Add tournament templates
- **Documentation**: Document game rules and mechanics

## 🎯 Simple Game Rules & Implementation

### Game Overview
The Simple Game is a collection-based competitive game where bots compete to gather items and score points on a grid-based board.

### Game Rules

#### Objective
- **Primary Goal**: Collect items to score points
- **Win Condition**: Bot with highest score when game ends
- **Game End**: Maximum turns reached (100) or all items collected

#### Game Board
- **Size**: 10x10 grid
- **Coordinates**: (0,0) to (9,9), where (0,0) is top-left
- **Items**: Randomly placed collectible items worth 10 points each
- **Initial Items**: 15-20 items placed randomly at game start

#### Bot Properties
- **Health**: 100 (can be reduced by attacks)
- **Position**: (x, y) coordinates on the board
- **Score**: Points accumulated from collecting items

#### Available Actions

##### Move
```python
{
    "action_type": "move",
    "parameters": {
        "direction": "up" | "down" | "left" | "right"
    }
}
```
- **Effect**: Move bot one cell in specified direction
- **Constraints**: Cannot move outside board boundaries
- **Energy Cost**: None

##### Collect
```python
{
    "action_type": "collect",
    "parameters": {}
}
```
- **Effect**: Collect item at current position
- **Requirements**: Must be standing on an item
- **Reward**: +10 points
- **Result**: Item is removed from board

##### Attack
```python
{
    "action_type": "attack",
    "parameters": {
        "target": "bot_id"
    }
}
```
- **Effect**: Attack another bot
- **Requirements**: Target must be adjacent (1 cell away)
- **Damage**: 20 health points
- **Range**: Adjacent cells only

##### Wait
```python
{
    "action_type": "wait",
    "parameters": {}
}
```
- **Effect**: Do nothing for this turn
- **Use Case**: Strategic positioning or when no other actions are beneficial

#### Turn Structure
1. **Action Phase**: All bots submit actions simultaneously
2. **Resolution Phase**: Actions are processed in random order
3. **Update Phase**: Game state is updated (items respawn, etc.)
4. **Advance Turn**: Turn counter increments

#### Game End Conditions
- **Maximum Turns**: Game ends after 100 turns
- **All Items Collected**: Game ends when no items remain
- **Bot Elimination**: Game continues even if bots are eliminated

#### Scoring System
- **Item Collection**: +10 points per item
- **Survival Bonus**: +5 points for surviving to game end
- **Final Score**: Total points accumulated

### Implementation Details

#### Game State Structure
```python
self.game_state = {
    'board_size': 10,
    'items': [
        {'x': 3, 'y': 7, 'type': 'coin'},
        {'x': 8, 'y': 2, 'type': 'gem'},
        # ... more items
    ],
    'bot_positions': {
        'bot_0': {'x': 0, 'y': 0},
        'bot_1': {'x': 9, 'y': 9}
    },
    'bot_scores': {
        'bot_0': 0,
        'bot_1': 0
    },
    'bot_health': {
        'bot_0': 100,
        'bot_1': 100
    }
}
```

#### Observation Format
```python
observation = {
    'my_position': {'x': 5, 'y': 5},
    'board_size': 10,
    'items': [
        {'x': 3, 'y': 7, 'type': 'coin'},
        {'x': 8, 'y': 2, 'type': 'gem'}
    ],
    'other_bots': [
        {'id': 'bot_1', 'position': {'x': 2, 'y': 3}, 'health': 80}
    ],
    'turn_number': 1,
    'player_id': 'bot_0',
    'available_actions': ['move', 'collect', 'attack', 'wait']
}
```

#### Detailed Steps Tracking
```python
def _add_detailed_step_from_action(self, bot_id: str, action: BotAction):
    """Record detailed step for Simple Game actions."""
    if action.action_type == 'move':
        description = f"{bot_id} moved {action.parameters['direction']}"
        details = {
            'bot_id': bot_id,
            'action': 'move',
            'direction': action.parameters['direction'],
            'new_position': self.game_state['bot_positions'][bot_id]
        }
    elif action.action_type == 'collect':
        description = f"{bot_id} collected item"
        details = {
            'bot_id': bot_id,
            'action': 'collect',
            'position': self.game_state['bot_positions'][bot_id],
            'score_gained': 10
        }
    # ... handle other actions
    
    self._add_detailed_step(description, details)
```

## ⚔️ Fighting Game Rules & Implementation

### Game Overview
The Fighting Game is a combat-based competitive game where bots battle in an arena with weapons, power-ups, and tactical positioning.

### Game Rules

#### Objective
- **Primary Goal**: Defeat other bots or survive with highest health
- **Win Condition**: Last bot standing or highest health when game ends
- **Game End**: Maximum turns reached (200) or only one bot remains

#### Game Arena
- **Size**: 15x15 grid
- **Coordinates**: (0,0) to (14,14), where (0,0) is top-left
- **Obstacles**: Randomly placed obstacles that block movement
- **Power-ups**: Randomly spawned power-ups for health, energy, armor, weapons

#### Bot Properties
- **Health**: 100 (game ends if reaches 0)
- **Energy**: 100 (required for actions, regenerates over time)
- **Armor**: 0-10 (reduces incoming damage, decays over time)
- **Weapon**: Current weapon (fist, sword, bow, staff)
- **Position**: (x, y) coordinates on the arena

#### Weapons System

##### Fist (Default)
- **Damage**: 15
- **Range**: 1 (adjacent cells)
- **Energy Cost**: 5
- **Special**: No special effects

##### Sword
- **Damage**: 25
- **Range**: 1 (adjacent cells)
- **Energy Cost**: 8
- **Special**: Can attack diagonally

##### Bow
- **Damage**: 20
- **Range**: 3 (line of sight)
- **Energy Cost**: 10
- **Special**: Ranged attack, blocked by obstacles

##### Staff
- **Damage**: 30
- **Range**: 2 (area effect)
- **Energy Cost**: 15
- **Special**: Can hit multiple targets

#### Available Actions

##### Move
```python
{
    "action_type": "move",
    "parameters": {
        "direction": "up" | "down" | "left" | "right"
    }
}
```
- **Effect**: Move bot one cell in specified direction
- **Constraints**: Cannot move through obstacles or other bots
- **Energy Cost**: 2

##### Attack
```python
{
    "action_type": "attack",
    "parameters": {
        "target": "bot_id",
        "direction": "up" | "down" | "left" | "right" | "diagonal"
    }
}
```
- **Effect**: Attack target bot with current weapon
- **Requirements**: Target must be in weapon range and line of sight
- **Damage**: Weapon damage reduced by target's armor
- **Energy Cost**: Weapon-specific energy cost

##### Defend
```python
{
    "action_type": "defend",
    "parameters": {}
}
```
- **Effect**: Increase armor by 2 for next turn
- **Duration**: 1 turn
- **Energy Cost**: 3

##### Use Power-up
```python
{
    "action_type": "use_power_up",
    "parameters": {
        "type": "health" | "energy" | "armor" | "weapon"
    }
}
```
- **Effect**: Use power-up at current position
- **Requirements**: Must be standing on power-up
- **Benefits**: 
  - Health: +25 health
  - Energy: +30 energy
  - Armor: +3 armor
  - Weapon: Upgrade to next weapon tier

##### Wait
```python
{
    "action_type": "wait",
    "parameters": {}
}
```
- **Effect**: Do nothing, regenerate 5 energy
- **Use Case**: Energy management or strategic positioning

#### Turn Structure
1. **Action Phase**: All bots submit actions simultaneously
2. **Resolution Phase**: Actions are processed in random order
3. **Combat Phase**: Attacks are resolved with damage calculations
4. **Update Phase**: Energy regeneration, armor decay, power-up spawning
5. **Advance Turn**: Turn counter increments

#### Combat System
- **Damage Calculation**: `damage = weapon_damage - target_armor`
- **Minimum Damage**: Always at least 1 damage
- **Armor Decay**: Armor reduces by 1 each turn
- **Energy Regeneration**: +5 energy per turn (up to maximum)

#### Game End Conditions
- **Bot Elimination**: Game ends when only one bot remains
- **Maximum Turns**: Game ends after 200 turns
- **Health Depletion**: Bot is eliminated when health reaches 0

#### Scoring System
- **Health Score**: Current health points
- **Energy Score**: Current energy × 0.5
- **Survival Bonus**: +50 points for surviving to game end
- **Final Score**: Health + Energy + Survival Bonus

### Implementation Details

#### Game State Structure
```python
self.game_state = {
    'arena_size': 15,
    'bot_positions': {
        'bot_0': {'x': 2, 'y': 2},
        'bot_1': {'x': 12, 'y': 12}
    },
    'bot_health': {
        'bot_0': 100,
        'bot_1': 100
    },
    'bot_energy': {
        'bot_0': 100,
        'bot_1': 100
    },
    'bot_armor': {
        'bot_0': 0,
        'bot_1': 0
    },
    'bot_weapons': {
        'bot_0': 'fist',
        'bot_1': 'fist'
    },
    'power_ups': [
        {'position': {'x': 7, 'y': 7}, 'type': 'health'},
        {'position': {'x': 3, 'y': 11}, 'type': 'weapon'}
    ],
    'obstacles': [
        {'position': {'x': 5, 'y': 5}, 'type': 'rock'},
        {'position': {'x': 10, 'y': 8}, 'type': 'wall'}
    ]
}
```

#### Observation Format
```python
observation = {
    'my_position': {'x': 2, 'y': 2},
    'my_health': 100,
    'my_energy': 100,
    'my_armor': 0,
    'my_weapon': 'fist',
    'arena_size': 15,
    'other_bots': [
        {
            'id': 'bot_1',
            'position': {'x': 12, 'y': 12},
            'health': 80,
            'energy': 90,
            'armor': 2,
            'weapon': 'sword'
        }
    ],
    'power_ups': [
        {'position': {'x': 7, 'y': 7}, 'type': 'health'},
        {'position': {'x': 3, 'y': 11}, 'type': 'weapon'}
    ],
    'obstacles': [
        {'position': {'x': 5, 'y': 5}, 'type': 'rock'},
        {'position': {'x': 10, 'y': 8}, 'type': 'wall'}
    ],
    'turn_number': 1,
    'player_id': 'bot_0',
    'available_actions': ['move', 'attack', 'defend', 'use_power_up', 'wait']
}
```

#### Detailed Steps Tracking
```python
def _add_detailed_step_from_action(self, bot_id: str, action: BotAction):
    """Record detailed step for Fighting Game actions."""
    if action.action_type == 'attack':
        target = action.parameters.get('target', 'unknown')
        weapon = self.game_state['bot_weapons'][bot_id]
        damage = self._calculate_damage(bot_id, target, weapon)
        
        description = f"{bot_id} attacked {target} with {weapon} for {damage} damage"
        details = {
            'bot_id': bot_id,
            'action': 'attack',
            'target': target,
            'weapon': weapon,
            'damage': damage,
            'target_health_after': self.game_state['bot_health'][target]
        }
    elif action.action_type == 'use_power_up':
        power_up_type = action.parameters.get('type', 'unknown')
        description = f"{bot_id} used {power_up_type} power-up"
        details = {
            'bot_id': bot_id,
            'action': 'use_power_up',
            'type': power_up_type,
            'position': self.game_state['bot_positions'][bot_id]
        }
    # ... handle other actions
    
    self._add_detailed_step(description, details)
```

## 🎮 Creating New Games

### Step-by-Step Guide

#### 1. Create Game File
```python
# src/games/my_new_game.py
from src.core.interfaces import GameEngine, GameState, GameObservation, BotAction, GameResult
import random
import time
from typing import Dict, List, Any

class MyNewGame(GameEngine):
    def __init__(self):
        self.game_id = None
        self.bots = {}
        self.game_state = {}
        self.turn_number = 0
        self.max_turns = 50
        self.current_state = GameState.WAITING
        self.start_time = None
        self.replay_data = []
        self.detailed_steps = []
    
    def initialize_game(self, bot_configs: List[Dict[str, Any]]) -> str:
        """Initialize the game with bot configurations."""
        self.game_id = f"game_{int(time.time())}"
        self.turn_number = 0
        self.current_state = GameState.RUNNING
        self.start_time = time.time()
        self.replay_data = []
        self.detailed_steps = []
        
        # Initialize game state
        self.game_state = {
            'board_size': 8,
            'bot_positions': {},
            'bot_scores': {},
            # Add your game-specific state here
        }
        
        # Initialize bots
        for i, bot_config in enumerate(bot_configs):
            bot_id = f"bot_{i}"
            self.bots[bot_id] = bot_config
            self.game_state['bot_positions'][bot_id] = {'x': i, 'y': 0}
            self.game_state['bot_scores'][bot_id] = 0
        
        # Record initial state
        self._record_game_state()
        self._add_detailed_step("Game initialized", {
            'bots': list(self.bots.keys()),
            'board_size': self.game_state['board_size']
        })
        
        return self.game_id
    
    def get_observation(self, bot_id: str) -> GameObservation:
        """Get observation for a specific bot."""
        if bot_id not in self.bots:
            raise ValueError(f"Bot {bot_id} not found in game")
        
        # Create bot-specific observation
        observation = GameObservation(
            game_state=self._get_visible_state(bot_id),
            turn_number=self.turn_number,
            player_id=bot_id,
            available_actions=['move', 'action1', 'action2', 'wait'],
            metadata={
                'board_size': self.game_state['board_size'],
                'max_turns': self.max_turns
            }
        )
        
        return observation
    
    def apply_action(self, action: BotAction) -> bool:
        """Apply a bot's action to the game state."""
        if self.current_state != GameState.RUNNING:
            return False
        
        bot_id = action.bot_id
        if bot_id not in self.bots:
            return False
        
        try:
            # Process the action
            success = self._process_action(bot_id, action)
            
            # Record the action in replay
            self._record_action(bot_id, action, success)
            
            # Record detailed step
            if success:
                self._add_detailed_step_from_action(bot_id, action)
            
            # Check if game should end
            if self._should_end_game():
                self.current_state = GameState.FINISHED
            
            return success
            
        except Exception as e:
            print(f"Error processing action for {bot_id}: {e}")
            return False
    
    def is_game_finished(self) -> bool:
        """Check if the game has finished."""
        return self.current_state == GameState.FINISHED
    
    def get_game_result(self) -> GameResult:
        """Get the final result of the game."""
        if not self.is_game_finished():
            raise RuntimeError("Game is not finished yet")
        
        # Validate that the game has meaningful progression
        if len(self.detailed_steps) < 2:
            raise RuntimeError("Game finished with insufficient step data")
        
        action_steps = [step for step in self.detailed_steps if step['description'] != 'Game initialized']
        if len(action_steps) == 0:
            raise RuntimeError("Game finished with no bot actions")
        
        # Determine winner
        scores = self.game_state['bot_scores']
        winner = max(scores.keys(), key=lambda k: scores[k]) if scores else None
        
        # Calculate game duration
        duration = time.time() - self.start_time if self.start_time else 0
        
        return GameResult(
            winner=winner,
            scores=scores.copy(),
            game_duration=duration,
            total_turns=self.turn_number,
            replay_data=self.replay_data.copy(),
            metadata={
                'game_type': 'my_new_game',
                'max_turns': self.max_turns,
                'detailed_steps': self.detailed_steps.copy(),
                'final_scores': scores.copy()
            }
        )
    
    def advance_turn(self):
        """Advance to the next turn."""
        if self.current_state == GameState.RUNNING:
            self.turn_number += 1
            self._record_game_state()
    
    # Helper methods
    def _get_visible_state(self, bot_id: str) -> Dict[str, Any]:
        """Get game state visible to a specific bot."""
        return {
            'my_position': self.game_state['bot_positions'][bot_id],
            'board_size': self.game_state['board_size'],
            'turn_number': self.turn_number,
            'player_id': bot_id,
            # Add bot-specific visible information
        }
    
    def _process_action(self, bot_id: str, action: BotAction) -> bool:
        """Process a bot's action."""
        action_type = action.action_type
        parameters = action.parameters
        
        if action_type == 'move':
            return self._handle_move(bot_id, parameters)
        elif action_type == 'action1':
            return self._handle_action1(bot_id, parameters)
        elif action_type == 'action2':
            return self._handle_action2(bot_id, parameters)
        elif action_type == 'wait':
            return True  # Wait is always successful
        else:
            return False
    
    def _handle_move(self, bot_id: str, parameters: Dict[str, Any]) -> bool:
        """Handle move action."""
        direction = parameters.get('direction')
        current_pos = self.game_state['bot_positions'][bot_id]
        
        # Calculate new position
        new_pos = self._calculate_new_position(current_pos, direction)
        
        # Validate move
        if self._is_valid_position(new_pos):
            self.game_state['bot_positions'][bot_id] = new_pos
            return True
        
        return False
    
    def _handle_action1(self, bot_id: str, parameters: Dict[str, Any]) -> bool:
        """Handle custom action 1."""
        # Implement your action logic here
        return True
    
    def _handle_action2(self, bot_id: str, parameters: Dict[str, Any]) -> bool:
        """Handle custom action 2."""
        # Implement your action logic here
        return True
    
    def _calculate_new_position(self, current_pos: Dict[str, int], direction: str) -> Dict[str, int]:
        """Calculate new position based on direction."""
        new_pos = current_pos.copy()
        
        if direction == 'up':
            new_pos['y'] -= 1
        elif direction == 'down':
            new_pos['y'] += 1
        elif direction == 'left':
            new_pos['x'] -= 1
        elif direction == 'right':
            new_pos['x'] += 1
        
        return new_pos
    
    def _is_valid_position(self, position: Dict[str, int]) -> bool:
        """Check if position is valid."""
        board_size = self.game_state['board_size']
        return (0 <= position['x'] < board_size and 
                0 <= position['y'] < board_size)
    
    def _should_end_game(self) -> bool:
        """Check if game should end."""
        return (self.turn_number >= self.max_turns or
                self._check_win_condition())
    
    def _check_win_condition(self) -> bool:
        """Check if win condition is met."""
        # Implement your win condition logic
        return False
    
    def _record_game_state(self):
        """Record current game state for replay."""
        state_snapshot = {
            'turn': self.turn_number,
            'game_state': self.game_state.copy(),
            'timestamp': time.time()
        }
        self.replay_data.append(state_snapshot)
    
    def _record_action(self, bot_id: str, action: BotAction, success: bool):
        """Record an action for replay."""
        action_record = {
            'bot_id': bot_id,
            'action': {
                'action_type': action.action_type,
                'parameters': action.parameters
            },
            'success': success,
            'turn_number': self.turn_number,
            'timestamp': time.time()
        }
        
        if self.replay_data:
            self.replay_data[-1]['actions'] = self.replay_data[-1].get('actions', [])
            self.replay_data[-1]['actions'].append(action_record)
    
    def _add_detailed_step(self, description: str, details: Dict[str, Any]):
        """Add a detailed step to the game log."""
        step = {
            'turn': self.turn_number,
            'description': description,
            'details': details,
            'timestamp': time.time() - self.start_time if self.start_time else 0
        }
        self.detailed_steps.append(step)
    
    def _add_detailed_step_from_action(self, bot_id: str, action: BotAction):
        """Add a detailed step based on a bot action."""
        action_type = action.action_type
        parameters = action.parameters
        
        if action_type == 'move':
            direction = parameters.get('direction', 'unknown')
            description = f"{bot_id} moved {direction}"
            details = {
                'bot_id': bot_id,
                'action': 'move',
                'direction': direction,
                'new_position': self.game_state['bot_positions'][bot_id]
            }
        elif action_type == 'action1':
            description = f"{bot_id} performed action1"
            details = {
                'bot_id': bot_id,
                'action': 'action1',
                'parameters': parameters
            }
        # ... handle other actions
        
        self._add_detailed_step(description, details)
```

#### 2. Register Game Engine
```python
# src/tournament/tournament_manager.py
from src.games.my_new_game import MyNewGame

class TournamentManagerImpl(TournamentManager):
    def __init__(self, db_session):
        # ... existing code ...
        self.game_engines = {
            'simple_game': SimpleGame,
            'fighting_game': FightingGame,
            'my_new_game': MyNewGame  # Add your game
        }
```

#### 3. Update Web Interface
```html
<!-- templates/index.html -->
<select id="gameType" name="game_type" onchange="updateGameTypeDescription()">
    <option value="simple_game">Simple Game - Collection & Strategy</option>
    <option value="fighting_game">Fighting Game - Combat & Tactics</option>
    <option value="my_new_game">My New Game - Custom Mechanics</option>
</select>
```

#### 4. Add Tournament Template
```python
# src/api/app.py
@app.route('/api/tournament-templates', methods=['GET'])
def get_tournament_templates():
    templates = [
        # ... existing templates ...
        {
            'id': 'my_new_game_tournament',
            'name': 'My New Game Championship',
            'description': 'Custom game with unique mechanics',
            'game_type': 'my_new_game',
            'bot_count': 2,
            'languages': ['python'],
            'difficulty': 'intermediate'
        }
    ]
    return jsonify(templates)
```

## 🎯 Game State Management

### State Structure Design
- **Immutable Core**: Core game state should be immutable where possible
- **Mutable Updates**: Use copy-on-write for state updates
- **Validation**: Always validate state changes
- **Consistency**: Ensure state remains consistent after each action

### Replay Data Format
```python
replay_data = [
    {
        'turn': 0,
        'game_state': {
            'board_size': 10,
            'bot_positions': {'bot_0': {'x': 0, 'y': 0}},
            'items': [{'x': 5, 'y': 5, 'type': 'coin'}]
        },
        'actions': [
            {
                'bot_id': 'bot_0',
                'action': {'action_type': 'move', 'parameters': {'direction': 'right'}},
                'success': True,
                'turn_number': 0,
                'timestamp': 1234567890.123
            }
        ],
        'timestamp': 1234567890.123
    }
]
```

### Detailed Steps Format
```python
detailed_steps = [
    {
        'turn': 0,
        'description': 'Game initialized',
        'details': {
            'bots': ['bot_0', 'bot_1'],
            'board_size': 10
        },
        'timestamp': 0.0
    },
    {
        'turn': 0,
        'description': 'bot_0 moved right',
        'details': {
            'bot_id': 'bot_0',
            'action': 'move',
            'direction': 'right',
            'new_position': {'x': 1, 'y': 0}
        },
        'timestamp': 0.5
    }
]
```

## 🤖 Bot Interaction Patterns

### Observation Design
- **Relevant Information**: Only include information the bot needs
- **Consistent Format**: Use consistent data structures
- **Performance**: Minimize data transfer overhead
- **Security**: Don't expose internal game state

### Action Validation
- **Input Validation**: Validate all action parameters
- **Rule Enforcement**: Ensure actions follow game rules
- **Error Handling**: Provide meaningful error messages
- **Fallback Actions**: Handle invalid actions gracefully

### Turn Management
- **Simultaneous Actions**: All bots act simultaneously
- **Action Resolution**: Process actions in random order
- **State Updates**: Update game state after all actions
- **Turn Advancement**: Increment turn counter

## 🧪 Testing Your Game

### Unit Tests
```python
import unittest
from src.games.my_new_game import MyNewGame

class TestMyNewGame(unittest.TestCase):
    def setUp(self):
        self.game = MyNewGame()
        self.bot_configs = [
            {'name': 'Test Bot 1', 'author': 'Test', 'language': 'python', 'code': '...'},
            {'name': 'Test Bot 2', 'author': 'Test', 'language': 'python', 'code': '...'}
        ]
    
    def test_game_initialization(self):
        game_id = self.game.initialize_game(self.bot_configs)
        self.assertIsNotNone(game_id)
        self.assertEqual(len(self.game.bots), 2)
    
    def test_move_action(self):
        self.game.initialize_game(self.bot_configs)
        action = BotAction('bot_0', 'move', {'direction': 'right'})
        success = self.game.apply_action(action)
        self.assertTrue(success)
    
    def test_game_end_condition(self):
        self.game.initialize_game(self.bot_configs)
        self.game.turn_number = self.game.max_turns
        self.assertTrue(self.game._should_end_game())
```

### Integration Tests
```python
def test_full_game():
    """Test a complete game from start to finish."""
    from examples.test_tournaments import BASIC_PYTHON_TOURNAMENT
    from src.tournament.tournament_manager import TournamentManagerImpl
    
    # Create tournament manager
    tm = TournamentManagerImpl(db_session)
    
    # Create tournament
    tournament_id = tm.create_tournament(
        "Test Tournament",
        "my_new_game",
        BASIC_PYTHON_TOURNAMENT['bots']
    )
    
    # Run tournament
    results = tm.run_tournament(tournament_id)
    
    # Verify results
    assert 'winner' in results
    assert 'scores' in results
    assert 'detailed_steps' in results['metadata']
    assert len(results['metadata']['detailed_steps']) > 0
```

## ✅ Best Practices

### Game Design
- **Clear Rules**: Define clear, unambiguous game rules
- **Balanced Mechanics**: Ensure all actions have meaningful trade-offs
- **Interesting Decisions**: Provide multiple viable strategies
- **Reasonable Duration**: Games should complete in reasonable time

### Implementation
- **Error Handling**: Handle all possible error conditions
- **Performance**: Optimize for games with many turns
- **Memory Management**: Clean up resources properly
- **Logging**: Provide useful debugging information

### Testing
- **Comprehensive Coverage**: Test all game mechanics
- **Edge Cases**: Test boundary conditions
- **Performance**: Test with maximum bot count
- **Integration**: Test with real bot implementations

### Documentation
- **Clear Rules**: Document all game rules clearly
- **Examples**: Provide action examples
- **Bot Guide**: Help bot developers understand the game
- **API Reference**: Document all game interfaces

## ⚠️ Common Pitfalls

### Game Design Issues
- **Unclear Win Conditions**: Make win conditions explicit
- **Imbalanced Actions**: Ensure all actions are useful
- **Infinite Games**: Always have game end conditions
- **Deadlocks**: Avoid situations where bots can't act

### Implementation Issues
- **State Inconsistency**: Ensure state remains consistent
- **Memory Leaks**: Clean up game objects properly
- **Performance**: Avoid expensive operations in tight loops
- **Error Propagation**: Handle errors without crashing

### Testing Issues
- **Incomplete Testing**: Test all code paths
- **Flaky Tests**: Make tests deterministic
- **Slow Tests**: Optimize test performance
- **Missing Edge Cases**: Test boundary conditions

---

This guide provides everything needed to understand and extend the game system in the AI Bots Tournament Platform. For more information, refer to the existing game implementations and the main architecture documentation.
