#!/usr/bin/env python3
"""
Тестові приклади турнірів для платформи ботів.
Містить різні конфігурації для відпрацювання сценаріїв.
"""

# Приклад 1: Базовий турнір Python проти Python
BASIC_PYTHON_TOURNAMENT = {
    "name": "Basic Python Tournament",
    "game_type": "simple_game",
    "bots": [
        {
            "name": "Random Walker",
            "author": "Test User",
            "language": "python",
            "code": '''
class RandomWalker:
    def __init__(self):
        self.name = "Random Walker"
    
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
        print(f"Random Walker {bot_id} initialized")
    
    def get_action(self, observation):
        import random
        actions = ['move', 'collect', 'wait']
        action_type = random.choice(actions)
        
        if action_type == 'move':
            direction = random.choice(['up', 'down', 'left', 'right'])
            return {'action_type': 'move', 'parameters': {'direction': direction}}
        elif action_type == 'collect':
            return {'action_type': 'collect', 'parameters': {}}
        else:
            return {'action_type': 'wait', 'parameters': {}}
    
    def cleanup(self):
        print(f"Random Walker {self.bot_id} cleaning up")
'''
        },
        {
            "name": "Item Collector",
            "author": "Test User",
            "language": "python",
            "code": '''
class ItemCollector:
    def __init__(self):
        self.name = "Item Collector"
        self.target_item = None
    
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
        print(f"Item Collector {bot_id} initialized")
    
    def get_action(self, observation):
        my_pos = observation.get('my_position', {'x': 0, 'y': 0})
        visible_items = observation.get('visible_items', [])
        
        if visible_items:
            # Шукаємо найближчий предмет
            closest_item = min(visible_items, 
                             key=lambda item: abs(item['x'] - my_pos['x']) + 
                                            abs(item['y'] - my_pos['y']))
            
            # Рухаємось до предмета
            dx = closest_item['x'] - my_pos['x']
            dy = closest_item['y'] - my_pos['y']
            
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
        
        # Якщо предметів немає — рухаємось навмання
        import random
        direction = random.choice(['up', 'down', 'left', 'right'])
        return {'action_type': 'move', 'parameters': {'direction': direction}}
    
    def cleanup(self):
        print(f"Item Collector {self.bot_id} cleaning up")
'''
        }
    ]
}

# Приклад 2: Турнір «Агресивний проти Захисного»
AGGRESSIVE_DEFENSIVE_TOURNAMENT = {
    "name": "Aggressive vs Defensive",
    "game_type": "simple_game",
    "bots": [
        {
            "name": "Aggressive Hunter",
            "author": "Test User",
            "language": "python",
            "code": '''
class AggressiveHunter:
    def __init__(self):
        self.name = "Aggressive Hunter"
        self.target_bot = None
    
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
        print(f"Aggressive Hunter {bot_id} initialized")
    
    def get_action(self, observation):
        my_pos = observation.get('my_position', {'x': 0, 'y': 0})
        visible_items = observation.get('visible_items', [])
        
        # Пріоритезуємо найцінніший предмет з поправкою на дистанцію
        if visible_items:
            def priority(item):
                distance = abs(item['x'] - my_pos['x']) + abs(item['y'] - my_pos['y'])
                distance = max(distance, 1)
                return -(item.get('value', 1) / distance)
            
            target = min(visible_items, key=priority)
            dx = target['x'] - my_pos['x']
            dy = target['y'] - my_pos['y']
            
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
        
        # Якщо предметів не видно — рухаємось до центру поля
        center_x, center_y = 5, 5
        dx = center_x - my_pos['x']
        dy = center_y - my_pos['y']
        
        if abs(dx) >= abs(dy):
            if dx > 0:
                return {'action_type': 'move', 'parameters': {'direction': 'right'}}
            elif dx < 0:
                return {'action_type': 'move', 'parameters': {'direction': 'left'}}
        else:
            if dy > 0:
                return {'action_type': 'move', 'parameters': {'direction': 'down'}}
            elif dy < 0:
                return {'action_type': 'move', 'parameters': {'direction': 'up'}}
        
        # Запасний варіант — випадковий рух
        return {'action_type': 'move', 'parameters': {'direction': random.choice(['up', 'down', 'left', 'right'])}}
    
    def cleanup(self):
        print(f"Aggressive Hunter {self.bot_id} cleaning up")
'''
        },
        {
            "name": "Defensive Collector",
            "author": "Test User",
            "language": "python",
            "code": '''
class DefensiveCollector:
    def __init__(self):
        self.name = "Defensive Collector"
        self.last_position = None
    
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
        print(f"Defensive Collector {bot_id} initialized")
    
    def get_action(self, observation):
        my_pos = observation.get('my_position', {'x': 0, 'y': 0})
        visible_items = observation.get('visible_items', [])
        
        # Завжди ставимо пріоритет на підбір предметів
        if visible_items:
            # Сортуємо предмети за цінністю (спадання)
            sorted_items = sorted(visible_items, key=lambda x: x.get('value', 0), reverse=True)
            target = sorted_items[0]
            
            dx = target['x'] - my_pos['x']
            dy = target['y'] - my_pos['y']
            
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
        
        # Якщо предметів немає — системно досліджуємо поле
        import random
        direction = random.choice(['up', 'down', 'left', 'right'])
        return {'action_type': 'move', 'parameters': {'direction': direction}}
    
    def cleanup(self):
        print(f"Defensive Collector {self.bot_id} cleaning up")
'''
        }
    ]
}

# Приклад 3: Турнір з 4 ботами
MULTI_BOT_TOURNAMENT = {
    "name": "Four Bot Championship",
    "game_type": "simple_game",
    "bots": [
        {
            "name": "Speed Demon",
            "author": "Test User",
            "language": "python",
            "code": '''
class SpeedDemon:
    def __init__(self):
        self.name = "Speed Demon"
        self.direction = 'right'
        self.turn_count = 0
    
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
        print(f"Speed Demon {bot_id} initialized")
    
    def get_action(self, observation):
        self.turn_count += 1
        
        # Міняємо напрямок кожні 5 ходів
        if self.turn_count % 5 == 0:
            import random
            self.direction = random.choice(['up', 'down', 'left', 'right'])
        
        return {'action_type': 'move', 'parameters': {'direction': self.direction}}
    
    def cleanup(self):
        print(f"Speed Demon {self.bot_id} cleaning up")
'''
        },
        {
            "name": "Smart Collector",
            "author": "Test User",
            "language": "python",
            "code": '''
class SmartCollector:
    def __init__(self):
        self.name = "Smart Collector"
        self.visited_positions = set()
    
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
        print(f"Smart Collector {bot_id} initialized")
    
    def get_action(self, observation):
        my_pos = observation.get('my_position', {'x': 0, 'y': 0})
        pos_key = (my_pos['x'], my_pos['y'])
        self.visited_positions.add(pos_key)
        
        visible_items = observation.get('visible_items', [])
        
        if visible_items:
            # Шукаємо найцінніший предмет
            best_item = max(visible_items, key=lambda x: x.get('value', 0))
            
            dx = best_item['x'] - my_pos['x']
            dy = best_item['y'] - my_pos['y']
            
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
        
        # Досліджуємо невідвідані клітинки
        import random
        directions = ['up', 'down', 'left', 'right']
        random.shuffle(directions)
        
        for direction in directions:
            new_x, new_y = my_pos['x'], my_pos['y']
            if direction == 'up':
                new_y -= 1
            elif direction == 'down':
                new_y += 1
            elif direction == 'left':
                new_x -= 1
            elif direction == 'right':
                new_x += 1
            
            if (new_x, new_y) not in self.visited_positions and 0 <= new_x < 10 and 0 <= new_y < 10:
                return {'action_type': 'move', 'parameters': {'direction': direction}}
        
        # Якщо всі напрямки пройдено — рух випадково
        direction = random.choice(directions)
        return {'action_type': 'move', 'parameters': {'direction': direction}}
    
    def cleanup(self):
        print(f"Smart Collector {self.bot_id} cleaning up")
'''
        },
        {
            "name": "Cautious Explorer",
            "author": "Test User",
            "language": "python",
            "code": '''
class CautiousExplorer:
    def __init__(self):
        self.name = "Cautious Explorer"
        self.health_threshold = 30
    
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
        print(f"Cautious Explorer {bot_id} initialized")
    
    def get_action(self, observation):
        my_health = observation.get('my_health', 100)
        visible_items = observation.get('visible_items', [])
        
        # Якщо мало здоровʼя — шукаємо аптечки
        if my_health < self.health_threshold:
            health_items = [item for item in visible_items if item.get('type') == 'health']
            if health_items:
                closest_health = min(health_items, 
                                    key=lambda item: abs(item['x'] - observation['my_position']['x']) + 
                                                   abs(item['y'] - observation['my_position']['y']))
                
                dx = closest_health['x'] - observation['my_position']['x']
                dy = closest_health['y'] - observation['my_position']['y']
                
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
        
        # Інакше збираємо будь-які предмети
        if visible_items:
            closest_item = min(visible_items, 
                             key=lambda item: abs(item['x'] - observation['my_position']['x']) + 
                                            abs(item['y'] - observation['my_position']['y']))
            
            dx = closest_item['x'] - observation['my_position']['x']
            dy = closest_item['y'] - observation['my_position']['y']
            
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
        
        # Якщо предметів немає — рухаємось до центру
        center_x, center_y = 5, 5
        dx = center_x - observation['my_position']['x']
        dy = center_y - observation['my_position']['y']
        
        if dx > 0:
            return {'action_type': 'move', 'parameters': {'direction': 'right'}}
        elif dx < 0:
            return {'action_type': 'move', 'parameters': {'direction': 'left'}}
        elif dy > 0:
            return {'action_type': 'move', 'parameters': {'direction': 'down'}}
        elif dy < 0:
            return {'action_type': 'move', 'parameters': {'direction': 'up'}}
        else:
            return {'action_type': 'wait', 'parameters': {}}
    
    def cleanup(self):
        print(f"Cautious Explorer {self.bot_id} cleaning up")
'''
        },
        {
            "name": "Random Warrior",
            "author": "Test User",
            "language": "python",
            "code": '''
class RandomWarrior:
    def __init__(self):
        self.name = "Random Warrior"
        self.aggression_level = 0.3
    
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
        print(f"Random Warrior {bot_id} initialized")
    
    def get_action(self, observation):
        import random
        
        my_pos = observation.get('my_position', {'x': 0, 'y': 0})
        visible_items = observation.get('visible_items', [])
        
        if visible_items:
            if random.random() < self.aggression_level:
                # Агресивний: женеться за найціннішим жетоном
                target = max(visible_items, key=lambda item: item.get('value', 0))
            else:
                # Пасивний: бере найближчий жетон
                target = min(visible_items, key=lambda item: abs(item['x'] - my_pos['x']) + abs(item['y'] - my_pos['y']))
            
            dx = target['x'] - my_pos['x']
            dy = target['y'] - my_pos['y']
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
        
        # Якщо нікого не видно — блукаємо випадково
        direction = random.choice(['up', 'down', 'left', 'right'])
        return {'action_type': 'move', 'parameters': {'direction': direction}}
    
    def cleanup(self):
        print(f"Random Warrior {self.bot_id} cleaning up")
'''
        }
    ]
}

# Приклад 4: Командний турнір зі збору жетонів
TEAM_COLLECT_TOURNAMENT = {
    "name": "Командний збір Очок перемоги",
    "game_type": "simple_team_game",
    "bots": [
        {
            "name": "Team Alpha Scout",
            "author": "Test User",
            "language": "python",
            "code": '''
class TeamAlphaScout:
    def __init__(self):
        self.name = "Team Alpha Scout"
    
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
    
    def get_action(self, observation):
        my_pos = observation.get('my_position', {'x': 0, 'y': 0})
        visible_items = observation.get('visible_items', [])
        if visible_items:
            target = min(visible_items, key=lambda item: abs(item['x'] - my_pos['x']) + abs(item['y'] - my_pos['y']))
            dx = target['x'] - my_pos['x']
            dy = target['y'] - my_pos['y']
            if dx > 0:
                return {'action_type': 'move', 'parameters': {'direction': 'right'}}
            if dx < 0:
                return {'action_type': 'move', 'parameters': {'direction': 'left'}}
            if dy > 0:
                return {'action_type': 'move', 'parameters': {'direction': 'down'}}
            if dy < 0:
                return {'action_type': 'move', 'parameters': {'direction': 'up'}}
            return {'action_type': 'collect', 'parameters': {}}
        return {'action_type': 'move', 'parameters': {'direction': 'right'}}
    
    def cleanup(self):
        pass
'''
        },
        {
            "name": "Team Alpha Defender",
            "author": "Test User",
            "language": "python",
            "code": '''
class TeamAlphaDefender:
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
        self.direction = 'down'
    
    def get_action(self, observation):
        my_pos = observation.get('my_position', {'x': 0, 'y': 0})
        visible_items = observation.get('visible_items', [])
        if visible_items:
            best = max(visible_items, key=lambda item: item.get('value', 1))
            dx = best['x'] - my_pos['x']
            dy = best['y'] - my_pos['y']
            if dx > 0:
                return {'action_type': 'move', 'parameters': {'direction': 'right'}}
            if dx < 0:
                return {'action_type': 'move', 'parameters': {'direction': 'left'}}
            if dy > 0:
                return {'action_type': 'move', 'parameters': {'direction': 'down'}}
            if dy < 0:
                return {'action_type': 'move', 'parameters': {'direction': 'up'}}
            return {'action_type': 'collect', 'parameters': {}}
        return {'action_type': 'move', 'parameters': {'direction': self.direction}}
    
    def cleanup(self):
        pass
'''
        },
        {
            "name": "Team Beta Hunter",
            "author": "Test User",
            "language": "python",
            "code": '''
class TeamBetaHunter:
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
    
    def get_action(self, observation):
        my_pos = observation.get('my_position', {'x': 0, 'y': 0})
        visible_items = observation.get('visible_items', [])
        if visible_items:
            target = visible_items[0]
            dx = target['x'] - my_pos['x']
            dy = target['y'] - my_pos['y']
            if abs(dx) >= abs(dy):
                return {'action_type': 'move', 'parameters': {'direction': 'right' if dx > 0 else 'left'}}
            else:
                return {'action_type': 'move', 'parameters': {'direction': 'down' if dy > 0 else 'up'}}
        return {'action_type': 'move', 'parameters': {'direction': 'up'}}
    
    def cleanup(self):
        pass
'''
        },
        {
            "name": "Team Beta Support",
            "author": "Test User",
            "language": "python",
            "code": '''
import random

class TeamBetaSupport:
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
    
    def get_action(self, observation):
        my_pos = observation.get('my_position', {'x': 0, 'y': 0})
        visible_items = observation.get('visible_items', [])
        if visible_items:
            closest = min(visible_items, key=lambda item: abs(item['x'] - my_pos['x']) + abs(item['y'] - my_pos['y']))
            dx = closest['x'] - my_pos['x']
            dy = closest['y'] - my_pos['y']
            if dx > 0:
                return {'action_type': 'move', 'parameters': {'direction': 'right'}}
            if dx < 0:
                return {'action_type': 'move', 'parameters': {'direction': 'left'}}
            if dy > 0:
                return {'action_type': 'move', 'parameters': {'direction': 'down'}}
            if dy < 0:
                return {'action_type': 'move', 'parameters': {'direction': 'up'}}
            return {'action_type': 'collect', 'parameters': {}}
        return {'action_type': 'move', 'parameters': {'direction': random.choice(['up', 'down', 'left', 'right'])}}
    
    def cleanup(self):
        pass
'''
        }
    ]
}

# Приклад 5: Турнір Python проти Java (якщо підтримується Docker)
PYTHON_JAVA_TOURNAMENT = {
    "name": "Python vs Java Championship",
    "game_type": "simple_game",
    "bots": [
        {
            "name": "Python Master",
            "author": "Test User",
            "language": "python",
            "code": '''
class PythonMaster:
    def __init__(self):
        self.name = "Python Master"
        self.strategy = "balanced"
    
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
        print(f"Python Master {bot_id} initialized")
    
    def get_action(self, observation):
        my_pos = observation.get('my_position', {'x': 0, 'y': 0})
        my_score = observation.get('my_score', 0)
        visible_items = observation.get('visible_items', [])
        
        if visible_items:
            if my_score < 10:
                # На початку цілить у найцінніші предмети
                target = max(visible_items, key=lambda item: item.get('value', 0))
            else:
                # У кінці гри мінімізує шлях до цілі
                target = min(
                    visible_items,
                    key=lambda item: (
                        abs(item['x'] - my_pos['x']) + abs(item['y'] - my_pos['y']),
                        -item.get('value', 0)
                    )
                )
            
            dx = target['x'] - my_pos['x']
            dy = target['y'] - my_pos['y']
            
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
        
        # У середині/кінці гри: стратегічний рух (або випадкове дослідження)
        import random
        direction = random.choice(['up', 'down', 'left', 'right'])
        return {'action_type': 'move', 'parameters': {'direction': direction}}
    
    def cleanup(self):
        print(f"Python Master {self.bot_id} cleaning up")
'''
        },
        {
            "name": "Java Champion",
            "author": "Test User",
            "language": "java",
            "code": '''
import java.util.*;

public class JavaChampion {
    private String botId;
    private Map<String, Object> gameConfig;
    private Random random;
    
    public JavaChampion() {
        this.random = new Random();
    }
    
    public void initialize(String botId, Map<String, Object> gameConfig) {
        this.botId = botId;
        this.gameConfig = gameConfig;
        System.out.println("Java Champion " + botId + " initialized");
    }
    
    public Map<String, Object> getAction(Map<String, Object> observation) {
        @SuppressWarnings("unchecked")
        Map<String, Object> myPosition = (Map<String, Object>) observation.getOrDefault("my_position", new HashMap<>());
        @SuppressWarnings("unchecked")
        List<Map<String, Object>> visibleItems = (List<Map<String, Object>>) observation.getOrDefault("visible_items", new ArrayList<>());
        
        if (!visibleItems.isEmpty()) {
            // Find highest value item
            Map<String, Object> bestItem = visibleItems.stream()
                .max(Comparator.comparing(item -> ((Number) item.getOrDefault("value", 0)).doubleValue()))
                .orElse(visibleItems.get(0));
            
            int dx = ((Number) bestItem.get("x")).intValue() - ((Number) myPosition.get("x")).intValue();
            int dy = ((Number) bestItem.get("y")).intValue() - ((Number) myPosition.get("y")).intValue();
            
            Map<String, Object> action = new HashMap<>();
            action.put("action_type", "move");
            
            Map<String, Object> parameters = new HashMap<>();
            if (dx > 0) {
                parameters.put("direction", "right");
            } else if (dx < 0) {
                parameters.put("direction", "left");
            } else if (dy > 0) {
                parameters.put("direction", "down");
            } else if (dy < 0) {
                parameters.put("direction", "up");
            } else {
                action.put("action_type", "collect");
                action.put("parameters", new HashMap<>());
                return action;
            }
            
            action.put("parameters", parameters);
            return action;
        }
        
        // If no items, move randomly
        String[] directions = {"up", "down", "left", "right"};
        String direction = directions[random.nextInt(directions.length)];
        
        Map<String, Object> action = new HashMap<>();
        action.put("action_type", "move");
        Map<String, Object> parameters = new HashMap<>();
        parameters.put("direction", direction);
        action.put("parameters", parameters);
        
        return action;
    }
    
    public void cleanup() {
        System.out.println("Java Champion " + botId + " cleaning up");
    }
}
'''
        }
    ]
}

# Приклад 6: Стрес-тест із багатьма ботами
STRESS_TEST_TOURNAMENT = {
    "name": "Stress Test - 8 Bots",
    "game_type": "simple_game",
    "bots": [
        {
            "name": f"Bot {i+1}",
            "author": "Test User",
            "language": "python",
            "code": f'''
class Bot{i+1}:
    def __init__(self):
        self.name = "Bot {i+1}"
        self.id = {i}
    
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
        print(f"Bot {i+1} {{bot_id}} initialized")
    
    def get_action(self, observation):
        import random
        actions = ['move', 'collect', 'wait']
        action_type = random.choice(actions)
        
        if action_type == 'move':
            direction = random.choice(['up', 'down', 'left', 'right'])
            return {{'action_type': 'move', 'parameters': {{'direction': direction}}}}
        elif action_type == 'collect':
            return {{'action_type': 'collect', 'parameters': {{}}}}
        else:
            return {{'action_type': 'wait', 'parameters': {{}}}}
    
    def cleanup(self):
        print(f"Bot {i+1} {{self.bot_id}} cleaning up")
'''
        } for i in range(8)
    ]
}

# Приклад 7: Турнір у бойовому режимі
FIGHTING_TOURNAMENT = {
    "name": "Arena Combat Championship",
    "game_type": "fighting_game",
    "bots": [
        {
            "name": "Aggressive Warrior",
            "author": "Test User",
            "language": "python",
            "code": '''
class AggressiveWarrior:
    def __init__(self):
        self.name = "Aggressive Warrior"
        self.target = None
    
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
        print(f"Aggressive Warrior {bot_id} initialized")
    
    def get_action(self, observation):
        my_pos = observation.get('my_position', {'x': 0, 'y': 0})
        my_health = observation.get('my_health', 100)
        my_energy = observation.get('my_energy', 50)
        visible_bots = observation.get('visible_bots', [])
        
        # Шукаємо найближчого ворога
        if visible_bots:
            closest_enemy = min(visible_bots, key=lambda bot: bot['distance'])
            
            # Якщо на відстані удару — атакуємо
            if closest_enemy['distance'] <= 1:
                if my_energy >= 10:
                    return {'action_type': 'attack', 'parameters': {'target': closest_enemy['id']}}
                else:
                    return {'action_type': 'wait', 'parameters': {}}
            
            # Інакше наближаємось
            dx = closest_enemy['position']['x'] - my_pos['x']
            dy = closest_enemy['position']['y'] - my_pos['y']
            
            if abs(dx) > abs(dy):
                direction = 'right' if dx > 0 else 'left'
            else:
                direction = 'down' if dy > 0 else 'up'
            
            return {'action_type': 'move', 'parameters': {'direction': direction}}
        
        # Якщо ворогів не видно — рух випадково
        import random
        direction = random.choice(['up', 'down', 'left', 'right'])
        return {'action_type': 'move', 'parameters': {'direction': direction}}
    
    def cleanup(self):
        print(f"Aggressive Warrior {self.bot_id} cleaning up")
'''
        },
        {
            "name": "Defensive Guardian",
            "author": "Test User",
            "language": "python",
            "code": '''
class DefensiveGuardian:
    def __init__(self):
        self.name = "Defensive Guardian"
        self.defense_mode = False
    
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
        print(f"Defensive Guardian {bot_id} initialized")
    
    def get_action(self, observation):
        my_pos = observation.get('my_position', {'x': 0, 'y': 0})
        my_health = observation.get('my_health', 100)
        my_energy = observation.get('my_energy', 50)
        visible_bots = observation.get('visible_bots', [])
        visible_power_ups = observation.get('visible_power_ups', [])
        
        # Коли здоровʼя низьке — шукаємо лікування
        if my_health < 50:
            if visible_power_ups:
                health_power_ups = [pu for pu in visible_power_ups if pu['type'] == 'health']
                if health_power_ups:
                    closest_health = min(health_power_ups, key=lambda pu: pu['distance'])
                    if closest_health['distance'] == 0:
                        return {'action_type': 'use_power_up', 'parameters': {}}
                    else:
                        # Рухаємось до аптечки
                        dx = closest_health['position']['x'] - my_pos['x']
                        dy = closest_health['position']['y'] - my_pos['y']
                        direction = 'right' if dx > 0 else 'left' if dx < 0 else ('down' if dy > 0 else 'up')
                        return {'action_type': 'move', 'parameters': {'direction': direction}}
        
        # Якщо вороги поряд — захищаємося
        if visible_bots:
            close_enemies = [bot for bot in visible_bots if bot['distance'] <= 2]
            if close_enemies and my_energy >= 5:
                return {'action_type': 'defend', 'parameters': {}}
        
        # За низької енергії — очікуємо
        if my_energy < 20:
            return {'action_type': 'wait', 'parameters': {}}
        
        # Інакше прямуємо до бонусів чи ворогів
        if visible_power_ups:
            closest_power_up = min(visible_power_ups, key=lambda pu: pu['distance'])
            if closest_power_up['distance'] == 0:
                return {'action_type': 'use_power_up', 'parameters': {}}
            else:
                dx = closest_power_up['position']['x'] - my_pos['x']
                dy = closest_power_up['position']['y'] - my_pos['y']
                direction = 'right' if dx > 0 else 'left' if dx < 0 else ('down' if dy > 0 else 'up')
                return {'action_type': 'move', 'parameters': {'direction': direction}}
        
        # Якщо немає цілей — рух довільно
        import random
        direction = random.choice(['up', 'down', 'left', 'right'])
        return {'action_type': 'move', 'parameters': {'direction': direction}}
    
    def cleanup(self):
        print(f"Defensive Guardian {self.bot_id} cleaning up")
'''
        },
        {
            "name": "Tactical Fighter",
            "author": "Test User",
            "language": "python",
            "code": '''
class TacticalFighter:
    def __init__(self):
        self.name = "Tactical Fighter"
        self.last_action = None
    
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
        print(f"Tactical Fighter {bot_id} initialized")
    
    def get_action(self, observation):
        my_pos = observation.get('my_position', {'x': 0, 'y': 0})
        my_health = observation.get('my_health', 100)
        my_energy = observation.get('my_energy', 50)
        my_weapon = observation.get('my_weapon', 'fist')
        visible_bots = observation.get('visible_bots', [])
        visible_power_ups = observation.get('visible_power_ups', [])
        
        # Тактичне ухвалення рішення
        if visible_bots:
            # Знаходимо найслабшого противника
            weakest_enemy = min(visible_bots, key=lambda bot: bot['health'])
            
            # Якщо вистачає енергії й ворог близько — спецатака
            if my_energy >= 30 and weakest_enemy['distance'] <= 3:
                return {'action_type': 'special_attack', 'parameters': {'target': weakest_enemy['id']}}
            
            # Якщо ворог у радіусі зброї — атакуємо
            weapon_range = 1 if my_weapon == 'fist' else 2 if my_weapon == 'staff' else 3 if my_weapon == 'bow' else 1
            if weakest_enemy['distance'] <= weapon_range and my_energy >= 10:
                return {'action_type': 'attack', 'parameters': {'target': weakest_enemy['id']}}
            
            # Інакше підходимо
            dx = weakest_enemy['position']['x'] - my_pos['x']
            dy = weakest_enemy['position']['y'] - my_pos['y']
            
            if abs(dx) > abs(dy):
                direction = 'right' if dx > 0 else 'left'
            else:
                direction = 'down' if dy > 0 else 'up'
            
            return {'action_type': 'move', 'parameters': {'direction': direction}}
        
        # Шукаємо бонуси зброї
        if visible_power_ups:
            weapon_power_ups = [pu for pu in visible_power_ups if pu['type'] == 'weapon']
            if weapon_power_ups:
                closest_weapon = min(weapon_power_ups, key=lambda pu: pu['distance'])
                if closest_weapon['distance'] == 0:
                    return {'action_type': 'use_power_up', 'parameters': {}}
                else:
                    dx = closest_weapon['position']['x'] - my_pos['x']
                    dy = closest_weapon['position']['y'] - my_pos['y']
                    direction = 'right' if dx > 0 else 'left' if dx < 0 else ('down' if dy > 0 else 'up')
                    return {'action_type': 'move', 'parameters': {'direction': direction}}
        
        # Коли мало здоровʼя — шукаємо лікування
        if my_health < 60:
            health_power_ups = [pu for pu in visible_power_ups if pu['type'] == 'health']
            if health_power_ups:
                closest_health = min(health_power_ups, key=lambda pu: pu['distance'])
                if closest_health['distance'] == 0:
                    return {'action_type': 'use_power_up', 'parameters': {}}
                else:
                    dx = closest_health['position']['x'] - my_pos['x']
                    dy = closest_health['position']['y'] - my_pos['y']
                    direction = 'right' if dx > 0 else 'left' if dx < 0 else ('down' if dy > 0 else 'up')
                    return {'action_type': 'move', 'parameters': {'direction': direction}}
        
        # Для розвідки — випадковий рух
        import random
        direction = random.choice(['up', 'down', 'left', 'right'])
        return {'action_type': 'move', 'parameters': {'direction': direction}}
    
    def cleanup(self):
        print(f"Tactical Fighter {self.bot_id} cleaning up")
'''
        }
    ]
}

# Приклад 8: Турнір логічних пазлів
LOGIC_PUZZLE_TOURNAMENT = {
    "name": "Logic Puzzle Championship",
    "game_type": "simple_game",  # Поки що використовуємо просту гру, можна розширити
    "bots": [
        {
            "name": "Logical Thinker",
            "author": "Test User",
            "language": "python",
            "code": '''
class LogicalThinker:
    def __init__(self):
        self.name = "Logical Thinker"
        self.visited_positions = set()
        self.target_items = []
    
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
        print(f"Logical Thinker {bot_id} initialized")
    
    def get_action(self, observation):
        my_pos = observation.get('my_position', {'x': 0, 'y': 0})
        visible_items = observation.get('visible_items', [])
        
        # Позначаємо поточну клітинку як відвідану
        pos_key = (my_pos['x'], my_pos['y'])
        self.visited_positions.add(pos_key)
        
        # Вищий пріоритет — дорогі предмети
        if visible_items:
            # Сортуємо за цінністю (спадною)
            sorted_items = sorted(visible_items, key=lambda item: item.get('value', 0), reverse=True)
            target_item = sorted_items[0]
            
            # Обчислюємо шлях до цілі
            dx = target_item['x'] - my_pos['x']
            dy = target_item['y'] - my_pos['y']
            
            if dx == 0 and dy == 0:
                return {'action_type': 'collect', 'parameters': {}}
            
            # Рухаємось у напрямку цілі
            if abs(dx) > abs(dy):
                direction = 'right' if dx > 0 else 'left'
            else:
                direction = 'down' if dy > 0 else 'up'
            
            return {'action_type': 'move', 'parameters': {'direction': direction}}
        
        # Якщо предметів немає — системно досліджуємо
        directions = ['up', 'down', 'left', 'right']
        for direction in directions:
            new_x, new_y = my_pos['x'], my_pos['y']
            if direction == 'up':
                new_y -= 1
            elif direction == 'down':
                new_y += 1
            elif direction == 'left':
                new_x -= 1
            elif direction == 'right':
                new_x += 1
            
            # Перевіряємо, чи веде напрямок у нову область
            if (new_x, new_y) not in self.visited_positions and 0 <= new_x < 10 and 0 <= new_y < 10:
                return {'action_type': 'move', 'parameters': {'direction': direction}}
        
        # Якщо всі напрямки вичерпано — рух випадково
        import random
        direction = random.choice(directions)
        return {'action_type': 'move', 'parameters': {'direction': direction}}
    
    def cleanup(self):
        print(f"Logical Thinker {self.bot_id} cleaning up")
'''
        },
        {
            "name": "Pattern Analyzer",
            "author": "Test User",
            "language": "python",
            "code": '''
class PatternAnalyzer:
    def __init__(self):
        self.name = "Pattern Analyzer"
        self.item_patterns = {}
        self.last_positions = []
    
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
        print(f"Pattern Analyzer {bot_id} initialized")
    
    def get_action(self, observation):
        my_pos = observation.get('my_position', {'x': 0, 'y': 0})
        visible_items = observation.get('visible_items', [])
        
        # Ведемо історію позицій
        self.last_positions.append(my_pos)
        if len(self.last_positions) > 10:
            self.last_positions.pop(0)
        
        # Аналізуємо патерни появи предметів
        for item in visible_items:
            item_type = item.get('type', 'unknown')
            if item_type not in self.item_patterns:
                self.item_patterns[item_type] = []
            self.item_patterns[item_type].append(item['position'])
        
        # Якщо предмети видно — йдемо до найпоширенішого типу
        if visible_items:
            # Групуємо предмети за типом
            type_counts = {}
            for item in visible_items:
                item_type = item.get('type', 'unknown')
                type_counts[item_type] = type_counts.get(item_type, 0) + 1
            
            # Знаходимо найчастіший тип
            most_common_type = max(type_counts.keys(), key=lambda t: type_counts[t])
            target_items = [item for item in visible_items if item.get('type') == most_common_type]
            
            if target_items:
                # Рухаємось до найближчого предмета потрібного типу
                closest_item = min(target_items, 
                                 key=lambda item: abs(item['x'] - my_pos['x']) + abs(item['y'] - my_pos['y']))
                
                dx = closest_item['x'] - my_pos['x']
                dy = closest_item['y'] - my_pos['y']
                
                if dx == 0 and dy == 0:
                    return {'action_type': 'collect', 'parameters': {}}
                
                if abs(dx) > abs(dy):
                    direction = 'right' if dx > 0 else 'left'
                else:
                    direction = 'down' if dy > 0 else 'up'
                
                return {'action_type': 'move', 'parameters': {'direction': direction}}
        
        # Якщо предметів нема — рухаємося спіраллю
        import random
        # Намагаймося оминати нещодавно відвідані клітинки
        directions = ['up', 'down', 'left', 'right']
        random.shuffle(directions)
        
        for direction in directions:
            new_x, new_y = my_pos['x'], my_pos['y']
            if direction == 'up':
                new_y -= 1
            elif direction == 'down':
                new_y += 1
            elif direction == 'left':
                new_x -= 1
            elif direction == 'right':
                new_x += 1
            
            # Перевіряємо, чи була клітинка вже відвідана
            recent_positions = [(p['x'], p['y']) for p in self.last_positions[-5:]]
            if (new_x, new_y) not in recent_positions and 0 <= new_x < 10 and 0 <= new_y < 10:
                return {'action_type': 'move', 'parameters': {'direction': direction}}
        
        # Запасний варіант — випадковий рух
        direction = random.choice(directions)
        return {'action_type': 'move', 'parameters': {'direction': direction}}
    
    def cleanup(self):
        print(f"Pattern Analyzer {self.bot_id} cleaning up")
'''
        }
    ]
}

# Усі приклади турнірів
TOURNAMENT_EXAMPLES = {
    "basic_python": BASIC_PYTHON_TOURNAMENT,
    "aggressive_defensive": AGGRESSIVE_DEFENSIVE_TOURNAMENT,
    "multi_bot": MULTI_BOT_TOURNAMENT,
    "team_collect": TEAM_COLLECT_TOURNAMENT,
    "python_java": PYTHON_JAVA_TOURNAMENT,
    "stress_test": STRESS_TEST_TOURNAMENT,
    "fighting_championship": FIGHTING_TOURNAMENT,
    "logic_puzzle": LOGIC_PUZZLE_TOURNAMENT
}

def get_tournament_example(name):
    """Повертає приклад турніру за назвою."""
    return TOURNAMENT_EXAMPLES.get(name)

def list_tournament_examples():
    """Перелічує всі доступні приклади турнірів."""
    return list(TOURNAMENT_EXAMPLES.keys())

def print_tournament_example(name):
    """Виводить коротку інформацію про приклад турніру."""
    example = get_tournament_example(name)
    if example:
        print(f"Турнір: {example['name']}")
        print(f"Тип гри: {example['game_type']}")
        print(f"Кількість ботів: {len(example['bots'])}")
        print("Боти:")
        for i, bot in enumerate(example['bots']):
            print(f"  {i+1}. {bot['name']} ({bot['language']})")
        print()
    else:
        print(f"Приклад турніру '{name}' не знайдено.")
        print(f"Доступні приклади: {list_tournament_examples()}")

if __name__ == "__main__":
    print("🏆 Приклади турнірів ботів")
    print("=" * 40)
    
    for name in list_tournament_examples():
        print_tournament_example(name)
