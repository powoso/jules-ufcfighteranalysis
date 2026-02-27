import requests
from bs4 import BeautifulSoup
from models import Fighter

class UFCScraper:
    BASE_URL = "http://ufcstats.com/statistics/fighters"
    SEARCH_URL = f"{BASE_URL}/search"

    def search_fighter(self, name):
        """
        Searches for a fighter by name. Returns a list of dictionaries with basic info.
        """
        params = {'query': name}
        try:
            response = requests.get(self.SEARCH_URL, params=params)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')

            rows = soup.select('.b-statistics__table tbody tr')
            found_fighters = []

            for row in rows:
                cols = row.find_all('td')
                if len(cols) < 2:
                    continue

                col0 = cols[0]
                link_tag = col0.find('a')
                if link_tag:
                    first_name = link_tag.text.strip()
                    link = link_tag['href']
                else:
                    continue

                col1 = cols[1]
                last_name = col1.text.strip()

                col2 = cols[2]
                nickname = col2.text.strip()

                found_fighters.append({
                    'name': f"{first_name} {last_name}",
                    'nickname': nickname,
                    'link': link
                })

            # If standard search fails, try by last name initial
            if not found_fighters and name and name.strip():
                try:
                    last_name = name.split()[-1]
                except IndexError:
                    return []

                if last_name:
                    initial = last_name[0].lower()
                    url = f"{self.BASE_URL}?char={initial}&page=all"
                    try:
                        resp = requests.get(url)
                        resp.raise_for_status()
                        soup = BeautifulSoup(resp.content, 'html.parser')
                        rows = soup.select('.b-statistics__table tbody tr')
                        for row in rows:
                            cols = row.find_all('td')
                            if len(cols) < 2:
                                continue

                            col0 = cols[0]
                            link_tag = col0.find('a')
                            if link_tag:
                                first_name = link_tag.text.strip()
                                link = link_tag['href']
                            else:
                                continue

                            col1 = cols[1]
                            l_name = col1.text.strip()

                            col2 = cols[2]
                            nickname = col2.text.strip()

                            full_name = f"{first_name} {l_name}"
                            if name.lower() in full_name.lower():
                                found_fighters.append({
                                    'name': full_name,
                                    'nickname': nickname,
                                    'link': link
                                })
                    except Exception as e:
                        print(f"Fallback search failed: {e}")

            return found_fighters
        except requests.RequestException as e:
            print(f"Error searching for fighter: {e}")
            return []

    def get_fighter_details(self, url):
        """
        Scrapes detailed stats for a fighter given their profile URL.
        Returns a Fighter object.
        """
        try:
            response = requests.get(url)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')

            # Extract basic info
            name_tag = soup.find('span', class_='b-content__title-highlight')
            name = name_tag.text.strip() if name_tag else "Unknown"

            nickname_tag = soup.find('p', class_='b-content__Nickname')
            nickname = nickname_tag.text.strip() if nickname_tag else ""

            record_tag = soup.find('span', class_='b-content__title-record')
            record = record_tag.text.strip().replace("Record: ", "") if record_tag else ""

            fighter = Fighter(name, nickname=nickname)
            fighter.record = record

            # Extract detailed stats
            # The stats are in b-list__box-list items.
            # We need to parse all of them and map them correctly.

            details = {}
            # There are multiple lists. Let's grab all list items.
            list_items = soup.select('.b-list__box-list-item')

            for item in list_items:
                # The label is in an <i> tag with class b-list__box-item-title
                title_tag = item.find('i', class_='b-list__box-item-title')
                if title_tag:
                    key = title_tag.text.strip().replace(':', '')
                    # The value is the text in the item minus the title text
                    # We need to be careful with whitespace
                    value = item.get_text().replace(title_tag.get_text(), '').strip()
                    details[key] = value

            fighter.height = details.get('Height')
            fighter.weight = details.get('Weight')
            fighter.reach = details.get('Reach')
            fighter.stance = details.get('Stance')
            fighter.dob = details.get('DOB')

            # Helper to parse percentage
            def parse_percentage(val):
                if not val: return 0.0
                if '%' in val:
                    return float(val.replace('%', '')) / 100.0
                return 0.0

            def parse_float(val):
                if not val or val == '--': return 0.0
                try:
                    return float(val)
                except ValueError:
                    return 0.0

            fighter.slpm = parse_float(details.get('SLpM', '0'))
            fighter.str_acc = parse_percentage(details.get('Str. Acc.', '0%'))
            fighter.sapm = parse_float(details.get('SApM', '0'))
            fighter.str_def = parse_percentage(details.get('Str. Def', '0%'))
            fighter.td_avg = parse_float(details.get('TD Avg.', '0'))
            fighter.td_acc = parse_percentage(details.get('TD Acc.', '0%'))
            fighter.td_def = parse_percentage(details.get('TD Def.', '0%'))
            fighter.sub_avg = parse_float(details.get('Sub. Avg.', '0'))

            return fighter

        except requests.RequestException as e:
            print(f"Error getting fighter details: {e}")
            return None
        except ValueError as e:
            print(f"Error parsing stats: {e}")
            return None
