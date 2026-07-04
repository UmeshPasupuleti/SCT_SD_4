import pandas as pd
import requests
import streamlit as st
from bs4 import BeautifulSoup

RATING_WORDS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def scrape_books_toscrape(url):
    try:
        resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as e:
        st.error(f"Couldn't load that page: {e}")
        return []

    soup = BeautifulSoup(resp.text, "html.parser")
    rows = []
    for card in soup.select("article.product_pod"):
        name_tag = card.select_one("h3 a")
        price_tag = card.select_one("p.price_color")
        rating_tag = card.select_one("p.star-rating")
        classes = rating_tag.get("class", []) if rating_tag else []
        rating_word = classes[1] if len(classes) > 1 else None

        # Parse price to float
        price_val = None
        if price_tag:
            price_text = price_tag.get_text(strip=True)
            price_cleaned = "".join(c for c in price_text if c.isdigit() or c == ".")
            try:
                price_val = float(price_cleaned)
            except ValueError:
                pass

        rows.append(
            {
                "Name": name_tag["title"] if name_tag else None,
                "Price (£)": price_val,
                "Rating (Stars)": RATING_WORDS.get(rating_word),
            }
        )
    return rows


st.set_page_config(page_title="Product Scraper", page_icon="🛒")
st.title("🛒 Product Scraper")
st.warning("💡 **Important Note:** This simplified scraper is configured specifically to parse product listing layouts from **books.toscrape.com** (e.g., http://books.toscrape.com/). Please enter a URL from that site to run the scraper.")

url = st.text_input("URL", value="https://books.toscrape.com/")
go = st.button("Scrape", type="primary")

if go:
    if "books.toscrape.com" not in url:
        st.info(
            "This basic version currently only knows how to read "
            "books.toscrape.com. Please use the default URL."
        )
    else:
        with st.spinner("Scraping..."):
            rows = scrape_books_toscrape(url)

        if rows:
            df = pd.DataFrame(rows)
            
            # Display metrics
            st.success(f"Successfully scraped {len(df)} products!")
            col1, col2 = st.columns(2)
            avg_price = df["Price (£)"].mean()
            col1.metric("Average Price", f"£{avg_price:.2f}")
            col2.metric("Total Books Scraped", len(df))
            
            # Display chart
            st.subheader("Price Comparison Chart")
            st.bar_chart(df.set_index("Name")["Price (£)"])
            
            # Display data table and download button
            st.subheader("Product Data Table")
            st.dataframe(df, use_container_width=True)
            st.download_button(
                "Download CSV",
                df.to_csv(index=False).encode("utf-8"),
                "products.csv",
                "text/csv",
            )
        else:
            st.warning("No products found on that page.")
