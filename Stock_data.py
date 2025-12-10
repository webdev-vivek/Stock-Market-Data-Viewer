import requests
import json
import sys
from datetime import datetime

# Configuration
API_KEY = "sXxuOj1yROdOBJlriYn3x85BCNuSWMqI"
BASE_URL = "https://financialmodelingprep.com/stable"

class Stock:
    def __init__(self, symbol):
        self.symbol = symbol.upper()
        self.income_statement = None
        self.price_history = None

    def fetch_data(self, endpoint, params=None):
        """
        Helper method to fetch data from the API.
        """
        if params is None:
            params = {}
        
        # Always include the API key
        params['apikey'] = API_KEY
        
        url = f"{BASE_URL}/{endpoint}"
        
        try:
            print(f"Fetching data from: {url} (params hidden)...")
            response = requests.get(url, params=params, timeout=10)
            
            # Check for HTTP errors
            response.raise_for_status()
            
            # Parse JSON
            data = response.json()
            
            # Check if API returned an error message inside 200 OK
            if isinstance(data, dict) and 'Error Message' in data:
                print(f"API Error for {endpoint}: {data['Error Message']}")
                return None
            
            return data
            
        except requests.exceptions.RequestException as e:
            print(f"Network error fetching {endpoint}: {e}")
            return None
        except json.JSONDecodeError:
            print(f"Error decoding JSON from {endpoint}")
            return None

    def get_summary(self):
        """
        Fetches the income statement as a summary.
        User URL example: https://financialmodelingprep.com/stable/income-statement?symbol=AAPL
        """
        # Note: 'income-statement' endpoint usually implicitly takes symbol as path parameter or query.
        # The user provided example ?symbol=AAPL. FMP docs usually support /income-statement/{symbol} or ?symbol={symbol}
        # Let's try the path param style first as it is common FMP v3/stable, but user link used query param.
        # We'll stick to the user's pattern derived path mostly, but FMP 'stable' often maps to v3.
        # Let's try query param approach to be safe with the user specific URL structure provided.
        
        # Actually, looking at the user URL: .../income-statement?symbol=AAPL
        # We will use that structure.
        
        data = self.fetch_data("income-statement", params={'symbol': self.symbol, 'limit': 1})
        if data:
            self.income_statement = data
        else:
            print("Failed to retrieve income statement.")

    def get_price_history(self):
        """
        Fetches historical stock prices using Yahoo Finance.
        """
        # Yahoo Finance endpoint
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{self.symbol}"
        params = {
            'range': '5d',
            'interval': '1d'
        }
        headers = {'User-Agent': 'Mozilla/5.0'}

        try:
            print(f"Fetching history from: {url}...")
            response = requests.get(url, params=params, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()

            # Parse Yahoo Finance Response
            # Structure: chart -> result -> [0] -> timestamp: [], indicators -> quote -> [0] -> close: []
            result = data.get('chart', {}).get('result', [])
            if not result:
                print("No data in Yahoo response.")
                return

            quote_data = result[0]
            timestamps = quote_data.get('timestamp', [])
            indicators = quote_data.get('indicators', {}).get('quote', [{}])[0]
            closes = indicators.get('close', [])
            volumes = indicators.get('volume', [])

            formatted_history = []
            for i, ts in enumerate(timestamps):
                if i < len(closes) and closes[i] is not None:
                    # Convert timestamp to YYYY-MM-DD
                    dt_object = datetime.fromtimestamp(ts)
                    date_str = dt_object.strftime('%Y-%m-%d')
                    
                    formatted_history.append({
                        'date': date_str,
                        'close': round(closes[i], 2),
                        'volume': volumes[i] if i < len(volumes) and volumes[i] is not None else 0
                    })
            
            # Sort by date descending to match previous behavior if needed, or leave as is (Yahoo is asc)
            # The display method uses [:5], so we might want the *latest* 5 days.
            # Yahoo gives oldest first. Let's reverse it so [:5] gives the most recent.
            formatted_history.reverse()

            self.price_history = {'historical': formatted_history}

        except Exception as e:
            print(f"Error fetching history from Yahoo: {e}")

    def display(self):
        """
        Displays the fetched data.
        """
        print(f"\n{'='*40}")
        print(f"STOCK SUMMARY: {self.symbol}")
        print(f"{'='*40}")

        if self.income_statement:
            # Income statement is usually a list of reports
            if isinstance(self.income_statement, list) and len(self.income_statement) > 0:
                 latest = self.income_statement[0]
                 print(f"Date: {latest.get('date', 'N/A')}")
                 print(f"Revenue: {latest.get('revenue', 'N/A')}")
                 print(f"Gross Profit: {latest.get('grossProfit', 'N/A')}")
                 print(f"Net Income: {latest.get('netIncome', 'N/A')}")
                 print(f"EPS: {latest.get('eps', 'N/A')}")
            else:
                 print("No income statement data available.")
        else:
            print("Income statement data missing.")

        print(f"\n{'='*40}")
        print(f"RECENT PRICE HISTORY (Last 5 Days)")
        print(f"{'='*40}")

        if self.price_history:
            # Usually structure is { symbol: "AAPL", historical: [...] }
            historical = self.price_history.get('historical', [])
            if historical:
                # Show last 5 entries
                for day in historical[:5]:
                    date = day.get('date', 'N/A')
                    close = day.get('close', 'N/A')
                    volume = day.get('volume', 'N/A')
                    print(f"Date: {date} | Close: ${close} | Volume: {volume}")
            else:
                print("No historical data found in response.")
        else:
             print("Price history data missing.")


def check_v4():
    """
    Checks if the FMP API v4 endpoint is reachable.
    """
    url = f"https://financialmodelingprep.com/api/v4/historical-price-full/AAPL?apikey={API_KEY}"
    try:
        r = requests.get(url, timeout=10)
        print(f"V4 Status: {r.status_code}")
    except Exception as e:
        print(f"V4 Error: {e}")

def check_yfinance():
    """
    Checks if yfinance is installed (as a library availability check, though we use requests here).
    """
    try:
        import yfinance
        print("YFINANCE: INSTALLED")
    except ImportError:
        print("YFINANCE: MISSING")

def main():
    if len(sys.argv) > 1:
        if sys.argv[1] == "--debug":
            print("Running in DEBUG mode...")
            check_v4()
            check_yfinance()
            return

        symbol = sys.argv[1]
    else:
        symbol = input("Enter company symbol (e.g., AAPL): ").strip()
        if not symbol:
            symbol = "AAPL"


    print(f"Analyze stock: {symbol}")
    stock = Stock(symbol)
    
    print("Fetching Summary...")
    stock.get_summary()
    
    print("Fetching History...")
    stock.get_price_history()
    
    stock.display()

if __name__ == "__main__":
    main()
