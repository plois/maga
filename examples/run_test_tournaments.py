#!/usr/bin/env python3
"""
Скрипт для запуску тестових турнірів платформи.
Демонструє, як програмно створювати та запускати змагання.
"""

import sys
import os
import requests
import json
import time

# Додаємо батьківську директорію в PATH, щоб імпортувати модулі
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from test_tournaments import TOURNAMENT_EXAMPLES

class TournamentTester:
    """Клас-помічник для тестування турнірів через API."""
    
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def create_tournament(self, tournament_data):
        """Створює турнір через API."""
        try:
            response = self.session.post(
                f"{self.base_url}/api/tournaments",
                json=tournament_data,
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('tournament_id')
            else:
                print(f"Error creating tournament: {response.text}")
                return None
        except requests.exceptions.ConnectionError:
            print("Помилка: не вдалося підʼєднатися до платформи.")
            print("Переконайтеся, що вона працює на http://localhost:5000")
            return None
        except Exception as e:
            print(f"Error creating tournament: {e}")
            return None
    
    def run_tournament(self, tournament_id):
        """Запускає турнір через API."""
        try:
            response = self.session.post(f"{self.base_url}/api/tournaments/{tournament_id}/run")
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Error running tournament: {response.text}")
                return None
        except Exception as e:
            print(f"Error running tournament: {e}")
            return None
    
    def get_tournament_status(self, tournament_id):
        """Повертає статус турніру за API."""
        try:
            response = self.session.get(f"{self.base_url}/api/tournaments/{tournament_id}/status")
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Error getting tournament status: {response.text}")
                return None
        except Exception as e:
            print(f"Error getting tournament status: {e}")
            return None
    
    def get_tournament_results(self, tournament_id):
        """Отримує результати турніру через API."""
        try:
            response = self.session.get(f"{self.base_url}/api/tournaments/{tournament_id}/results")
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Error getting tournament results: {response.text}")
                return None
        except Exception as e:
            print(f"Error getting tournament results: {e}")
            return None
    
    def test_tournament(self, tournament_name, tournament_data):
        """Перевіряє повний життєвий цикл турніру."""
        print(f"\n🏆 Testing Tournament: {tournament_data['name']}")
        print("=" * 50)
        
        # Створюємо турнір
        print("1. Creating tournament...")
        tournament_id = self.create_tournament(tournament_data)
        
        if not tournament_id:
            print("❌ Failed to create tournament")
            return False
        
        print(f"✅ Tournament created with ID: {tournament_id}")
        
        # Перевіряємо статус
        print("2. Checking tournament status...")
        status = self.get_tournament_status(tournament_id)
        if status:
            print(f"✅ Status: {status.get('status', 'unknown')}")
            print(f"   Bots: {status.get('bot_count', 0)}")
        else:
            print("❌ Failed to get tournament status")
            return False
        
        # Запускаємо турнір
        print("3. Running tournament...")
        results = self.run_tournament(tournament_id)
        
        if not results:
            print("❌ Failed to run tournament")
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
    
    def run_all_tests(self):
        """Запускає всі приклади турнірів."""
        print("🚀 AI Bots Tournament Platform - Test Suite")
        print("=" * 60)
        
        successful_tests = 0
        total_tests = len(TOURNAMENT_EXAMPLES)
        
        for name, tournament_data in TOURNAMENT_EXAMPLES.items():
            try:
                success = self.test_tournament(name, tournament_data)
                if success:
                    successful_tests += 1
                time.sleep(1)  # Коротка пауза між тестами
            except Exception as e:
                print(f"❌ Test failed with exception: {e}")
        
        print(f"\n📊 Test Results: {successful_tests}/{total_tests} tests passed")
        
        if successful_tests == total_tests:
            print("🎉 All tests passed! The platform is working correctly.")
        else:
            print("⚠️  Some tests failed. Check the output above for details.")
        
        return successful_tests == total_tests

def main():
    """Основна функція для запуску тестів турнірів."""
    print("Starting tournament tests...")
    print("Make sure the tournament platform is running on http://localhost:5000")
    print()
    
    tester = TournamentTester()
    
    # Перевіряємо, що платформа запущена
    try:
        response = requests.get("http://localhost:5000/api/tournaments", timeout=5)
        if response.status_code != 200:
            print("❌ Platform is not responding correctly")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to the platform.")
        print("Please start the platform with: python main.py")
        return False
    
    print("✅ Platform is running and accessible")
    
    # Запускаємо всі тести
    success = tester.run_all_tests()
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
