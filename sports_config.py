"""
Sports Configuration
Central configuration for all supported sports across Kalshi and Polymarket.
"""

SPORTS = {
    'nba': {
        'name': 'NBA Basketball',
        'odds_api_key': 'basketball_nba',
        'kalshi': {
            'moneyline': 'KXNBAGAME',
            'spread': 'KXNBASPREAD',
            'totals': 'KXNBATOTAL',
        },
        'polymarket': {
            'series_id': '10345',
            'tag_slug': 'nba',
        },
        'teams': {
            'nets': ['brooklyn', 'nets', 'bkn'],
            'nuggets': ['denver', 'nuggets', 'den'],
            'hornets': ['charlotte', 'hornets', 'cha'],
            'mavericks': ['dallas', 'mavericks', 'mavs', 'dal'],
            'pistons': ['detroit', 'pistons', 'det'],
            'suns': ['phoenix', 'suns', 'phx'],
            'rockets': ['houston', 'rockets', 'hou'],
            'hawks': ['atlanta', 'hawks', 'atl'],
            'heat': ['miami', 'heat', 'mia'],
            'bulls': ['chicago', 'bulls', 'chi'],
            'bucks': ['milwaukee', 'bucks', 'mil'],
            'wizards': ['washington', 'wizards', 'wsh', 'was'],
            'thunder': ['oklahoma city', 'oklahoma', 'thunder', 'okc'],
            'timberwolves': ['minnesota', 'timberwolves', 'wolves', 'min'],
            'kings': ['sacramento', 'kings', 'sac'],
            '76ers': ['philadelphia', '76ers', 'sixers', 'phi', 'philly'],
            'lakers': ['los angeles lakers', 'los angeles l', 'la lakers', 'lakers', 'lal'],
            'clippers': ['los angeles clippers', 'los angeles c', 'la clippers', 'clippers', 'lac'],
            'warriors': ['golden state', 'warriors', 'gsw'],
            'celtics': ['boston', 'celtics', 'bos'],
            'knicks': ['new york', 'knicks', 'nyk'],
            'raptors': ['toronto', 'raptors', 'tor'],
            'pacers': ['indiana', 'pacers', 'ind'],
            'cavaliers': ['cleveland', 'cavaliers', 'cavs', 'cle'],
            'magic': ['orlando', 'magic', 'orl'],
            'grizzlies': ['memphis', 'grizzlies', 'mem'],
            'pelicans': ['new orleans', 'pelicans', 'nop', 'no'],
            'spurs': ['san antonio', 'spurs', 'sas', 'sa'],
            'jazz': ['utah', 'jazz', 'uta'],
            'trail blazers': ['portland', 'trail blazers', 'blazers', 'por'],
        }
    },

    'nfl': {
        'name': 'NFL Football',
        'odds_api_key': 'americanfootball_nfl',
        'kalshi': {
            'moneyline': None,  # Not found - may use different ticker or be off-season
            'spread': 'KXNFLSPREAD',
            'totals': 'KXNFLTOTAL',
        },
        'polymarket': {
            'series_id': None,
            'tag_slug': 'nfl',
        },
        'teams': {
            'chiefs': ['kansas city', 'chiefs', 'kc'],
            'eagles': ['philadelphia', 'eagles', 'phi'],
            'bills': ['buffalo', 'bills', 'buf'],
            'cowboys': ['dallas', 'cowboys', 'dal'],
            '49ers': ['san francisco', '49ers', 'niners', 'sf'],
            'ravens': ['baltimore', 'ravens', 'bal'],
            'lions': ['detroit', 'lions', 'det'],
            'dolphins': ['miami', 'dolphins', 'mia'],
            'bengals': ['cincinnati', 'bengals', 'cin'],
            'jaguars': ['jacksonville', 'jaguars', 'jax'],
            'chargers': ['los angeles chargers', 'la chargers', 'chargers', 'lac'],
            'seahawks': ['seattle', 'seahawks', 'sea'],
            'vikings': ['minnesota', 'vikings', 'min'],
            'browns': ['cleveland', 'browns', 'cle'],
            'packers': ['green bay', 'packers', 'gb'],
            'steelers': ['pittsburgh', 'steelers', 'pit'],
            'texans': ['houston', 'texans', 'hou'],
            'jets': ['new york jets', 'ny jets', 'jets', 'nyj'],
            'giants': ['new york giants', 'ny giants', 'giants', 'nyg'],
            'broncos': ['denver', 'broncos', 'den'],
            'raiders': ['las vegas', 'raiders', 'lv'],
            'colts': ['indianapolis', 'colts', 'ind'],
            'saints': ['new orleans', 'saints', 'no'],
            'buccaneers': ['tampa bay', 'buccaneers', 'bucs', 'tb'],
            'patriots': ['new england', 'patriots', 'ne'],
            'commanders': ['washington', 'commanders', 'was'],
            'falcons': ['atlanta', 'falcons', 'atl'],
            'bears': ['chicago', 'bears', 'chi'],
            'panthers': ['carolina', 'panthers', 'car'],
            'cardinals': ['arizona', 'cardinals', 'ari'],
            'rams': ['los angeles rams', 'la rams', 'rams', 'lar'],
            'titans': ['tennessee', 'titans', 'ten'],
        }
    },

    'mlb': {
        'name': 'MLB Baseball',
        'odds_api_key': 'baseball_mlb',
        'kalshi': {
            'moneyline': 'KXMLBGAME',
            'spread': None,
            'totals': None,
        },
        'polymarket': {
            'series_id': None,
            'tag_slug': 'mlb',
        },
        'teams': {
            'yankees': ['new york yankees', 'ny yankees', 'yankees', 'nyy'],
            'red sox': ['boston', 'red sox', 'bos'],
            'dodgers': ['los angeles dodgers', 'la dodgers', 'dodgers', 'lad'],
            'cubs': ['chicago cubs', 'cubs', 'chc'],
            'braves': ['atlanta', 'braves', 'atl'],
            'astros': ['houston', 'astros', 'hou'],
            'mets': ['new york mets', 'ny mets', 'mets', 'nym'],
            'phillies': ['philadelphia', 'phillies', 'phi'],
            'padres': ['san diego', 'padres', 'sd'],
            'giants': ['san francisco', 'giants', 'sf'],
            'cardinals': ['st. louis', 'st louis', 'cardinals', 'stl'],
            'rangers': ['texas', 'rangers', 'tex'],
            'mariners': ['seattle', 'mariners', 'sea'],
            'blue jays': ['toronto', 'blue jays', 'tor'],
            'twins': ['minnesota', 'twins', 'min'],
            'guardians': ['cleveland', 'guardians', 'cle'],
            'orioles': ['baltimore', 'orioles', 'bal'],
            'rays': ['tampa bay', 'rays', 'tb'],
            'brewers': ['milwaukee', 'brewers', 'mil'],
            'diamondbacks': ['arizona', 'diamondbacks', 'd-backs', 'ari'],
            'reds': ['cincinnati', 'reds', 'cin'],
            'pirates': ['pittsburgh', 'pirates', 'pit'],
            'royals': ['kansas city', 'royals', 'kc'],
            'tigers': ['detroit', 'tigers', 'det'],
            'white sox': ['chicago white sox', 'white sox', 'chw'],
            'angels': ['los angeles angels', 'la angels', 'angels', 'laa'],
            'athletics': ['oakland', 'athletics', 'a\'s', 'oak'],
            'rockies': ['colorado', 'rockies', 'col'],
            'marlins': ['miami', 'marlins', 'mia'],
            'nationals': ['washington', 'nationals', 'was'],
        }
    },

    'nhl': {
        'name': 'NHL Hockey',
        'odds_api_key': 'icehockey_nhl',
        'kalshi': {
            'moneyline': 'KXNHLGAME',
            'spread': 'KXNHLSPREAD',
            'totals': 'KXNHLTOTAL',
        },
        'polymarket': {
            'series_id': '10346',
            'tag_slug': 'nhl',
        },
        'teams': {
            'bruins': ['boston', 'bruins', 'bos'],
            'sabres': ['buffalo', 'sabres', 'buf'],
            'red wings': ['detroit', 'red wings', 'det'],
            'panthers': ['florida', 'panthers', 'fla'],
            'canadiens': ['montreal', 'canadiens', 'habs', 'mtl'],
            'senators': ['ottawa', 'senators', 'ott'],
            'lightning': ['tampa bay', 'lightning', 'tb'],
            'maple leafs': ['toronto', 'maple leafs', 'leafs', 'tor'],
            'hurricanes': ['carolina', 'hurricanes', 'canes', 'car'],
            'blue jackets': ['columbus', 'blue jackets', 'cbj'],
            'devils': ['new jersey', 'devils', 'njd'],
            'islanders': ['new york islanders', 'ny islanders', 'islanders', 'nyi'],
            'rangers': ['new york rangers', 'ny rangers', 'rangers', 'nyr'],
            'flyers': ['philadelphia', 'flyers', 'phi'],
            'penguins': ['pittsburgh', 'penguins', 'pens', 'pit'],
            'capitals': ['washington', 'capitals', 'caps', 'was'],
            'blackhawks': ['chicago', 'blackhawks', 'hawks', 'chi'],
            'avalanche': ['colorado', 'avalanche', 'avs', 'col'],
            'stars': ['dallas', 'stars', 'dal'],
            'wild': ['minnesota', 'wild', 'min'],
            'predators': ['nashville', 'predators', 'preds', 'nsh'],
            'blues': ['st. louis', 'st louis', 'blues', 'stl'],
            'jets': ['winnipeg', 'jets', 'wpg'],
            'coyotes': ['arizona', 'coyotes', 'ari'],
            'ducks': ['anaheim', 'ducks', 'ana'],
            'flames': ['calgary', 'flames', 'cgy'],
            'oilers': ['edmonton', 'oilers', 'edm'],
            'kings': ['los angeles kings', 'la kings', 'kings', 'lak'],
            'sharks': ['san jose', 'sharks', 'sj'],
            'kraken': ['seattle', 'kraken', 'sea'],
            'canucks': ['vancouver', 'canucks', 'van'],
            'golden knights': ['vegas', 'golden knights', 'knights', 'vgk'],
        }
    },

    'ufc': {
        'name': 'UFC / MMA',
        'odds_api_key': 'mma_mixed_martial_arts',
        'kalshi': {
            'moneyline': 'KXUFCFIGHT',
            'spread': None,
            'totals': None,
        },
        'polymarket': {
            'series_id': None,
            'tag_slug': 'ufc',
            'alt_tag': 'mma',
        },
        'fighters': {}  # Too many to list - use fuzzy matching
    },

    'tennis': {
        'name': 'Tennis',
        'odds_api_key': None,  # Multiple tournaments - requires specific selection
        'kalshi': {
            'moneyline': 'KXATPMATCH',
            'spread': None,
            'totals': None,
        },
        'polymarket': {
            'series_id': None,
            'tag_slug': 'tennis',
        },
        'players': {}  # Too many to list - use fuzzy matching
    },

    'boxing': {
        'name': 'Boxing',
        'odds_api_key': 'boxing_boxing',
        'kalshi': {
            'moneyline': 'KXBOXING',
            'spread': None,
            'totals': None,
        },
        'polymarket': {
            'series_id': None,
            'tag_slug': 'boxing',
        },
        'fighters': {}
    },

    'golf': {
        'name': 'Golf',
        'odds_api_key': None,  # Multiple tournaments - requires specific selection
        'kalshi': {
            'moneyline': None,
            'spread': None,
            'totals': None,
        },
        'polymarket': {
            'series_id': None,
            'tag_slug': 'golf',
        },
        'players': {}
    },

    'soccer': {
        'name': 'Soccer',
        'odds_api_key': None,  # Multiple leagues - requires specific selection
        'kalshi': {
            'moneyline': None,
            'spread': None,
            'totals': None,
        },
        'polymarket': {
            'series_id': None,
            'tag_slug': 'soccer',
        },
        'teams': {}  # Many leagues - use fuzzy matching
    },

    'f1': {
        'name': 'Formula 1',
        'odds_api_key': None,  # May not be available on The Odds API
        'kalshi': {
            'moneyline': 'KXF1',
            'spread': None,
            'totals': None,
        },
        'polymarket': {
            'series_id': None,
            'tag_slug': None,
        },
        'drivers': {}
    },
}


def get_sport_config(sport: str) -> dict:
    """Get configuration for a sport."""
    return SPORTS.get(sport.lower(), {})


def get_kalshi_tickers(sport: str) -> dict:
    """Get Kalshi series tickers for a sport."""
    config = get_sport_config(sport)
    return config.get('kalshi', {})


def get_polymarket_config(sport: str) -> dict:
    """Get Polymarket config for a sport."""
    config = get_sport_config(sport)
    return config.get('polymarket', {})


def get_odds_api_key(sport: str) -> str:
    """Get The Odds API sport key for a sport."""
    config = get_sport_config(sport)
    return config.get('odds_api_key')


def get_team_aliases(sport: str) -> dict:
    """Get team/player name aliases for a sport."""
    config = get_sport_config(sport)
    return config.get('teams', config.get('fighters', config.get('players', {})))


def list_supported_sports() -> list:
    """List all supported sports."""
    return list(SPORTS.keys())


def list_active_kalshi_sports() -> list:
    """List sports with active Kalshi markets."""
    active = []
    for sport, config in SPORTS.items():
        kalshi = config.get('kalshi', {})
        if any(v for v in kalshi.values() if v):
            active.append(sport)
    return active


def list_active_polymarket_sports() -> list:
    """List sports with Polymarket coverage."""
    active = []
    for sport, config in SPORTS.items():
        poly = config.get('polymarket', {})
        if poly.get('series_id') or poly.get('tag_slug'):
            active.append(sport)
    return active


if __name__ == "__main__":
    print("Supported Sports:")
    print("-" * 40)

    for sport in list_supported_sports():
        config = SPORTS[sport]
        kalshi = config.get('kalshi', {})
        poly = config.get('polymarket', {})

        kalshi_tickers = [v for v in kalshi.values() if v]
        poly_access = poly.get('series_id') or poly.get('tag_slug')

        print(f"\n{config['name']} ({sport}):")
        print(f"  Kalshi: {kalshi_tickers if kalshi_tickers else 'None'}")
        print(f"  Polymarket: {poly_access if poly_access else 'None'}")
