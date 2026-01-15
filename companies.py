import requests
import pandas as pd
import questionary
import sys

index = {
    'global': {
        'marketcap': 'https://companiesmarketcap.com/',
        'earnings': 'https://companiesmarketcap.com/most-profitable-companies/',
        'revenue': 'https://companiesmarketcap.com/largest-companies-by-revenue/',
    },
    'us': {
        'marketcap': 'https://companiesmarketcap.com/usa/largest-companies-in-the-usa-by-market-cap/',
        'earnings': 'https://companiesmarketcap.com/usa/most-profitable-american-companies/',
        'revenue': 'https://companiesmarketcap.com/usa/largest-american-companies-by-revenue/',
    }
}

# Testing
# url = 'https://companiesmarketcap.com/usa/most-profitable-american-companies/?page=2'
# 
# res = requests.get(url)
# 
# if res.status_code != 200:
#     print(f"ERROR: status code {res.status_code}")
# 
# df = pd.read_html(url)[0]
# 
# print(df.head())
# 
# df.drop(df.columns[0], axis=1, inplace=True)
# 
# print(df.head())

market = questionary.select(
    "Choose market to search:",
    choices=["Global", "United States"]
).ask()

if market == "Global":
    market = "global"
elif market == "United States":
    market = "us"

# print("You selected:", market)

def choose_metrics():
    return questionary.checkbox(
                "Select metrics to rank:",
                choices=["Market Cap", "Earnings", "Revenue"],
                default="Market Cap"
            ).ask()

metrics = choose_metrics()

while not metrics:
    print("You must choose something to rank by.")
    metrics = choose_metrics()

def get_metric(metric: str):
    match metric:
        case "Market Cap":
            return 'marketcap'
        case "Earnings":
            return 'earnings'
        case "Revenue":
            return 'revenue'

# print("Metrics selected:", metrics)
# print("Metrics identified:", list(map(get_metric, metrics)))

# Search with api by going through pages for the categories selected

def find_ranking(company_name: str, metric: str):
    page = 1
    print("Searching page", end=' ', flush=True)
    while page < 100:
        url = index[market][get_metric(metric)] + f'?page={page}'

        # print("FETCHING", url)
        print(f"{page}...", end=' ', flush=True)
        res = requests.get(url)

        if res.status_code != 200:
            print(f"ERROR: status code {res.status_code}")

        df = pd.read_html(url)[0]
        df.drop(df.columns[0], axis=1, inplace=True)
        # print(df)

        s = df.loc[
            df["Name"].str.contains(company_name, case=False),
            "Rank"
        ]

        if not s.empty:
            print()  # newline
            return s.iloc[0]  # rank
        page += 1


company_name = questionary.text("Enter the name of the company you wish to find the ranking for:").ask()

for m in metrics:
    print(f"{m}: #{find_ranking(company_name, m)}")

