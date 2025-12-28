"""
Рушій бою у стилі арени: боти рухаються, атакують, захищаються й застосовують здібності.
"""

import random
import time
import math
from typing import Dict, List, Any, Optional, Tuple
from src.core.interfaces import GameEngine, GameState, GameObservation, BotAction, GameResult


class FightingGame(GameEngine):
    """Повноцінна бойова арена з набором атакувальних та підтримувальних дій."""
    
    def __init__(self):
        self.game_id = None
        self.bots = {}
        self.game_state = {
            'arena_size': 15,
            'bot_positions': {},
            'bot_health': {},
            'bot_energy': {},
            'bot_armor': {},
            'bot_weapons': {},
            'power_ups': [],
            'obstacles': []
        }
        self.turn_number = 0
        self.max_turns = 200
        self.current_state = GameState.WAITING
        self.start_time = None
        self.replay_data = []
        self.detailed_steps = []  # Зберігаємо покроковий журнал подій
        # Моніторинг продуктивності
        self.bot_metrics = {}  # Метрики бота: час реакції, кількість дій, помилки тощо
        
    def initialize_game(self, bot_configs: List[Dict[str, Any]]) -> str:
        """Створює нову гру на арені та розставляє ботів."""
        self.game_id = f"fighting_game_{int(time.time())}"
        self.turn_number = 0
        self.current_state = GameState.RUNNING
        self.start_time = time.time()
        self.replay_data = []
        self.detailed_steps = []
        
        # Оновлюємо глобальний стан арени
        self.game_state = {
            'arena_size': 15,
            'bot_positions': {},
            'bot_health': {},
            'bot_energy': {},
            'bot_armor': {},
            'bot_weapons': {},
            'power_ups': [],
            'obstacles': []
        }
        
        # Ініціалізуємо ботів
        for i, bot_config in enumerate(bot_configs):
            bot_id = f"bot_{i}"
            self.bots[bot_id] = bot_config
            
            # На старті розкладаємо ботів по кутах
            positions = [(2, 2), (12, 12), (2, 12), (12, 2)]
            pos = positions[i % len(positions)]
            
            self.game_state['bot_positions'][bot_id] = {'x': pos[0], 'y': pos[1]}
            self.game_state['bot_health'][bot_id] = 100
            self.game_state['bot_energy'][bot_id] = 50
            self.game_state['bot_armor'][bot_id] = 0
            self.game_state['bot_weapons'][bot_id] = 'fist'  # Базова зброя на старті
            
            # Початкові метрики продуктивності
            self.bot_metrics[bot_id] = {
                'total_execution_time': 0.0,
                'actions_count': 0,
                'successful_actions': 0,
                'failed_actions': 0,
                'errors_count': 0,
                'average_action_time': 0.0,
                'damage_dealt': 0,
                'damage_taken': 0,
                'items_collected': 0,
                'distance_traveled': 0
            }
        
        # Генеруємо перепони та підсилювачі
        self._generate_obstacles()
        self._generate_power_ups()
        
        # Фіксуємо стартовий стан для повтору
        self._record_game_state()
        self._add_detailed_step("Game initialized", {
            'bots': list(self.bots.keys()),
            'arena_size': self.game_state['arena_size'],
            'initial_positions': self.game_state['bot_positions'].copy()
        })
        
        return self.game_id
    
    def get_observation(self, bot_id: str) -> GameObservation:
        """Повертає видимий стан арени для конкретного бота."""
        if bot_id not in self.bots:
            raise ValueError(f"Bot {bot_id} not found in game")
        
        # Формуємо спостереження для бота
        observation = GameObservation(
            game_state=self._get_visible_state(bot_id),
            turn_number=self.turn_number,
            player_id=bot_id,
            available_actions=self._get_available_actions(),
            metadata={
                'arena_size': self.game_state['arena_size'],
                'max_turns': self.max_turns,
                'game_type': 'fighting_game'
            }
        )
        
        return observation
    
    def apply_action(self, action: BotAction, execution_time: float = 0.0) -> bool:
        """Застосовує дію бота до стану гри."""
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
                    # Перерахунок середнього часу ухвалення рішень
                    count = self.bot_metrics[bot_id]['actions_count']
                    total_time = self.bot_metrics[bot_id]['total_execution_time']
                    self.bot_metrics[bot_id]['average_action_time'] = total_time / count
            
            # Виконуємо запитанну дію
            success = self._process_action(bot_id, action)
            
            # Фіксуємо успіх чи невдачу
            if bot_id in self.bot_metrics:
                if success:
                    self.bot_metrics[bot_id]['successful_actions'] += 1
                else:
                    self.bot_metrics[bot_id]['failed_actions'] += 1
            
            # Зберігаємо дію для повтору
            self._record_action(bot_id, action, success, execution_time)
            
            # Перевіряємо завершення гри
            if self._should_end_game():
                self.current_state = GameState.FINISHED
            
            return success
            
        except Exception as e:
            print(f"Error processing action for {bot_id}: {e}")
            if bot_id in self.bot_metrics:
                self.bot_metrics[bot_id]['errors_count'] += 1
            return False
    
    def is_game_finished(self) -> bool:
        """Повертає True, якщо матч завершився."""
        return self.current_state == GameState.FINISHED
    
    def get_game_result(self) -> GameResult:
        """Формує фінальний протокол бою."""
        if not self.is_game_finished():
            raise RuntimeError("Game is not finished yet")
        
        # Переконуємось, що бій має хоч якусь історію подій
        if len(self.detailed_steps) < 2:  # Щонайменше ініціалізація + 1 дія
            raise RuntimeError("Гра завершилась без даних по діям — боти не рухались")
        
        # Перевіряємо, чи хтось узагалі ходив після ініціалізації
        action_steps = [step for step in self.detailed_steps if step['description'] != 'Game initialized']
        if len(action_steps) == 0:
            raise RuntimeError("Гра завершилась без жодної дії — боти не реагували")
        
        # Визначаємо переможця (останній живий або з найбільшим запасом здоровʼя)
        alive_bots = [bot_id for bot_id, health in self.game_state['bot_health'].items() if health > 0]
        
        if len(alive_bots) == 1:
            winner = alive_bots[0]
        else:
            # Якщо живих декілька — перемагає з найбільшим HP
            winner = max(self.game_state['bot_health'].keys(), 
                        key=lambda k: self.game_state['bot_health'][k])
        
        # Підраховуємо очки за сукупністю факторів
        scores = {}
        for bot_id in self.bots.keys():
            metrics = self.bot_metrics.get(bot_id, {})
            
            # Базові показники
            health_score = self.game_state['bot_health'][bot_id]
            energy_score = self.game_state['bot_energy'][bot_id] * 0.5
            survival_bonus = 50 if self.game_state['bot_health'][bot_id] > 0 else 0
            
            # Результативність
            damage_score = metrics.get('damage_dealt', 0) * 0.3
            efficiency_score = 0
            if metrics.get('actions_count', 0) > 0:
                success_rate = metrics.get('successful_actions', 0) / metrics.get('actions_count', 1)
                efficiency_score = success_rate * 20
            
            # Швидкодія (надто швидкі боти отримують невеликий бонус)
            speed_score = 0
            avg_time = metrics.get('average_action_time', 0)
            if avg_time > 0 and avg_time < 0.1:  # Дуже швидко (<100 мс)
                speed_score = 10
            elif avg_time < 0.5:  # Швидко (<500 мс)
                speed_score = 5
            
            # Досліджена відстань
            distance_score = min(metrics.get('distance_traveled', 0) * 0.1, 15)
            
            # Підібрані бонуси
            items_score = metrics.get('items_collected', 0) * 5
            
            # Штраф за помилки (винятки)
            error_penalty = metrics.get('errors_count', 0) * 2
            
            total_score = (health_score + energy_score + survival_bonus + 
                          damage_score + efficiency_score + speed_score + 
                          distance_score + items_score - error_penalty)
            
            scores[bot_id] = max(0, total_score)  # Не допускаємо відʼємних значень
        
        # Довжина матчу
        duration = time.time() - self.start_time if self.start_time else 0
        
        return GameResult(
            winner=winner,
            scores=scores,
            game_duration=duration,
            total_turns=self.turn_number,
            replay_data=self.replay_data.copy(),
            metadata={
                'game_type': 'fighting_game',
                'max_turns': self.max_turns,
                'detailed_steps': self.detailed_steps.copy(),
                'final_health': self.game_state['bot_health'].copy(),
                'final_energy': self.game_state['bot_energy'].copy(),
                'bot_metrics': self.bot_metrics.copy()
            }
        )
    
    def get_game_state(self) -> GameState:
        """Повертає статус гри (WAITING/RUNNING/FINISHED)."""
        return self.current_state
    
    def advance_turn(self):
        """Переходить до наступного ходу."""
        self.turn_number += 1
        
        # Броня поступово спадає
        for bot_id in self.game_state['bot_armor']:
            if self.game_state['bot_armor'][bot_id] > 0:
                self.game_state['bot_armor'][bot_id] = max(0, self.game_state['bot_armor'][bot_id] - 1)
        
        # Зберігаємо стан для повтору
        self._record_game_state()
    
    def _get_visible_state(self, bot_id: str) -> Dict[str, Any]:
        """Повертає частину арени, яку бачить конкретний бот."""
        bot_pos = self.game_state['bot_positions'][bot_id]
        
        # Видимість інших ботів у радіусі 5 клітин
        visible_bots = []
        for other_bot_id, other_pos in self.game_state['bot_positions'].items():
            if other_bot_id != bot_id and self.game_state['bot_health'].get(other_bot_id, 0) > 0:
                distance = self._calculate_distance(bot_pos, other_pos)
                if distance <= 5:
                    visible_bots.append({
                        'id': other_bot_id,
                        'position': other_pos,
                        'health': self.game_state['bot_health'][other_bot_id],
                        'energy': self.game_state['bot_energy'][other_bot_id],
                        'weapon': self.game_state['bot_weapons'][other_bot_id],
                        'distance': distance
                    })
        
        # Підсилювачі видно в радіусі 3 клітин
        visible_power_ups = []
        for power_up in self.game_state['power_ups']:
            distance = self._calculate_distance(bot_pos, power_up['position'])
            if distance <= 3:
                visible_power_ups.append({
                    'position': power_up['position'],
                    'type': power_up['type'],
                    'value': power_up['value'],
                    'distance': distance
                })
        
        # Перешкоди помітні в радіусі 2 клітин
        visible_obstacles = []
        for obstacle in self.game_state['obstacles']:
            distance = self._calculate_distance(bot_pos, obstacle['position'])
            if distance <= 2:
                visible_obstacles.append({
                    'position': obstacle['position'],
                    'type': obstacle['type']
                })
        
        return {
            'my_position': bot_pos,
            'my_health': self.game_state['bot_health'][bot_id],
            'my_energy': self.game_state['bot_energy'][bot_id],
            'my_armor': self.game_state['bot_armor'][bot_id],
            'my_weapon': self.game_state['bot_weapons'][bot_id],
            'visible_bots': visible_bots,
            'visible_power_ups': visible_power_ups,
            'visible_obstacles': visible_obstacles,
            'turn_number': self.turn_number,
            'arena_size': self.game_state['arena_size']
        }
    
    def _get_available_actions(self) -> List[str]:
        """Перелік дозволених дій для режиму бою."""
        return ['move', 'attack', 'defend', 'use_power_up', 'special_attack', 'wait']
    
    def _process_action(self, bot_id: str, action: BotAction) -> bool:
        """Маршрутизує дію до відповідного хендлера."""
        action_type = action.action_type
        parameters = action.parameters
        
        # Мертві боти не можуть виконувати дії
        if self.game_state['bot_health'].get(bot_id, 0) <= 0:
            return False
        
        # Щоходу трохи відновлюємо енергію
        self.game_state['bot_energy'][bot_id] = min(100, self.game_state['bot_energy'][bot_id] + 5)
        
        if action_type == 'move':
            return self._handle_move(bot_id, parameters)
        elif action_type == 'attack':
            return self._handle_attack(bot_id, parameters)
        elif action_type == 'defend':
            return self._handle_defend(bot_id, parameters)
        elif action_type == 'use_power_up':
            return self._handle_use_power_up(bot_id, parameters)
        elif action_type == 'special_attack':
            return self._handle_special_attack(bot_id, parameters)
        elif action_type == 'wait':
            return self._handle_wait(bot_id, parameters)
        else:
            return False
    
    def _handle_move(self, bot_id: str, parameters: Dict[str, Any]) -> bool:
        """Опрацьовує переміщення бота."""
        direction = parameters.get('direction', 'up')
        bot_pos = self.game_state['bot_positions'][bot_id]
        
        # Обчислюємо нову позицію
        new_pos = self._calculate_new_position(bot_pos, direction)
        
        # Перевіряємо, чи можна зайти в клітинку
        if self._is_valid_position(new_pos):
            old_pos = bot_pos.copy()
            self.game_state['bot_positions'][bot_id] = new_pos
            
            # Оновлюємо подолану відстань
            if bot_id in self.bot_metrics:
                distance = self._calculate_distance(old_pos, new_pos)
                self.bot_metrics[bot_id]['distance_traveled'] += distance
            
            self._add_detailed_step(f"{bot_id} moved {direction}", {
                'bot_id': bot_id,
                'action': 'move',
                'direction': direction,
                'old_position': old_pos,
                'new_position': new_pos,
                'energy_cost': 2
            })
            
            # Витрачаємо енергію
            self.game_state['bot_energy'][bot_id] = max(0, self.game_state['bot_energy'][bot_id] - 2)
            return True
        
        return False
    
    def _handle_attack(self, bot_id: str, parameters: Dict[str, Any]) -> bool:
        """Опрацьовує звичайну атаку."""
        target_id = parameters.get('target')
        if not target_id or target_id not in self.bots:
            return False
        if self.game_state['bot_health'].get(bot_id, 0) <= 0:
            return False
        if self.game_state['bot_health'].get(target_id, 0) <= 0:
            return False
        
        attacker_pos = self.game_state['bot_positions'][bot_id]
        target_pos = self.game_state['bot_positions'][target_id]
        
        # Перевіряємо дистанцію до цілі
        distance = self._calculate_distance(attacker_pos, target_pos)
        weapon_range = self._get_weapon_range(self.game_state['bot_weapons'][bot_id])
        
        if distance <= weapon_range:
            # Визначаємо шкоду
            base_damage = self._get_weapon_damage(self.game_state['bot_weapons'][bot_id])
            target_armor = self.game_state['bot_armor'][target_id]
            actual_damage = max(1, base_damage - target_armor)
            
            # Застосовуємо шкоду
            self.game_state['bot_health'][target_id] = max(0, 
                self.game_state['bot_health'][target_id] - actual_damage)
            
            # Оновлюємо статистику
            if bot_id in self.bot_metrics:
                self.bot_metrics[bot_id]['damage_dealt'] += actual_damage
            if target_id in self.bot_metrics:
                self.bot_metrics[target_id]['damage_taken'] += actual_damage
            
            # Витрачаємо енергію
            energy_cost = 10
            self.game_state['bot_energy'][bot_id] = max(0, 
                self.game_state['bot_energy'][bot_id] - energy_cost)
            
            self._add_detailed_step(f"{bot_id} attacked {target_id}", {
                'bot_id': bot_id,
                'action': 'attack',
                'target': target_id,
                'damage_dealt': actual_damage,
                'target_health_after': self.game_state['bot_health'][target_id],
                'energy_cost': energy_cost,
                'weapon': self.game_state['bot_weapons'][bot_id]
            })
            
            return True
        
        return False
    
    def _handle_defend(self, bot_id: str, parameters: Dict[str, Any]) -> bool:
        """Вмикає тимчасовий захист."""
        # Тимчасово підсилюємо броню
        self.game_state['bot_armor'][bot_id] += 5
        
        # Витрачаємо енергію
        energy_cost = 5
        self.game_state['bot_energy'][bot_id] = max(0, 
            self.game_state['bot_energy'][bot_id] - energy_cost)
        
        self._add_detailed_step(f"{bot_id} defended", {
            'bot_id': bot_id,
            'action': 'defend',
            'armor_increase': 5,
            'new_armor': self.game_state['bot_armor'][bot_id],
            'energy_cost': energy_cost
        })
        
        return True
    
    def _handle_use_power_up(self, bot_id: str, parameters: Dict[str, Any]) -> bool:
        """Застосовує підібраний підсилювач."""
        bot_pos = self.game_state['bot_positions'][bot_id]
        
        # Шукаємо підсилювач у поточній клітинці
        for i, power_up in enumerate(self.game_state['power_ups']):
            if power_up['position'] == bot_pos:
                power_up_type = power_up['type']
                value = power_up['value']
                
                if power_up_type == 'health':
                    self.game_state['bot_health'][bot_id] = min(100, 
                        self.game_state['bot_health'][bot_id] + value)
                elif power_up_type == 'energy':
                    self.game_state['bot_energy'][bot_id] = min(100, 
                        self.game_state['bot_energy'][bot_id] + value)
                elif power_up_type == 'weapon':
                    self.game_state['bot_weapons'][bot_id] = value
                
                # Видаляємо використаний бонус
                self.game_state['power_ups'].pop(i)
                
                # Оновлюємо статистику
                if bot_id in self.bot_metrics:
                    self.bot_metrics[bot_id]['items_collected'] += 1
                
                self._add_detailed_step(f"{bot_id} used {power_up_type} power-up", {
                    'bot_id': bot_id,
                    'action': 'use_power_up',
                    'power_up_type': power_up_type,
                    'value': value,
                    'new_health': self.game_state['bot_health'][bot_id],
                    'new_energy': self.game_state['bot_energy'][bot_id],
                    'new_weapon': self.game_state['bot_weapons'][bot_id]
                })
                
                return True
        
        return False
    
    def _handle_special_attack(self, bot_id: str, parameters: Dict[str, Any]) -> bool:
        """Опрацьовує особливу (дальню) атаку."""
        if self.game_state['bot_health'].get(bot_id, 0) <= 0:
            return False
        if self.game_state['bot_energy'][bot_id] < 30:
            return False  # Недостатньо енергії
        
        target_id = parameters.get('target')
        if not target_id or target_id not in self.bots:
            return False
        if self.game_state['bot_health'].get(target_id, 0) <= 0:
            return False
        
        attacker_pos = self.game_state['bot_positions'][bot_id]
        target_pos = self.game_state['bot_positions'][target_id]
        
        # Перевіряємо радіус (спецатака б'є далі)
        distance = self._calculate_distance(attacker_pos, target_pos)
        if distance <= 3:
            # Обчислюємо посилену шкоду
            base_damage = 25
            target_armor = self.game_state['bot_armor'][target_id]
            actual_damage = max(5, base_damage - target_armor)
            
            # Застосовуємо шкоду
            self.game_state['bot_health'][target_id] = max(0, 
                self.game_state['bot_health'][target_id] - actual_damage)
            
            # Віднімаємо енергію за прийом
            energy_cost = 30
            self.game_state['bot_energy'][bot_id] = max(0, 
                self.game_state['bot_energy'][bot_id] - energy_cost)
            
            self._add_detailed_step(f"{bot_id} used special attack on {target_id}", {
                'bot_id': bot_id,
                'action': 'special_attack',
                'target': target_id,
                'damage_dealt': actual_damage,
                'target_health_after': self.game_state['bot_health'][target_id],
                'energy_cost': energy_cost
            })
            
            return True
        
        return False
    
    def _handle_wait(self, bot_id: str, parameters: Dict[str, Any]) -> bool:
        """Діє паузи: бот відновлює енергію."""
        # Відновлюємо частину енергії
        self.game_state['bot_energy'][bot_id] = min(100, 
            self.game_state['bot_energy'][bot_id] + 10)
        
        self._add_detailed_step(f"{bot_id} waited", {
            'bot_id': bot_id,
            'action': 'wait',
            'energy_gained': 10,
            'new_energy': self.game_state['bot_energy'][bot_id]
        })
        
        return True
    
    def _generate_obstacles(self):
        """Генерує перепони на полі."""
        num_obstacles = random.randint(5, 10)
        self.game_state['obstacles'] = []
        
        for _ in range(num_obstacles):
            obstacle = {
                'position': {
                    'x': random.randint(0, self.game_state['arena_size'] - 1),
                    'y': random.randint(0, self.game_state['arena_size'] - 1)
                },
                'type': random.choice(['wall', 'rock', 'tree'])
            }
            self.game_state['obstacles'].append(obstacle)
    
    def _generate_power_ups(self):
        """Розкладає підсилювачі на полі."""
        num_power_ups = random.randint(3, 6)
        self.game_state['power_ups'] = []
        
        for _ in range(num_power_ups):
            power_up = {
                'position': {
                    'x': random.randint(0, self.game_state['arena_size'] - 1),
                    'y': random.randint(0, self.game_state['arena_size'] - 1)
                },
                'type': random.choice(['health', 'energy', 'weapon']),
                'value': random.choice([20, 30, 40]) if random.choice(['health', 'energy']) else random.choice(['sword', 'bow', 'staff'])
            }
            self.game_state['power_ups'].append(power_up)
    
    def _calculate_distance(self, pos1: Dict[str, int], pos2: Dict[str, int]) -> float:
        """Розраховує евклідову відстань між двома позиціями."""
        dx = pos1['x'] - pos2['x']
        dy = pos1['y'] - pos2['y']
        return math.sqrt(dx * dx + dy * dy)
    
    def _calculate_new_position(self, pos: Dict[str, int], direction: str) -> Dict[str, int]:
        """Повертає нову координату залежно від напрямку."""
        new_pos = pos.copy()
        
        if direction == 'up':
            new_pos['y'] -= 1
        elif direction == 'down':
            new_pos['y'] += 1
        elif direction == 'left':
            new_pos['x'] -= 1
        elif direction == 'right':
            new_pos['x'] += 1
        
        return new_pos
    
    def _is_valid_position(self, pos: Dict[str, int]) -> bool:
        """Перевіряє, що клітинка в межах арени й не зайнята."""
        # Контролюємо, щоб координати були в межах арени
        if (pos['x'] < 0 or pos['x'] >= self.game_state['arena_size'] or
            pos['y'] < 0 or pos['y'] >= self.game_state['arena_size']):
            return False
        
        # Перевіряємо перепони
        for obstacle in self.game_state['obstacles']:
            if obstacle['position'] == pos:
                return False
        
        # Перевіряємо, чи не зайнято іншими ботами
        for bot_pos in self.game_state['bot_positions'].values():
            if bot_pos == pos:
                return False
        
        return True
    
    def _get_weapon_range(self, weapon: str) -> int:
        """Повертає дальність дії зброї."""
        ranges = {
            'fist': 1,
            'sword': 1,
            'bow': 3,
            'staff': 2
        }
        return ranges.get(weapon, 1)
    
    def _get_weapon_damage(self, weapon: str) -> int:
        """Повертає базову шкоду зброї."""
        damages = {
            'fist': 10,
            'sword': 20,
            'bow': 15,
            'staff': 18
        }
        return damages.get(weapon, 10)
    
    def _should_end_game(self) -> bool:
        """Визначає, чи потрібно завершити матч."""
        # Завершуємо, якщо вичерпали ліміт ходів
        if self.turn_number >= self.max_turns:
            return True
        
        # Або якщо в живих залишився ≤1 бот
        alive_bots = [bot_id for bot_id, health in self.game_state['bot_health'].items() if health > 0]
        if len(alive_bots) <= 1:
            return True
        
        return False
    
    def _record_game_state(self):
        """Зберігає знімок стану для повтору."""
        state = {
            'turn': self.turn_number,
            'bot_positions': self.game_state['bot_positions'].copy(),
            'bot_health': self.game_state['bot_health'].copy(),
            'bot_energy': self.game_state['bot_energy'].copy(),
            'bot_armor': self.game_state['bot_armor'].copy(),
            'bot_weapons': self.game_state['bot_weapons'].copy(),
            'power_ups': self.game_state['power_ups'].copy(),
            'obstacles': self.game_state['obstacles'].copy(),
            'bot_metrics': {k: v.copy() for k, v in self.bot_metrics.items()}
        }
        self.replay_data.append(state)
    
    def _record_action(self, bot_id: str, action: BotAction, success: bool, execution_time: float = 0.0):
        """Фіксує дію бота для повтору."""
        action_record = {
            'turn': self.turn_number,
            'bot_id': bot_id,
            'action_type': action.action_type,
            'parameters': action.parameters,
            'success': success,
            'execution_time': execution_time
        }
        self.replay_data.append(action_record)
    
    def _add_detailed_step(self, description: str, details: Dict[str, Any]):
        """Додає людинозрозумілий запис до журналу бою."""
        step = {
            'turn': self.turn_number,
            'description': description,
            'details': details,
            'timestamp': time.time() - self.start_time if self.start_time else 0
        }
        self.detailed_steps.append(step)
