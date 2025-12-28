"""
Приклад Python-бота для платформи.
Демонструє базову структуру та необхідні методи.
"""

import random


class SampleBot:
    """
    Простий бот, що показує необхідний інтерфейс.
    Випадково рухається та збирає предмети.
    """
    
    def __init__(self):
        self.name = "Sample Python Bot"
        self.position = None
        self.game_config = None
    
    def initialize(self, bot_id, game_config):
        """
        Ініціалізуємо бота конфігурацією.
        
        Args:
            bot_id (str): унікальний ідентифікатор
            game_config (dict): параметри гри
        """
        self.bot_id = bot_id
        self.game_config = game_config
        print(f"Bot {bot_id} initialized with config: {game_config}")
    
    def get_action(self, observation):
        """
        Обчислює дію на основі спостереження.
        
        Args:
            observation (dict): видимий стан гри
            
        Returns:
            dict: дія з `action_type` та `parameters`
        """
        # Витягуємо потрібні дані
        my_position = observation.get('my_position', {'x': 0, 'y': 0})
        visible_items = observation.get('visible_items', [])
        available_actions = observation.get('available_actions', [])
        
        # Стратегія: якщо бачимо предмет — прямуємо до нього
        if visible_items:
            # Знаходимо найближчий предмет
            closest_item = min(visible_items, 
                             key=lambda item: abs(item['x'] - my_position['x']) + 
                                            abs(item['y'] - my_position['y']))
            
            # Рухаємось у його бік
            dx = closest_item['x'] - my_position['x']
            dy = closest_item['y'] - my_position['y']
            
            if dx > 0:
                return {'action_type': 'move', 'parameters': {'direction': 'right'}}
            elif dx < 0:
                return {'action_type': 'move', 'parameters': {'direction': 'left'}}
            elif dy > 0:
                return {'action_type': 'move', 'parameters': {'direction': 'down'}}
            elif dy < 0:
                return {'action_type': 'move', 'parameters': {'direction': 'up'}}
            else:
                # Вже стоїмо на предметі — підбираємо
                return {'action_type': 'collect', 'parameters': {}}
        
        # Якщо предметів не видно — рухаємось навмання
        directions = ['up', 'down', 'left', 'right']
        direction = random.choice(directions)
        return {'action_type': 'move', 'parameters': {'direction': direction}}
    
    def cleanup(self):
        """Прибираємо ресурси після гри."""
        print(f"Bot {self.bot_id} cleaning up")


# Приклад більш просунутого бота
class AdvancedBot:
    """
    Більш просунутий бот із складнішими стратегіями.
    """
    
    def __init__(self):
        self.name = "Advanced Python Bot"
        self.memory = []
        self.target_item = None
    
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
        self.game_config = game_config
        self.memory = []
        self.target_item = None
    
    def get_action(self, observation):
        my_position = observation.get('my_position', {'x': 0, 'y': 0})
        visible_items = observation.get('visible_items', [])
        my_score = observation.get('my_score', 0)
        
        # Store current state in memory
        self.memory.append({
            'position': my_position,
            'items': visible_items,
            'score': my_score
        })
        
        # Keep only last 10 states to avoid memory bloat
        if len(self.memory) > 10:
            self.memory = self.memory[-10:]
        
        # Strategy: prioritize high-value items
        if visible_items:
            # Sort items by value (descending)
            sorted_items = sorted(visible_items, key=lambda x: x.get('value', 0), reverse=True)
            target = sorted_items[0]
            
            # Move towards the highest value item
            dx = target['x'] - my_position['x']
            dy = target['y'] - my_position['y']
            
            if dx > 0:
                return {'action_type': 'move', 'parameters': {'direction': 'right'}}
            elif dx < 0:
                return {'action_type': 'move', 'parameters': {'direction': 'left'}}
            elif dy > 0:
                return {'action_type': 'move', 'parameters': {'direction': 'down'}}
            elif dy < 0:
                return {'action_type': 'move', 'parameters': {'direction': 'up'}}
            else:
                return {'action_type': 'collect', 'parameters': {}}
        
        # If no items visible, explore the board
        # Use a simple exploration pattern
        if len(self.memory) > 0:
            last_position = self.memory[-1]['position']
            if my_position == last_position:
                # We haven't moved, try a different direction
                return {'action_type': 'move', 'parameters': {'direction': 'right'}}
        
        # Default: move randomly
        directions = ['up', 'down', 'left', 'right']
        direction = random.choice(directions)
        return {'action_type': 'move', 'parameters': {'direction': direction}}
    
    def cleanup(self):
        print(f"Advanced bot {self.bot_id} cleaning up")
