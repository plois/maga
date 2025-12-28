"""
Проста покрокова гра: боти пересуваються полем та збирають жетони «Очки перемоги».
Основна мета — зібрати найбільше жетонів або зробити це ефективніше за суперників.
"""

import copy
import random
import time
from typing import Any, Dict, List

from src.core.interfaces import (
    BotAction,
    GameEngine,
    GameObservation,
    GameResult,
    GameState,
)


class SimpleGame(GameEngine):
    """Найпростіший рушій збору предметів у форматі «кожен сам за себе»."""

    BOARD_SIZE = 10
    MAX_TURNS = 100
    FAILURE_PENALTY = 0.1
    SLOW_ACTION_THRESHOLD = 0.2  # секунди
    SLOW_ACTION_PENALTY = 0.1

    def __init__(self):
        self._reset_runtime_state()
    
    def _reset_runtime_state(self) -> None:
        """Скидає ігровий контекст між запусками."""
        self.game_id = None
        self.bots: Dict[str, Dict[str, Any]] = {}
        self.turn_number = 0
        self.max_turns = self.MAX_TURNS
        self.current_state = GameState.WAITING
        self.start_time = None
        self.replay_data: List[Dict[str, Any]] = []
        self.detailed_steps: List[Dict[str, Any]] = []
        self.bot_metrics: Dict[str, Dict[str, Any]] = {}
        self.last_collect_gain: Dict[str, int] = {}
        self.game_state = self._create_empty_game_state()

    def _create_empty_game_state(self) -> Dict[str, Any]:
        """Створює початковий стан поля без ботів та предметів."""
        return {
            'board_size': self.BOARD_SIZE,
            'items': [],
            'bot_positions': {},
            'bot_scores': {},
            'bot_health': {}
        }

    def _initial_bot_metrics(self) -> Dict[str, Any]:
        """Стандартизований набір показників для будь-якого бота."""
        return {
            'total_execution_time': 0.0,
            'actions_count': 0,
            'successful_actions': 0,
            'failed_actions': 0,
            'errors_count': 0,
            'average_action_time': 0.0,
            'items_collected': 0,
            'distance_traveled': 0,
            'slow_actions': 0,
            'penalty_points': 0.0
        }

    def _update_average_time(self, bot_id: str) -> None:
        """Перераховує середній час реакції для конкретного бота."""
        metrics = self.bot_metrics[bot_id]
        if metrics['actions_count'] > 0:
            metrics['average_action_time'] = (
                metrics['total_execution_time'] / metrics['actions_count']
            )

    def initialize_game(self, bot_configs: List[Dict[str, Any]]) -> str:
        """Готує гру: розставляє ботів, генерує предмети та обнуляє показники."""
        self._reset_runtime_state()
        self.game_id = f"game_{int(time.time())}"
        self.current_state = GameState.RUNNING
        self.start_time = time.time()

        # Ініціалізуємо ботів
        for i, bot_config in enumerate(bot_configs):
            bot_id = f"bot_{i}"
            self.bots[bot_id] = bot_config
            self.game_state['bot_positions'][bot_id] = {
                'x': random.randint(0, self.BOARD_SIZE - 1),
                'y': random.randint(0, self.BOARD_SIZE - 1)
            }
            self.game_state['bot_scores'][bot_id] = 0
            self.game_state['bot_health'][bot_id] = 100

            self.bot_metrics[bot_id] = self._initial_bot_metrics()
            self.last_collect_gain[bot_id] = 0
        
        # Генеруємо випадкові предмети на полі (щонайменше один)
        self._generate_items(min_items=5, max_items=12)
        
        # Фіксуємо початковий стан (до першого ходу)
        self._record_game_state()
        self._add_detailed_step("Game initialized", {
            'bots': list(self.bots.keys()),
            'board_size': self.game_state['board_size'],
            'initial_positions': self.game_state['bot_positions'].copy(),
            'initial_items': len(self.game_state['items']),
            'turn': 0
        })
        
        return self.game_id
    
    def get_observation(self, bot_id: str) -> GameObservation:
        """Формує спостереження для конкретного бота з урахуванням видимості."""
        if bot_id not in self.bots:
            raise ValueError(f"Bot {bot_id} not found in game")
        
        # Формуємо спостереження для бота
        observation = GameObservation(
            game_state=self._get_visible_state(bot_id),
            turn_number=self.turn_number,
            player_id=bot_id,
            available_actions=self._get_available_actions(),
            metadata={
                'board_size': self.game_state['board_size'],
                'max_turns': self.max_turns
            }
        )
        
        return observation
    
    def apply_action(self, action: BotAction, execution_time: float = 0.0) -> bool:
        """Обробляє дію бота та оновлює пов'язані метрики."""
        if self.current_state != GameState.RUNNING:
            return False
        
        bot_id = action.bot_id
        if bot_id not in self.bots:
            return False
        
        try:
            # Оновлюємо метрики
            if bot_id in self.bot_metrics:
                self.bot_metrics[bot_id]['total_execution_time'] += execution_time
                self.bot_metrics[bot_id]['actions_count'] += 1
                if execution_time > 0:
                    self._update_average_time(bot_id)
            
            # Обробляємо дію
            success = self._process_action(bot_id, action)
            
            # Фіксуємо успіх / невдачу
            if bot_id in self.bot_metrics:
                if success:
                    self.bot_metrics[bot_id]['successful_actions'] += 1
                else:
                    self.bot_metrics[bot_id]['failed_actions'] += 1
                    self.bot_metrics[bot_id]['penalty_points'] += self.FAILURE_PENALTY
            if bot_id in self.bot_metrics and execution_time and execution_time > self.SLOW_ACTION_THRESHOLD:
                self.bot_metrics[bot_id]['slow_actions'] += 1
                self.bot_metrics[bot_id]['penalty_points'] += self.SLOW_ACTION_PENALTY
            
            # Записуємо дію в реплей
            self._record_action(bot_id, action, success, execution_time)
            
            # Додаємо деталізований крок
            self._add_detailed_step_from_action(bot_id, action, success, execution_time)
            
            # Перевіряємо, чи треба завершити гру
            if self._should_end_game():
                self.current_state = GameState.FINISHED
            
            return success
            
        except Exception as e:
            print(f"Error processing action for {bot_id}: {e}")
            if bot_id in self.bot_metrics:
                self.bot_metrics[bot_id]['errors_count'] += 1
            return False
    
    def is_game_finished(self) -> bool:
        """Перевіряє, чи досягла гра завершального стану."""
        return self.current_state == GameState.FINISHED
    
    def get_game_result(self) -> GameResult:
        """Повертає фінальний протокол, включно з розшифровкою тай-брейків."""
        if not self.is_game_finished():
            raise RuntimeError("Game is not finished yet")
        
        # Перевіряємо, що гра мала хоч якусь динаміку
        if len(self.detailed_steps) < 2:  # Мінімум ініціалізація + одна дія
            raise RuntimeError("Game finished with insufficient step data - bots may not have made any moves")
        
        # Упевнюємось, що боти справді діяли після старту
        action_steps = [step for step in self.detailed_steps if step['description'] != 'Game initialized']
        if len(action_steps) == 0:
            raise RuntimeError("Game finished with no bot actions - bots did not make any moves")
        
        # Визначаємо переможця (найбільший рахунок)
        scores = self.game_state['bot_scores']
        
        # Фінальні очки (база - штрафи)
        enhanced_scores = {}
        tiebreaker_breakdown = {}
        for bot_id in self.bots.keys():
            base_score = scores.get(bot_id, 0)
            metrics = self.bot_metrics.get(bot_id, {})
            
            penalty_points = metrics.get('penalty_points', 0.0)
            actions_count = metrics.get('actions_count', 0)
            success_rate = round(metrics.get('successful_actions', 0) / actions_count, 3) if actions_count > 0 else 0
            avg_time = metrics.get('average_action_time', 0)
            
            final_score = base_score - penalty_points
            enhanced_scores[bot_id] = final_score
            tiebreaker_breakdown[bot_id] = {
                'base_score': base_score,
                'items_collected': metrics.get('items_collected', 0),
                'success_rate': success_rate,
                'average_action_time': avg_time,
                'distance_traveled': metrics.get('distance_traveled', 0),
                'slow_actions': metrics.get('slow_actions', 0),
                'errors_count': metrics.get('errors_count', 0),
                'penalty_points': penalty_points
            }
        
        winner = max(enhanced_scores.keys(), key=lambda k: enhanced_scores[k]) if enhanced_scores else None
        
        # Підраховуємо тривалість гри
        duration = time.time() - self.start_time if self.start_time else 0
        
        return GameResult(
            winner=winner,
            scores=enhanced_scores,
            game_duration=duration,
            total_turns=self.turn_number,
            replay_data=self.replay_data.copy(),
            metadata={
                'game_type': 'simple_game',
                'max_turns': self.max_turns,
                'detailed_steps': self.detailed_steps.copy(),
                'final_scores': scores.copy(),
                'final_positions': self.game_state['bot_positions'].copy(),
                'bot_metrics': self.bot_metrics.copy(),
                'victory_point_label': 'Очки перемоги',
                'tiebreaker_rules': [
                    'Кількість зібраних предметів',
                    'Мінімум штрафів (неуспішні/повільні дії)',
                    'Середній час реакції програми',
                    'Дистанція, яку пройшов бот'
                ],
                'tiebreaker_breakdown': tiebreaker_breakdown
            }
        )
    
    def get_game_state(self) -> GameState:
        """Повертає поточний статус (WAITING/RUNNING/FINISHED)."""
        return self.current_state
    
    def _generate_items(self, min_items: int = 5, max_items: int = 15):
        """Випадково розкладає жетони по клітинках (не менше одного на гру)."""
        num_items = max(1, random.randint(min_items, max_items))
        self.game_state['items'] = []
        
        attempts = 0
        limit = num_items * 5
        while len(self.game_state['items']) < num_items and attempts < limit:
            attempts += 1
            item = {
                'x': random.randint(0, self.BOARD_SIZE - 1),
                'y': random.randint(0, self.BOARD_SIZE - 1),
                'value': 1,
                'type': 'score',
                'label': 'Очки перемоги'
            }
            if any(existing['x'] == item['x'] and existing['y'] == item['y'] for existing in self.game_state['items']):
                continue
            self.game_state['items'].append(item)
    
    def _get_visible_state(self, bot_id: str) -> Dict[str, Any]:
        """Повертає частину стану, яку бот бачить у радіусі Манхеттена = 3."""
        bot_pos = self.game_state['bot_positions'][bot_id]
        
        # Видимість: бот бачить предмети в радіусі 3 клітин
        visible_items = []
        for item in self.game_state['items']:
            distance = abs(item['x'] - bot_pos['x']) + abs(item['y'] - bot_pos['y'])
            if distance <= 3:
                visible_items.append(item)
        
        return {
            'my_position': bot_pos,
            'my_score': self.game_state['bot_scores'][bot_id],
            'my_health': self.game_state['bot_health'][bot_id],
            'visible_items': visible_items,
            'turn_number': self.turn_number
        }
    
    def _get_available_actions(self) -> List[str]:
        """Список дозволених дій для нинішнього режиму."""
        # У цьому режимі доступні лише рух і підбір жетонів
        return ['move', 'collect']
    
    def _process_action(self, bot_id: str, action: BotAction) -> bool:
        """Маршрутизує дію до конкретного обробника."""
        action_type = action.action_type
        parameters = action.parameters
        
        if action_type == 'move':
            return self._handle_move(bot_id, parameters)
        elif action_type == 'collect':
            return self._handle_collect(bot_id, parameters)
        elif action_type == 'wait':
            return True
        else:
            return False
    
    def _handle_move(self, bot_id: str, parameters: Dict[str, Any]) -> bool:
        """Рухає бота на суміжну клітинку з перевіркою зіткнень."""
        direction = parameters.get('direction', 'up')
        pos = self.game_state['bot_positions'][bot_id]
        
        old_pos = pos.copy()
        new_pos = pos.copy()
        if direction == 'up' and pos['y'] > 0:
            new_pos['y'] -= 1
        elif direction == 'down' and pos['y'] < self.BOARD_SIZE - 1:
            new_pos['y'] += 1
        elif direction == 'left' and pos['x'] > 0:
            new_pos['x'] -= 1
        elif direction == 'right' and pos['x'] < self.BOARD_SIZE - 1:
            new_pos['x'] += 1
        
        # Перевіряємо, чи вільна клітинка
        occupied = any(
            other_pos['x'] == new_pos['x'] and other_pos['y'] == new_pos['y']
            for other_bot, other_pos in self.game_state['bot_positions'].items()
            if other_bot != bot_id
        )
        
        if not occupied:
            self.game_state['bot_positions'][bot_id] = new_pos
        # Оновлюємо пройдену відстань
            if bot_id in self.bot_metrics:
                distance = abs(new_pos['x'] - old_pos['x']) + abs(new_pos['y'] - old_pos['y'])
                self.bot_metrics[bot_id]['distance_traveled'] += distance
            return True
        
        return False
    
    def _handle_collect(self, bot_id: str, parameters: Dict[str, Any]) -> bool:
        """Обробка підбору предметів у поточній клітинці."""
        bot_pos = self.game_state['bot_positions'][bot_id]
        collected_indexes = []
        total_gain = 0
        
        for idx, item in enumerate(self.game_state['items']):
            if item['x'] == bot_pos['x'] and item['y'] == bot_pos['y']:
                collected_indexes.append(idx)
        
        for idx in reversed(collected_indexes):
            item = self.game_state['items'].pop(idx)
            value = item.get('value', 1)
            total_gain += value
            self.game_state['bot_scores'][bot_id] += value
            if bot_id in self.bot_metrics:
                self.bot_metrics[bot_id]['items_collected'] += 1
        
        self.last_collect_gain[bot_id] = total_gain
        return total_gain > 0
    
    def _should_end_game(self) -> bool:
        """Завершує гру після max_turns або коли жетонів не лишилось."""
        # Завершуємо, якщо досягли ліміту ходів
        if self.turn_number >= self.max_turns:
            return True
        
        # Або якщо всі жетони вже зібрані
        if not self.game_state.get('items'):
            return True
        
        return False
    
    def _record_game_state(self):
        """Фіксує знімок стану для подальшого повтору."""
        state_snapshot = {
            'turn_number': self.turn_number,
            'game_state': copy.deepcopy(self.game_state),
            'timestamp': time.time(),
            'bot_metrics': {k: v.copy() for k, v in self.bot_metrics.items()}
        }
        self.replay_data.append(state_snapshot)
    
    def _record_action(self, bot_id: str, action: BotAction, success: bool, execution_time: float = 0.0):
        """Додає дію до останнього кроку реплею."""
        action_record = {
            'bot_id': bot_id,
            'action': {
                'action_type': action.action_type,
                'parameters': action.parameters
            },
            'success': success,
            'turn_number': self.turn_number,
            'timestamp': time.time(),
            'execution_time': execution_time
        }
        
        if self.replay_data:
            self.replay_data[-1]['actions'] = self.replay_data[-1].get('actions', [])
            self.replay_data[-1]['actions'].append(action_record)
    
    def advance_turn(self):
        """Зсуває лічильник ходів та зберігає стан."""
        if self.current_state == GameState.RUNNING:
            self.turn_number += 1
            self._record_game_state()
    
    def _add_detailed_step(self, description: str, details: Dict[str, Any]):
        """Зберігає людинозрозумілий опис дії для UI."""
        step = {
            'turn': self.turn_number,
            'description': description,
            'details': details,
            'timestamp': time.time() - self.start_time if self.start_time else 0
        }
        self.detailed_steps.append(step)
    
    def _add_detailed_step_from_action(self, bot_id: str, action: BotAction, success: bool, execution_time: float = 0.0):
        """Генерує опис з огляду на тип дії бота."""
        action_type = action.action_type
        parameters = action.parameters
        
        # Формуємо опис залежно від типу дії
        if action_type == 'move':
            direction = parameters.get('direction', 'unknown')
            description = f"{bot_id} moved {direction}"
            details = {
                'bot_id': bot_id,
                'action': 'move',
                'direction': direction,
                'new_position': self.game_state['bot_positions'][bot_id]
            }
        elif action_type == 'collect':
            description = f"{bot_id} collected item"
            details = {
                'bot_id': bot_id,
                'action': 'collect',
                'position': self.game_state['bot_positions'][bot_id],
                'score_gained': self.last_collect_gain.get(bot_id, 0),
                'items_collected_total': self.bot_metrics.get(bot_id, {}).get('items_collected', 0)
            }
        elif action_type == 'wait':
            description = f"{bot_id} waited"
            details = {
                'bot_id': bot_id,
                'action': 'wait',
                'position': self.game_state['bot_positions'][bot_id]
            }
        else:
            description = f"{bot_id} performed {action_type}"
            details = {
                'bot_id': bot_id,
                'action': action_type,
                'parameters': parameters
            }

        details['success'] = success
        if execution_time and execution_time > 0:
            details['execution_time'] = execution_time

        if not success:
            description += " (неуспішно)"
        
        self._add_detailed_step(description, details)
