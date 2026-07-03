# imdbscrap_selenium.py — Selenium-based IMDb Web Scraper (DEMONSTRATION ONLY)

# PURPOSE:
#   Demonstrates a production-grade dynamic web scraper using Selenium +
#   BeautifulSoup. Included to show understanding of the full scraping pipeline.

# WHY THIS IS NOT USED IN THE PROJECT:
#   IMDb's Terms of Service prohibit automated scraping. Additionally, IMDb
#   actively blocks headless browsers via Cloudflare bot detection, CAPTCHA
#   challenges, and IP rate limiting — making scraping unreliable at scale.

# LEGAL ALTERNATIVE USED:
#   All data is sourced from IMDb's official public datasets at
#   datasets.imdbws.com — see src/data_acquire.py for the legal pipeline.

import time
import random
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager # NEW IMPORT for local setup

# -----------------------------------------------------------
# 1. DRIVER INITIALIZATION (OPTIMIZED FOR LOCAL VS CODE)
# -----------------------------------------------------------

def init_driver_local(headless=True):
    """
    Configures and initializes a Selenium driver for a local environment.
    Uses webdriver-manager to handle ChromeDriver installation automatically.
    """
    chrome_options = Options()
    
    # Run the browser in the background (headless=True)
    # 💡 Tip: Set headless=False to watch the browser actions for debugging!
    if headless:
        chrome_options.add_argument("--headless=new") 
    
    # Set a common User-Agent (Still essential for avoiding basic bot detection)
    user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
    chrome_options.add_argument(f"user-agent={user_agent}")
    
    # Use ChromeDriverManager to automatically install and manage the correct driver
    service = Service(ChromeDriverManager().install())
    
    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.implicitly_wait(10)
    
    return driver

# -----------------------------------------------------------
# 2. DYNAMIC LOADING LOGIC (UNCHANGED - IT'S ALREADY ROBUST)
# -----------------------------------------------------------

def click_load_more(driver, max_clicks=3, pause_range=(1.0, 2.0)):
    """Finds and clicks the '50 more' button repeatedly up to max_clicks."""
    wait = WebDriverWait(driver, 20)
    clicks = 0

    for i in range(max_clicks):
        try:
            # Scroll down to ensure the button is in the viewport
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight - 1000);")
            time.sleep(1) 

            # Explicitly wait for the button to be clickable using the robust XPath
            button = wait.until(
                EC.element_to_be_clickable((
                    By.XPATH,
                    "//span[@class='ipc-see-more__text' and normalize-space()='50 more']/ancestor::button"
                ))
            )

            # Use JavaScript click for maximum reliability
            driver.execute_script("arguments[0].click();", button)
            clicks += 1
            print(f"✅ Clicked '50 more' successfully (Click {clicks}/{max_clicks})...")
            
            # Wait a random time to mimic human behavior
            time.sleep(random.uniform(*pause_range)) 

        except Exception:
            print("❌ No more '50 more' button found or it's not clickable. Stopping pagination.")
            break
    
    return clicks

# -----------------------------------------------------------
# 3. HTML PARSING LOGIC (UNCHANGED)
# -----------------------------------------------------------

def parse_imdb_html(html):
    """Parses the loaded HTML content into a pandas DataFrame."""
    soup = BeautifulSoup(html, "lxml")
    cards = soup.select("li.ipc-metadata-list-summary-item")
    print(f"Parsing {len(cards)} movie cards found in HTML.")
    
    data = []
    for card in cards:
        # Title and Rank
        title_rank_tag = card.select_one("h3.ipc-title__text")
        title = title_rank_tag.text.strip() if title_rank_tag else None

        # Year and Runtime
        metadata_tags = card.select("div.dli-title-metadata span.dli-title-metadata-item")
        year = metadata_tags[0].text.strip() if len(metadata_tags) > 0 else None
        runtime = metadata_tags[1].text.strip() if len(metadata_tags) > 1 else None
        
        # Rating
        rating_tag = card.select_one("span.ipc-rating-star--rating")
        rating = rating_tag.text.strip() if rating_tag else None

        # Vote Count
        votes_tag = card.select_one("span.ipc-rating-star--voteCount")
        votes = votes_tag.text.strip().strip('()') if votes_tag else None
        
        # Plot
        plot_tag = card.select_one("div.title-description-plot-container div.ipc-html-content-inner-div")
        plot = plot_tag.text.strip() if plot_tag else None

        data.append({
            "Title": title,
            "Year": year,
            "Runtime": runtime,
            "Rating": rating,
            "Votes": votes,
            "Plot": plot
        })
    
    return pd.DataFrame(data)

# -----------------------------------------------------------
# 4. MAIN EXECUTION FUNCTION
# -----------------------------------------------------------

def scrape_imdb_dynamic_local(url, max_clicks=3, headless=True):
    """Initializes the driver, scrapes content, and returns DataFrame."""
    print("🎬 Starting dynamic scrape...")
    driver = None
    
    try:
        # Calls the local driver initializer
        driver = init_driver_local(headless=headless) 
        driver.get(url)
        print(f"🔗 Opened URL: {url}")
        time.sleep(5) 

        # Step 2: Click the 'Load More' button to load extra pages
        num_clicks = click_load_more(driver, max_clicks=max_clicks)

        # Get page source after all loading is complete
        html = driver.page_source
        
        # Step 3: Parse the loaded HTML
        df = parse_imdb_html(html)
        
        print(f"\n✅ Scraping complete! Parsed {len(df)} movies.")
        
        # Save results to a CSV file locally
        df.to_csv('imdb_movies.csv', index=False)
        print("💾 Results saved to imdb_movies.csv")
        
        return df

    except Exception as e:
        print(f"\n❌ An unexpected error occurred: {e}")
        return pd.DataFrame()
        
    finally:
        # Always close the browser session
        if driver:
            driver.quit()

# -----------------------------------------------------------
# RUN THE SCRAPER
# -----------------------------------------------------------

# The IMDb URL you provided
url = "https://www.imdb.com/search/title/?title_type=feature&release_date=2015-12-01,2025-12-01&sort=user_rating,desc"

# Execute the scraper. It will run headless by default.
# To watch it work, change headless=True to headless=False below.
df_scraped = scrape_imdb_dynamic_local(url, max_clicks=3, headless=True)

# Display the resulting DataFrame
# print("\n--- Scraped Data Head ---")
# print(df_scraped.head())

print(df_scraped)