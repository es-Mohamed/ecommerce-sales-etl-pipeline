import requests
from bs4 import BeautifulSoup
import pandas as pd
import csv 

BASE_URL = "https://books.toscrape.com/"
START_PAGE = "catalogue/page-1.html"

products = []
page = 1

while True:
    url = BASE_URL + f"catalogue/page-{page}.html"
    response = requests.get(url)
    response.encoding = "utf-8"
    if response.status_code != 200:
        break

    soup = BeautifulSoup(response.text, "html.parser")
    books = soup.select("article.product_pod")

    if not books:
        break

    for book in books:
        name = book.h3.a["title"]
        price = book.select_one(".price_color").text.replace("£", "").strip()
        rating = book.p["class"][1]

        products.append({
            "product_name": name,
            "market_price": price,
            "rating": rating
        })

    page += 1

df = pd.DataFrame(products)
df.to_csv("data/raw/market_products.csv", index=False, encoding="utf-8")

print(f"Scraped {len(df)} products successfully.")


# with open("data/raw/market_products.csv", "w", encoding="utf-8") as f:
#     wr = csv.writer(f)
#     wr.writerow(["product_name", "market_price", "rating"])
#     for product in products:
#         wr.writerow([product['product_name'], product['market_price'], product['rating']])