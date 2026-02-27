from scraper import UFCScraper
from analyzer import FightAnalyzer

def select_fighter(scraper, query):
    results = scraper.search_fighter(query)

    if not results:
        print(f"No fighter found for '{query}'.")
        return None

    # Always present selection if multiple matches to be safe,
    # but for auto-testing we might want to just pick the first.
    # For CLI usage, user interaction is good.

    if len(results) == 1:
        return results[0]

    print(f"Multiple fighters found for '{query}':")
    for i, f in enumerate(results[:5]):
        nickname = f.get('nickname', '')
        print(f"{i+1}. {f['name']} ({nickname})")

    while True:
        try:
            choice_str = input("Select a fighter (1-5): ")
            choice = int(choice_str)
            if 1 <= choice <= len(results[:5]):
                return results[choice-1]
            else:
                print("Invalid choice. Try again.")
        except ValueError:
            print("Invalid input. Please enter a number.")
        except (KeyboardInterrupt, EOFError):
            return None

def main():
    print("Welcome to the UFC Fight Analyzer!")

    scraper = UFCScraper()
    analyzer = FightAnalyzer()

    while True:
        try:
            name1 = input("Enter first fighter name: ")
            if not name1: break
            f1_info = select_fighter(scraper, name1)
            if not f1_info:
                continue

            name2 = input("Enter second fighter name: ")
            if not name2: break
            f2_info = select_fighter(scraper, name2)
            if not f2_info:
                continue

            print(f"\nAnalyzing {f1_info['name']} vs {f2_info['name']}...\n")

            f1 = scraper.get_fighter_details(f1_info['link'])
            f2 = scraper.get_fighter_details(f2_info['link'])

            if not f1 or not f2:
                print("Error retrieving fighter details.")
                continue

            result = analyzer.predict_winner(f1, f2)
            winner_name = result['winner'].name if result['winner'] else "Draw/Unknown"

            print("-" * 40)
            print(f"PREDICTED WINNER: {winner_name.upper()}")
            print(f"Win Probability: {result['probability']*100:.1f}%")
            print(f"Score: {result['score']:.2f}")
            print("-" * 40)
            print("Key Factors:")
            for line in result['analysis']:
                print(f"  • {line}")
            print("-" * 40)
            print("\n")

        except (KeyboardInterrupt, EOFError):
            break

if __name__ == "__main__":
    main()
