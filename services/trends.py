"""
Google Trends Service
Uses pytrends to fetch demand scores and keyword suggestions.
"""

from pytrends.request import TrendReq
import pandas as pd
import time


class GoogleTrendsService:
    """Handles Google Trends API calls for demand analysis and keyword suggestions."""
    
    def __init__(self):
        """Initialize pytrends with default settings."""
        # Initialize TrendReq with timeout and retries
        self.pytrends = TrendReq(
            hl='en-US',
            tz=360,
            timeout=(10, 25),  # (connect, read) timeout in seconds
            retries=2,
            backoff_factor=0.1
        )
    
    def get_demand_score(self, keyword):
        """
        Fetch Google Trends data and calculate a demand score (12-month average).
        
        Args:
            keyword (str): The search keyword
            
        Returns:
            dict: Success response with demand_score or error response
        """
        try:
            # Build payload for the keyword (12 months of data)
            self.pytrends.build_payload(
                kw_list=[keyword],
                cat=0,  # All categories
                timeframe='today 12-m',  # Last 12 months
                geo='',  # Worldwide (change to 'US' for US only)
                gprop=''  # Google web search
            )
            
            # Get interest over time
            interest_df = self.pytrends.interest_over_time()
            
            if interest_df.empty:
                return {
                    "error": "No data available",
                    "details": "Google Trends returned no data for this keyword. It may be too obscure or have very low search volume."
                }
            
            # Calculate demand score (average interest over 12 months)
            # The values range from 0-100
            if keyword in interest_df.columns:
                demand_score = int(interest_df[keyword].mean())
                
                return {
                    "keyword": keyword,
                    "demand_score": demand_score,
                    "timeframe": "12 months",
                    "details": {
                        "max": int(interest_df[keyword].max()),
                        "min": int(interest_df[keyword].min()),
                        "current": int(interest_df[keyword].iloc[-1])
                    }
                }
            else:
                return {
                    "error": "Failed to fetch Google Trends data",
                    "details": "Keyword not found in response"
                }
                
        except Exception as e:
            return {
                "error": "Failed to fetch Google Trends data",
                "details": str(e)
            }
    
    def get_keyword_suggestions(self, keyword):
        """
        Get related keyword suggestions from Google Trends.
        
        Args:
            keyword (str): The seed keyword
            
        Returns:
            dict: Success response with suggestions list or error response
        """
        try:
            # Method 1: Get related queries (top and rising)
            self.pytrends.build_payload(
                kw_list=[keyword],
                cat=0,
                timeframe='today 12-m',
                geo='',
                gprop=''
            )
            
            # Small delay to avoid rate limiting
            time.sleep(0.5)
            
            related_queries = self.pytrends.related_queries()
            
            suggestions = []
            
            # Extract top related queries
            if keyword in related_queries:
                keyword_data = related_queries[keyword]
                
                # Get "top" queries
                if 'top' in keyword_data and isinstance(keyword_data['top'], pd.DataFrame):
                    top_df = keyword_data['top']
                    if not top_df.empty and 'query' in top_df.columns:
                        top_queries = top_df['query'].tolist()[:10]  # Limit to top 10
                        suggestions.extend(top_queries)
                
                # Get "rising" queries
                if 'rising' in keyword_data and isinstance(keyword_data['rising'], pd.DataFrame):
                    rising_df = keyword_data['rising']
                    if not rising_df.empty and 'query' in rising_df.columns:
                        rising_queries = rising_df['query'].tolist()[:5]  # Limit to top 5
                        # Add rising queries that aren't already in suggestions
                        for query in rising_queries:
                            if query not in suggestions:
                                suggestions.append(query)
            
            # Method 2: Try suggestions endpoint as fallback
            if not suggestions:
                time.sleep(0.5)
                suggestions_response = self.pytrends.suggestions(keyword=keyword)
                if suggestions_response:
                    suggestions = [item['title'] for item in suggestions_response[:10]]
            
            # Remove duplicates while preserving order
            suggestions = list(dict.fromkeys(suggestions))
            
            if suggestions:
                return {
                    "keyword": keyword,
                    "suggestions": suggestions,
                    "count": len(suggestions)
                }
            else:
                return {
                    "keyword": keyword,
                    "suggestions": [],
                    "count": 0,
                    "message": "No related keywords found. The keyword may be too niche or have very low search volume."
                }
                
        except Exception as e:
            return {
                "error": "Failed to fetch suggestions",
                "details": str(e)
            }
    
    def get_related_topics(self, keyword):
        """
        Get related topics from Google Trends (bonus method).
        
        Args:
            keyword (str): The seed keyword
            
        Returns:
            dict: Success response with topics or error response
        """
        try:
            self.pytrends.build_payload(
                kw_list=[keyword],
                cat=0,
                timeframe='today 12-m',
                geo='',
                gprop=''
            )
            
            time.sleep(0.5)
            
            related_topics = self.pytrends.related_topics()
            
            topics = []
            
            if keyword in related_topics:
                keyword_data = related_topics[keyword]
                
                # Get "top" topics
                if 'top' in keyword_data and isinstance(keyword_data['top'], pd.DataFrame):
                    top_df = keyword_data['top']
                    if not top_df.empty and 'topic_title' in top_df.columns:
                        topics = top_df['topic_title'].tolist()[:10]
            
            return {
                "keyword": keyword,
                "topics": topics,
                "count": len(topics)
            }
            
        except Exception as e:
            return {
                "error": "Failed to fetch related topics",
                "details": str(e)
            }

