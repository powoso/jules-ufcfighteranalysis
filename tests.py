import unittest
from scraper import UFCScraper
from analyzer import FightAnalyzer
from models import Fighter

class TestEndToEnd(unittest.TestCase):
    def test_fighter_comparison(self):
        # Create mock fighters to avoid network dependency in unit test logic
        # But for end-to-end we want to test with real data potentially?
        # Since I cannot easily mock user input for main.py, I will test the core components together.

        f1 = Fighter("Jon Jones", nickname="Bones", height="6' 4\"", reach="84\"", stance="Orthodox")
        f1.slpm = 4.30
        f1.str_acc = 0.58
        f1.sapm = 2.22
        f1.str_def = 0.64
        f1.td_avg = 1.85
        f1.td_acc = 0.45
        f1.td_def = 0.95
        f1.sub_avg = 0.4

        f2 = Fighter("Stipe Miocic", nickname="", height="6' 4\"", reach="80\"", stance="Orthodox")
        f2.slpm = 4.82
        f2.str_acc = 0.53
        f2.sapm = 3.82
        f2.str_def = 0.54
        f2.td_avg = 1.86
        f2.td_acc = 0.34
        f2.td_def = 0.68
        f2.sub_avg = 0.0

        analyzer = FightAnalyzer()
        result = analyzer.predict_winner(f1, f2)

        print(f"Test Prediction: {result['winner'].name} with {result['probability']*100:.1f}%")
        self.assertEqual(result['winner'].name, "Jon Jones")

    def test_scraper_integration(self):
        # Only run if network is allowed/available.
        # This confirms the scraper returns data compatible with analyzer
        scraper = UFCScraper()

        # Search for a known fighter
        res = scraper.search_fighter("Jon Jones")
        self.assertTrue(len(res) > 0)

        # Get details
        f1 = scraper.get_fighter_details(res[0]['link'])
        self.assertIsNotNone(f1)
        self.assertEqual(f1.name, "Jon Jones")

        # Analyzer check
        analyzer = FightAnalyzer()
        # Compare with himself (should be draw or slightly weird due to logic but consistent)
        score, analysis = analyzer.compare_fighters(f1, f1)
        self.assertEqual(score, 0)

if __name__ == '__main__':
    unittest.main()
