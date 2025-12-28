"""
Базові інтерфейси платформи турнірів ботів.
Описують контракти для рушіїв і реалізацій ботів.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass
from enum import Enum


class GameState(Enum):
    """Поточний стан гри."""
    WAITING = "waiting"
    RUNNING = "running"
    FINISHED = "finished"
    ERROR = "error"


@dataclass
class GameObservation:
    """Набір даних, які бот отримує перед ходом."""
    game_state: Dict[str, Any]
    turn_number: int
    player_id: str
    available_actions: List[str]
    metadata: Dict[str, Any] = None


@dataclass
class BotAction:
    """Дія, яку повернув бот."""
    action_type: str
    parameters: Dict[str, Any]
    bot_id: str
    turn_number: int
    timestamp: float


@dataclass
class GameResult:
    """Підсумок зіграної партії."""
    winner: Optional[str]
    scores: Dict[str, float]
    game_duration: float
    total_turns: int
    replay_data: List[Dict[str, Any]]
    metadata: Dict[str, Any] = None


class BotInterface(ABC):
    """
    Абстрактна база для всіх реалізацій ботів.
    Кожний виконавець мови має надати свою імплементацію.
    """
    
    @abstractmethod
    def initialize(self, bot_id: str, game_config: Dict[str, Any]) -> None:
        """Ініціалізувати бота конфігом гри."""
        pass
    
    @abstractmethod
    def get_action(self, observation: GameObservation) -> BotAction:
        """Повернути дію на основі спостереження."""
        pass
    
    @abstractmethod
    def cleanup(self) -> None:
        """Прибрати ресурси після завершення гри."""
        pass


class GameEngine(ABC):
    """
    Абстрактна база для всіх ігрових рушіїв.
    Кожен тип гри реалізує ці методи.
    """
    
    @abstractmethod
    def initialize_game(self, bot_configs: List[Dict[str, Any]]) -> str:
        """Створити та ініціалізувати гру з переданими конфігами ботів."""
        pass
    
    @abstractmethod
    def get_observation(self, bot_id: str) -> GameObservation:
        """Повернути спостереження для конкретного бота."""
        pass
    
    @abstractmethod
    def apply_action(self, action: BotAction) -> bool:
        """Застосувати дію бота до стану гри."""
        pass
    
    @abstractmethod
    def is_game_finished(self) -> bool:
        """Чи завершено гру."""
        pass
    
    @abstractmethod
    def get_game_result(self) -> GameResult:
        """Повернути фінальний результат."""
        pass
    
    @abstractmethod
    def get_game_state(self) -> GameState:
        """Поточний статус гри."""
        pass


class BotExecutor(ABC):
    """
    Абстракція для виконавців ботів різних мов.
    """
    
    @abstractmethod
    def validate_code(self, code: str) -> bool:
        """Перевірити синтаксис коду бота."""
        pass
    
    @abstractmethod
    def create_bot_instance(self, code: str, bot_id: str) -> BotInterface:
        """Створити інстанс бота з коду."""
        pass
    
    @abstractmethod
    def get_supported_language(self) -> str:
        """Повернути мову, яку підтримує виконавець."""
        pass


class TournamentManager(ABC):
    """
    Абстракція для менеджера турнірів.
    """
    
    @abstractmethod
    def create_tournament(self, name: str, game_type: str, bot_configs: List[Dict[str, Any]]) -> str:
        """Створити новий турнір."""
        pass
    
    @abstractmethod
    def run_tournament(self, tournament_id: str) -> Dict[str, Any]:
        """Запустити турнір і повернути результати."""
        pass
    
    @abstractmethod
    def get_tournament_status(self, tournament_id: str) -> Dict[str, Any]:
        """Повернути поточний стан турніру."""
        pass
    
    @abstractmethod
    def get_tournament_results(self, tournament_id: str) -> Dict[str, Any]:
        """Повернути результати завершеного турніру."""
        pass
