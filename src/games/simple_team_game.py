"""Командний різновид простої гри на збирання жетонів «Очки перемоги»."""

import copy
import random
import time
from typing import Any, Dict, List

from src.core.interfaces import BotAction, GameEngine, GameObservation, GameResult, GameState


class SimpleTeamGame(GameEngine):
    """Дві команди ботів кооперуються та змагаються за сумарні очки."""

    BOARD_SIZE = 10
    MAX_TURNS = 100
    FAILURE_PENALTY = 0.1
    SLOW_ACTION_THRESHOLD = 0.2  # секунди
    SLOW_ACTION_PENALTY = 0.1

    def __init__(self):
        self.teams = ['team_alpha', 'team_beta']
        self._reset_runtime_state()

    def _reset_runtime_state(self) -> None:
        """Скидає увесь робочий стан між запусками турніру."""
        self.game_id = None
        self.bots: Dict[str, Dict[str, Any]] = {}
        self.team_assignments: Dict[str, str] = {}
        self.turn_number = 0
        self.max_turns = self.MAX_TURNS
        self.current_state = GameState.WAITING
        self.start_time = None
        self.replay_data: List[Dict[str, Any]] = []
        self.detailed_steps: List[Dict[str, Any]] = []
        self.bot_metrics: Dict[str, Dict[str, Any]] = {}
        self.last_collect_gain: Dict[str, int] = {}
        self.game_state = self._create_empty_state()

    def _create_empty_state(self) -> Dict[str, Any]:
        """Формує початкову конфігурацію поля."""
        return {
            'board_size': self.BOARD_SIZE,
            'items': [],
            'bot_positions': {},
            'bot_scores': {},
            'bot_health': {},
            'team_scores': {team: 0 for team in self.teams},
            'team_assignments': {},
        }

    def _initial_bot_metrics(self) -> Dict[str, Any]:
        """Стандартизований набір метрик для учасника команди."""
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
        """Перерахування середньої затримки реакції бота."""
        metrics = self.bot_metrics[bot_id]
        if metrics['actions_count'] > 0:
            metrics['average_action_time'] = (
                metrics['total_execution_time'] / metrics['actions_count']
            )

    def initialize_game(self, bot_configs: List[Dict[str, Any]]) -> str:
        """Готує командну гру: розподіл ботів та генерація предметів."""
        self._reset_runtime_state()
        self.game_id = f"team_game_{int(time.time())}"
        self.current_state = GameState.RUNNING
        self.start_time = time.time()

        half = max(1, len(bot_configs) // 2)
        for i, bot_config in enumerate(bot_configs):
            bot_id = f"bot_{i}"
            team = self.teams[0] if i < half else self.teams[1]
            self.bots[bot_id] = bot_config
            self.team_assignments[bot_id] = team
            self.game_state['team_assignments'][bot_id] = team
            self.game_state['bot_positions'][bot_id] = {
                'x': random.randint(0, self.BOARD_SIZE - 1),
                'y': random.randint(0, self.BOARD_SIZE - 1)
            }
            self.game_state['bot_scores'][bot_id] = 0
            self.game_state['bot_health'][bot_id] = 100

            self.bot_metrics[bot_id] = self._initial_bot_metrics()
            self.last_collect_gain[bot_id] = 0

        self._generate_items()
        self._record_game_state()
        self._add_detailed_step("Game initialized", {
            'bots': list(self.bots.keys()),
            'board_size': self.game_state['board_size'],
            'initial_positions': copy.deepcopy(self.game_state['bot_positions']),
            'initial_items': len(self.game_state['items']),
            'team_assignments': self.team_assignments.copy(),
            'turn': 0
        })
        return self.game_id

    def get_observation(self, bot_id: str) -> GameObservation:
        """Повертає те, що бачить конкретний бот (позиція, предмети, статус команди)."""
        if bot_id not in self.bots:
            raise ValueError(f"Bot {bot_id} not found in game")

        bot_pos = self.game_state['bot_positions'][bot_id]
        visible_items = []
        for item in self.game_state['items']:
            distance = abs(item['x'] - bot_pos['x']) + abs(item['y'] - bot_pos['y'])
            if distance <= 3:
                visible_items.append(item)

        observation = GameObservation(
            game_state={
                'my_position': bot_pos,
                'my_score': self.game_state['bot_scores'][bot_id],
                'my_team': self.team_assignments.get(bot_id),
                'team_scores': self.game_state['team_scores'],
                'visible_items': visible_items
            },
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
        """Обробляє дію бота, фіксує штрафи та статистику."""
        if self.current_state != GameState.RUNNING:
            return False

        bot_id = action.bot_id
        if bot_id not in self.bots:
            return False

        try:
            if bot_id in self.bot_metrics:
                metrics = self.bot_metrics[bot_id]
                metrics['total_execution_time'] += execution_time
                metrics['actions_count'] += 1
                self._update_average_time(bot_id)

            success = self._process_action(bot_id, action)

            if bot_id in self.bot_metrics:
                if success:
                    self.bot_metrics[bot_id]['successful_actions'] += 1
                else:
                    self.bot_metrics[bot_id]['failed_actions'] += 1
                    self.bot_metrics[bot_id]['penalty_points'] += self.FAILURE_PENALTY
            if bot_id in self.bot_metrics and execution_time and execution_time > self.SLOW_ACTION_THRESHOLD:
                self.bot_metrics[bot_id]['slow_actions'] += 1
                self.bot_metrics[bot_id]['penalty_points'] += self.SLOW_ACTION_PENALTY

            self._record_action(bot_id, action, success, execution_time)
            self._add_detailed_step_from_action(bot_id, action, success, execution_time)

            if self._should_end_game():
                self.current_state = GameState.FINISHED

            return success
        except Exception as exc:
            print(f"Error processing action for {bot_id}: {exc}")
            if bot_id in self.bot_metrics:
                self.bot_metrics[bot_id]['errors_count'] += 1
            return False

    def is_game_finished(self) -> bool:
        """Повертає True, коли матч завершено (ліміт ходів чи відсутність жетонів)."""
        return self.current_state == GameState.FINISHED

    def get_game_result(self) -> GameResult:
        """Формує фінальний протокол з акцентом на командні тай-брейки."""
        if not self.is_game_finished():
            raise RuntimeError("Game is not finished yet")

        if len(self.detailed_steps) < 2:
            raise RuntimeError("Game finished with insufficient step data")

        action_steps = [step for step in self.detailed_steps if step['description'] != 'Game initialized']
        if not action_steps:
            raise RuntimeError("Game finished with no bot actions")

        team_scores = self.game_state['team_scores'].copy()
        team_metrics = {
            team: {
                'base_score': team_scores.get(team, 0),
                'items_collected': 0,
                'errors_count': 0,
                'successful_actions': 0,
                'actions_count': 0,
                'total_execution_time': 0.0,
                'distance_traveled': 0,
                'penalty_points': 0.0,
                'slow_actions': 0
            } for team in self.teams
        }

        for bot_id, metrics in self.bot_metrics.items():
            team = self.team_assignments.get(bot_id)
            if not team:
                continue
            team_entry = team_metrics[team]
            team_entry['items_collected'] += metrics.get('items_collected', 0)
            team_entry['errors_count'] += metrics.get('errors_count', 0)
            team_entry['successful_actions'] += metrics.get('successful_actions', 0)
            team_entry['actions_count'] += metrics.get('actions_count', 0)
            team_entry['total_execution_time'] += metrics.get('total_execution_time', 0.0)
            team_entry['distance_traveled'] += metrics.get('distance_traveled', 0)
            team_entry['penalty_points'] += metrics.get('penalty_points', 0.0)
            team_entry['slow_actions'] += metrics.get('slow_actions', 0)

        enhanced_scores = {}
        tiebreaker_breakdown = {}
        team_metrics_for_metadata: Dict[str, Dict[str, Any]] = {}
        for team in self.teams:
            stats = team_metrics[team]
            actions = stats['actions_count']
            success_rate = round((stats['successful_actions'] / actions), 3) if actions > 0 else 0
            avg_time = (stats['total_execution_time'] / actions) if actions > 0 else 0
            penalties = stats['penalty_points']
            final_score = stats['base_score'] - penalties
            enhanced_scores[team] = final_score
            tiebreaker_breakdown[team] = {
                'base_score': stats['base_score'],
                'items_collected': stats['items_collected'],
                'success_rate': success_rate,
                'average_action_time': avg_time,
                'distance_traveled': stats['distance_traveled'],
                'slow_actions': stats['slow_actions'],
                'errors_count': stats['errors_count'],
                'penalty_points': penalties
            }
            team_metrics_for_metadata[team] = {
                'actions_count': stats['actions_count'],
                'successful_actions': stats['successful_actions'],
                'items_collected': stats['items_collected'],
                'distance_traveled': stats['distance_traveled'],
                'penalty_points': penalties,
                'slow_actions': stats['slow_actions'],
                'average_action_time': avg_time
            }

        winner = max(enhanced_scores.keys(), key=lambda k: enhanced_scores[k]) if enhanced_scores else None
        duration = time.time() - self.start_time if self.start_time else 0

        return GameResult(
            winner=winner,
            scores=enhanced_scores,
            game_duration=duration,
            total_turns=self.turn_number,
            replay_data=self.replay_data.copy(),
            metadata={
                'game_type': 'simple_team_game',
                'max_turns': self.max_turns,
                'detailed_steps': self.detailed_steps.copy(),
                'final_positions': self.game_state['bot_positions'].copy(),
                'team_scores': self.game_state['team_scores'].copy(),
                'team_assignments': self.team_assignments.copy(),
                'bot_metrics': self.bot_metrics.copy(),
                'team_metrics': team_metrics_for_metadata,
                'victory_point_label': 'Очки перемоги (команди)',
                'tiebreaker_rules': [
                    'Кількість зібраних предметів командою',
                    'Мінімум штрафів (неуспішні/повільні дії)',
                    'Середній час реакції команди',
                    'Дистанція, яку пройшла команда'
                ],
                'tiebreaker_breakdown': tiebreaker_breakdown
            }
        )

    def get_game_state(self) -> GameState:
        """Поточний статус життєвого циклу гри."""
        return self.current_state

    # Допоміжні методи повторно використовують логіку простої гри
    def _get_available_actions(self) -> List[str]:
        """Єдиний перелік дій для всіх ботів режиму."""
        return ['move', 'collect']

    def _process_action(self, bot_id: str, action: BotAction) -> bool:
        """Направляє запитану дію до відповідного обробника."""
        action_type = action.action_type
        parameters = action.parameters
        if action_type == 'move':
            return self._handle_move(bot_id, parameters)
        if action_type == 'collect':
            return self._handle_collect(bot_id, parameters)
        if action_type == 'wait':
            return True
        return False

    def _handle_move(self, bot_id: str, parameters: Dict[str, Any]) -> bool:
        """Контролює переміщення з перевіркою меж і зіткнень."""
        direction = parameters.get('direction', 'up')
        pos = self.game_state['bot_positions'][bot_id]
        old_pos = pos.copy()
        new_pos = pos.copy()
        if direction == 'up' and pos['y'] > 0:
            new_pos['y'] -= 1
        elif direction == 'down' and pos['y'] < 9:
            new_pos['y'] += 1
        elif direction == 'left' and pos['x'] > 0:
            new_pos['x'] -= 1
        elif direction == 'right' and pos['x'] < 9:
            new_pos['x'] += 1

        occupied = any(
            other_pos['x'] == new_pos['x'] and other_pos['y'] == new_pos['y']
            for other_bot, other_pos in self.game_state['bot_positions'].items()
            if other_bot != bot_id
        )
        if not occupied:
            self.game_state['bot_positions'][bot_id] = new_pos
            if bot_id in self.bot_metrics:
                distance = abs(new_pos['x'] - old_pos['x']) + abs(new_pos['y'] - old_pos['y'])
                self.bot_metrics[bot_id]['distance_traveled'] += distance
            return True
        return False

    def _handle_collect(self, bot_id: str, parameters: Dict[str, Any]) -> bool:
        """Збирання жетонів з клітинки та оновлення командних очок."""
        bot_pos = self.game_state['bot_positions'][bot_id]
        collected = False
        total_gain = 0
        for i in reversed(range(len(self.game_state['items']))):
            item = self.game_state['items'][i]
            if item['x'] == bot_pos['x'] and item['y'] == bot_pos['y']:
                collected = True
                self.game_state['items'].pop(i)
                value = item.get('value', 1)
                total_gain += value
                self.game_state['bot_scores'][bot_id] += value
                team = self.team_assignments.get(bot_id)
                if team:
                    self.game_state['team_scores'][team] += value
                if bot_id in self.bot_metrics:
                    self.bot_metrics[bot_id]['items_collected'] += 1
        self.last_collect_gain[bot_id] = total_gain
        return collected

    def _should_end_game(self) -> bool:
        """Кінець гри: досягли MAX_TURNS або більше немає жетонів."""
        if self.turn_number >= self.max_turns:
            return True
        if not self.game_state.get('items'):
            return True
        return False

    def _record_game_state(self):
        """Фіксує стан для повтору та аналітики."""
        state_snapshot = {
            'turn_number': self.turn_number,
            'game_state': copy.deepcopy(self.game_state),
            'timestamp': time.time(),
            'bot_metrics': {k: v.copy() for k, v in self.bot_metrics.items()}
        }
        self.replay_data.append(state_snapshot)

    def _record_action(self, bot_id: str, action: BotAction, success: bool, execution_time: float = 0.0):
        """Зберігає дію в історію та додає командний тег."""
        action_record = {
            'bot_id': bot_id,
            'team': self.team_assignments.get(bot_id),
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
            self.replay_data[-1].setdefault('actions', []).append(action_record)

    def advance_turn(self):
        """Просуває гру на крок і знімає стан."""
        if self.current_state == GameState.RUNNING:
            self.turn_number += 1
            self._record_game_state()

    def _add_detailed_step(self, description: str, details: Dict[str, Any]):
        """Додає людинозрозумілу подію в лог (для UI)."""
        step = {
            'turn': self.turn_number,
            'description': description,
            'details': details,
            'timestamp': time.time() - self.start_time if self.start_time else 0
        }
        self.detailed_steps.append(step)

    def _add_detailed_step_from_action(self, bot_id: str, action: BotAction, success: bool, execution_time: float = 0.0):
        """Автоматично формує детальну подію за результатами кроку."""
        action_type = action.action_type
        parameters = action.parameters
        team = self.team_assignments.get(bot_id)

        if action_type == 'move':
            direction = parameters.get('direction', 'unknown')
            description = f"{bot_id} moved {direction}"
            details = {
                'bot_id': bot_id,
                'team': team,
                'action': 'move',
                'direction': direction,
                'new_position': self.game_state['bot_positions'][bot_id]
            }
        elif action_type == 'collect':
            description = f"{bot_id} collected item"
            details = {
                'bot_id': bot_id,
                'team': team,
                'action': 'collect',
                'position': self.game_state['bot_positions'][bot_id],
                'score_gained': self.last_collect_gain.get(bot_id, 0),
                'items_collected_total': self.bot_metrics.get(bot_id, {}).get('items_collected', 0)
            }
        elif action_type == 'wait':
            description = f"{bot_id} waited"
            details = {
                'bot_id': bot_id,
                'team': team,
                'action': 'wait',
                'position': self.game_state['bot_positions'][bot_id]
            }
        else:
            description = f"{bot_id} performed {action_type}"
            details = {
                'bot_id': bot_id,
                'team': team,
                'action': action_type,
                'parameters': parameters
            }

        details['success'] = success
        if execution_time and execution_time > 0:
            details['execution_time'] = execution_time
        if not success:
            description += " (неуспішно)"

        self._add_detailed_step(description, details)

    def _generate_items(self, min_items: int = 10, max_items: int = 18):
        """Рівномірно розкладає жетони по дошці."""
        num_items = max(2, random.randint(min_items, max_items))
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

