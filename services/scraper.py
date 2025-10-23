"""
Adobe Stock Scraper Service
Uses requests + BeautifulSoup to scrape search result counts.

⚠️ WARNING: This scraper is BRITTLE!
The CSS selectors used here are based on Adobe Stock's current HTML structure.
When Adobe redesigns their website, these selectors WILL BREAK and require manual updates.
"""

import requests
from bs4 import BeautifulSoup
import re
import os


class AdobeStockScraper:
    """Scrapes Adobe Stock search results to extract competition scores."""
    
    def __init__(self):
        self.base_url = os.getenv('ADOBE_STOCK_SEARCH_URL', 'https://stock.adobe.com/search')
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
    
    def get_competition_score(self, keyword):
        """
        Scrape Adobe Stock for the total number of search results for a given keyword.
        
        Args:
            keyword (str): The search keyword
            
        Returns:
            dict: Success response with competition_score or error response
        """
        try:
            # Build search URL
            search_url = f"{self.base_url}?k={keyword}"
            
            # Make request
            response = requests.get(search_url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Strategy 1: Look for result count in common locations
            # Adobe Stock typically shows "X Results" or similar
            result_count = self._extract_result_count(soup)
            
            if result_count is not None:
                return {
                    "keyword": keyword,
                    "competition_score": result_count
                }
            else:
                # If we can't find the count, it might be JavaScript-rendered
                return {
                    "error": "Could not extract result count",
                    "details": "The result count element was not found. Adobe Stock may have changed their HTML structure, or the content is JavaScript-rendered.",
                    "suggestion": "You may need to use Selenium as a fallback (WARNING: very slow)"
                }
                
        except requests.exceptions.RequestException as e:
            return {
                "error": "Network request failed",
                "details": str(e)
            }
        except Exception as e:
            return {
                "error": "Scraping failed",
                "details": str(e)
            }
    
    def _extract_result_count(self, soup):
        """
        Extract the result count from the parsed HTML.
        
        ⚠️ BRITTLE SELECTORS - These will break when Adobe updates their site!
        
        Common patterns to look for:
        - Text containing "X Results", "X results", "X images", etc.
        - Meta tags with result counts
        - Data attributes with counts
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            int: Result count or None if not found
        """
        
        # Pattern 1: Look for elements with "results" text
        # Example: <span>1,234,567 Results</span>
        possible_selectors = [
            'span[class*="search-result"]',
            'div[class*="search-result"]',
            'span[class*="result-count"]',
            'div[class*="result-count"]',
            'h1[class*="result"]',
            'p[class*="result"]',
        ]
        
        for selector in possible_selectors:
            elements = soup.select(selector)
            for element in elements:
                text = element.get_text(strip=True)
                count = self._extract_number_from_text(text)
                if count is not None:
                    return count
        
        # Pattern 2: Look for any element containing "result" in text
        all_text_elements = soup.find_all(string=re.compile(r'\d.*result', re.IGNORECASE))
        for text in all_text_elements:
            count = self._extract_number_from_text(text)
            if count is not None:
                return count
        
        # Pattern 3: Look for data attributes
        elements_with_data = soup.find_all(attrs={'data-count': True})
        for element in elements_with_data:
            try:
                return int(element['data-count'])
            except (ValueError, KeyError):
                continue
        
        # Pattern 4: Meta tags
        meta_count = soup.find('meta', attrs={'name': re.compile(r'.*count.*', re.IGNORECASE)})
        if meta_count and meta_count.get('content'):
            count = self._extract_number_from_text(meta_count['content'])
            if count is not None:
                return count
        
        return None
    
    def _extract_number_from_text(self, text):
        """
        Extract a number from text like "1,234,567 Results" or "1234567 images"
        
        Args:
            text (str): Text containing a number
            
        Returns:
            int: Extracted number or None
        """
        # Remove commas and extract digits
        # Look for patterns like "1,234,567 Results" or "1234567"
        match = re.search(r'([\d,]+)\s*(?:result|image|photo|vector)', text, re.IGNORECASE)
        if match:
            number_str = match.group(1).replace(',', '')
            try:
                return int(number_str)
            except ValueError:
                return None
        
        # Try to extract any large number (assuming result counts are typically > 100)
        match = re.search(r'([\d,]+)', text)
        if match:
            number_str = match.group(1).replace(',', '')
            try:
                number = int(number_str)
                if number > 100:  # Reasonable threshold for result counts
                    return number
            except ValueError:
                return None
        
        return None


# Optional: Selenium fallback (only use if requests method fails)
def get_competition_score_selenium(keyword):
    """
    ⚠️ SLOW FALLBACK METHOD - Only use if requests + BeautifulSoup fails!
    
    This method uses Selenium to render JavaScript and extract the result count.
    WARNING: This is SIGNIFICANTLY slower (2-5 seconds vs 200ms) and resource-heavy.
    It will dramatically increase API response time for your React client.
    
    Args:
        keyword (str): The search keyword
        
    Returns:
        dict: Success response with competition_score or error response
    """
    try:
        from selenium import webdriver
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.webdriver.chrome.options import Options
        
        # Setup headless Chrome
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        
        driver = webdriver.Chrome(options=chrome_options)
        
        try:
            # Navigate to search page
            search_url = f"https://stock.adobe.com/search?k={keyword}"
            driver.get(search_url)
            
            # Wait for result count to load (adjust selector as needed)
            wait = WebDriverWait(driver, 10)
            
            # Try multiple possible selectors
            possible_selectors = [
                (By.CSS_SELECTOR, 'span[class*="result"]'),
                (By.CSS_SELECTOR, 'div[class*="result-count"]'),
                (By.XPATH, '//*[contains(text(), "result") or contains(text(), "Result")]'),
            ]
            
            for by, selector in possible_selectors:
                try:
                    element = wait.until(EC.presence_of_element_located((by, selector)))
                    text = element.text
                    
                    # Extract number
                    scraper = AdobeStockScraper()
                    count = scraper._extract_number_from_text(text)
                    
                    if count is not None:
                        return {
                            "keyword": keyword,
                            "competition_score": count,
                            "method": "selenium"
                        }
                except:
                    continue
            
            return {
                "error": "Could not extract result count with Selenium",
                "details": "Selectors may need updating"
            }
            
        finally:
            driver.quit()
            
    except ImportError:
        return {
            "error": "Selenium not available",
            "details": "Install selenium and chromedriver to use this fallback method"
        }
    except Exception as e:
        return {
            "error": "Selenium scraping failed",
            "details": str(e)
        }

