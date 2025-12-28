#!/usr/bin/env python3
"""
Скрипт для ручного тестування турнірів.
Перевіряє систему без запуску веб-сервера.
"""

import sys
import os

# Додаємо батьківську директорію до PATH для імпортів
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.models import Base, Tournament, Bot, Game
from src.tournament.tournament_manager import TournamentManagerImpl
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from test_tournaments import TOURNAMENT_EXAMPLES

def test_tournament_directly(tournament_name, tournament_data):
    """Запускає турнір безпосередньо через менеджер."""
    print(f"\n🏆 Testing Tournament: {tournament_data['name']}")
    print("=" * 50)
    
    # Створюємо in-memory базу
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    db_session = SessionLocal()
    tm = TournamentManagerImpl(db_session)
    
    try:
        # Створюємо турнір
        print("1. Creating tournament...")
        tournament_id = tm.create_tournament(
            tournament_data['name'],
            tournament_data['game_type'],
            tournament_data['bots']
        )
        print(f"✅ Tournament created with ID: {tournament_id}")
        
        # Перевіряємо статус
        print("2. Checking tournament status...")
        status = tm.get_tournament_status(tournament_id)
        print(f"✅ Status: {status.get('status', 'unknown')}")
        print(f"   Bots: {status.get('bot_count', 0)}")
        
        # Запускаємо турнір
        print("3. Running tournament...")
        results = tm.run_tournament(tournament_id)
        
        if not results or 'error' in results:
            print(f"❌ Tournament failed: {results.get('error', 'Unknown error')}")
            return False
        
        print("✅ Tournament completed!")
        
        # Відображаємо результати
        print("4. Tournament Results:")
        if 'winner' in results:
            print(f"   🏆 Winner: {results['winner']}")
        
        if 'scores' in results:
            print("   📊 Final Scores:")
            sorted_scores = sorted(results['scores'].items(), key=lambda x: x[1], reverse=True)
            for bot, score in sorted_scores:
                print(f"      {bot}: {score} points")
        
        if 'game_duration' in results:
            print(f"   ⏱️  Duration: {results['game_duration']:.2f} seconds")
        
        if 'total_turns' in results:
            print(f"   🔄 Total Turns: {results['total_turns']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed with exception: {e}")
        return False
    finally:
        db_session.close()

def run_simple_test():
    """Запускає простий тест із базовими ботами."""
    print("🧪 Запуск простого тесту")
    print("=" * 30)
    
    # Простий тестовий турнір
    simple_tournament = {
        "name": "Simple Test Tournament",
        "game_type": "simple_game",
        "bots": [
            {
                "name": "Test Bot 1",
                "author": "Test User",
                "language": "python",
                "code": '''
class TestBot1:
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
        print(f"Test Bot 1 {bot_id} initialized")
    
    def get_action(self, observation):
        return {'action_type': 'move', 'parameters': {'direction': 'right'}}
    
    def cleanup(self):
        print(f"Test Bot 1 {self.bot_id} cleaning up")
'''
            },
            {
                "name": "Test Bot 2",
                "author": "Test User",
                "language": "python",
                "code": '''
class TestBot2:
    def initialize(self, bot_id, game_config):
        self.bot_id = bot_id
        print(f"Test Bot 2 {bot_id} initialized")
    
    def get_action(self, observation):
        return {'action_type': 'move', 'parameters': {'direction': 'left'}}
    
    def cleanup(self):
        print(f"Test Bot 2 {self.bot_id} cleaning up")
'''
            }
        ]
    }
    
    return test_tournament_directly("simple_test", simple_tournament)

def run_all_examples():
    """Запускає всі приклади турнірів."""
    print("🚀 Платформа турнірів ботів — ручний тестовий набір")
    print("=" * 60)
    
    successful_tests = 0
    total_tests = len(TOURNAMENT_EXAMPLES)
    
    for name, tournament_data in TOURNAMENT_EXAMPLES.items():
        try:
            success = test_tournament_directly(name, tournament_data)
            if success:
                successful_tests += 1
        except Exception as e:
            print(f"❌ Test {name} failed with exception: {e}")
    
    print(f"\n📊 Test Results: {successful_tests}/{total_tests} tests passed")
    
    if successful_tests == total_tests:
        print("🎉 All tests passed! The platform is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
    
    return successful_tests == total_tests

def main():
    """Основна функція ручного тестування."""
    print("Починаємо ручні тести турнірів...")
    print("Перевіряємо систему без веб-сервера.")
    print()
    
    # Спершу запускаємо простий тест
    print("Запускаємо простий тест...")
    simple_success = run_simple_test()
    
    if not simple_success:
        print("❌ Simple test failed. There may be an issue with the platform.")
        return False
    
    print("\n✅ Simple test passed! Running all examples...")
    
    # Запускаємо всі приклади
    success = run_all_examples()
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
