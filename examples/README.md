# 🧪 Tournament Testing Examples

This directory contains comprehensive examples and test cases for the AI Bots Tournament Platform.

## 📁 Files Overview

- `test_tournaments.py` - Tournament examples with different bot strategies
- `run_test_tournaments.py` - API-based testing script (requires web server)
- `manual_test_tournaments.py` - Direct testing script (no web server needed)
- `sample_python_bot.py` - Sample Python bot implementations
- `sample_java_bot.java` - Sample Java bot implementation

## 🚀 Quick Testing

### Option 1: Manual Testing (No Web Server Required)
```bash
cd examples
python manual_test_tournaments.py
```

### Option 2: API Testing (Web Server Required)
1. Start the platform: `python main.py`
2. Run tests: `python examples/run_test_tournaments.py`

## 🏆 Tournament Examples

### 1. Basic Python Tournament
- **Bots**: Random Walker vs Item Collector
- **Strategy**: Simple random movement vs item-focused collection
- **Use Case**: Basic functionality testing

### 2. Aggressive vs Defensive
- **Bots**: Aggressive Hunter vs Defensive Collector
- **Strategy**: Aggressive center-seeking vs defensive item collection
- **Use Case**: Testing different behavioral patterns

### 3. Four Bot Championship
- **Bots**: Speed Demon, Smart Collector, Cautious Explorer, Random Warrior
- **Strategy**: Multiple different approaches in one tournament
- **Use Case**: Multi-bot tournament testing

### 4. Python vs Java Championship
- **Bots**: Python Master vs Java Champion
- **Strategy**: Cross-language competition
- **Use Case**: Testing multi-language support

### 5. Stress Test (8 Bots)
- **Bots**: 8 simple random bots
- **Strategy**: Random movement and collection
- **Use Case**: Performance and scalability testing

## 🤖 Bot Strategies Explained

### Random Walker
- **Behavior**: Randomly chooses between move, collect, and wait
- **Movement**: Random direction selection
- **Use Case**: Baseline testing

### Item Collector
- **Behavior**: Focuses on collecting visible items
- **Movement**: Moves towards closest item
- **Use Case**: Item collection strategy testing

### Aggressive Hunter
- **Behavior**: Moves towards center to find other bots
- **Health Management**: Collects items when health is low
- **Use Case**: Aggressive strategy testing

### Defensive Collector
- **Behavior**: Prioritizes item collection over confrontation
- **Strategy**: Always tries to collect highest value items
- **Use Case**: Defensive strategy testing

### Smart Collector
- **Behavior**: Remembers visited positions
- **Strategy**: Explores unvisited areas systematically
- **Use Case**: Memory-based strategy testing

### Cautious Explorer
- **Behavior**: Health-aware decision making
- **Strategy**: Prioritizes health items when low on health
- **Use Case**: Health management testing

## 🧪 Running Specific Tests

### Test Individual Tournament
```python
from test_tournaments import TOURNAMENT_EXAMPLES
from manual_test_tournaments import test_tournament_directly

# Test basic Python tournament
tournament_data = TOURNAMENT_EXAMPLES['basic_python']
test_tournament_directly('basic_python', tournament_data)
```

### Test Custom Tournament
```python
custom_tournament = {
    "name": "My Custom Tournament",
    "game_type": "simple_game",
    "bots": [
        {
            "name": "My Bot",
            "author": "Your Name",
            "language": "python",
            "code": '''
class MyBot:
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
    
    def get_action(self, observation):
        return {'action_type': 'move', 'parameters': {'direction': 'up'}}
    
    def cleanup(self):
        pass
'''
        }
    ]
}

test_tournament_directly('custom', custom_tournament)
```

## 📊 Expected Results

### Successful Tournament Output
```
🏆 Testing Tournament: Basic Python Tournament
==================================================
1. Creating tournament...
✅ Tournament created with ID: 1
2. Checking tournament status...
✅ Status: created
   Bots: 2
3. Running tournament...
✅ Tournament completed!
4. Tournament Results:
   🏆 Winner: bot_1
   📊 Final Scores:
      bot_1: 15.0 points
      bot_0: 8.0 points
   ⏱️  Duration: 2.34 seconds
   🔄 Total Turns: 45
```

## 🔧 Troubleshooting

### Common Issues

1. **Import Errors**: Make sure you're running from the project root directory
2. **Database Errors**: The system uses in-memory SQLite for testing
3. **Bot Execution Errors**: Check that bot code is syntactically correct
4. **Game Engine Errors**: Ensure all required methods are implemented

### Debug Mode
```python
# Enable debug output
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 🎯 Testing Checklist

- [ ] Basic tournament creation works
- [ ] Bot validation works for Python
- [ ] Bot validation works for Java (if Docker is available)
- [ ] Tournament execution completes successfully
- [ ] Results are returned with scores
- [ ] Multiple bots can compete
- [ ] Different strategies produce different results
- [ ] Error handling works for invalid bot code
- [ ] Game engine processes all actions correctly

## 📈 Performance Testing

### Load Testing
- Run stress test tournament (8 bots)
- Monitor execution time
- Check memory usage
- Verify all bots complete successfully

### Scalability Testing
- Test with different numbers of bots (2, 4, 8, 16)
- Measure execution time vs bot count
- Check for memory leaks
- Verify consistent results

## 🎮 Game Testing

### Game Mechanics
- [ ] Bots can move in all directions
- [ ] Item collection works correctly
- [ ] Health system functions properly
- [ ] Game ends after maximum turns
- [ ] Scoring is calculated correctly
- [ ] Replay data is recorded

### Edge Cases
- [ ] Bots with invalid code are handled gracefully
- [ ] Empty observation handling
- [ ] Maximum turn limit enforcement
- [ ] Bot timeout handling
- [ ] Memory cleanup after games

## 📝 Adding New Test Cases

1. Create new tournament configuration in `test_tournaments.py`
2. Add bot implementations with different strategies
3. Test the new configuration with `manual_test_tournaments.py`
4. Document the new test case in this README

## 🤝 Contributing

When adding new test cases:
- Follow the existing naming conventions
- Include clear documentation
- Test with both Python and Java bots
- Ensure tests are deterministic where possible
- Add performance benchmarks for complex scenarios
