import requests
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)

class GoogleSearchService:
    """Service for Google Search API integration"""
    
    def __init__(self, api_key: str, search_engine_id: str):
        self.api_key = api_key
        self.search_engine_id = search_engine_id
        self.api_url = "https://www.googleapis.com/customsearch/v1"
    
    def search(self, query: str, num_results: int = 10) -> Optional[List[Dict]]:
        """
        Perform a Google search using Custom Search API
        
        Args:
            query: Search query string
            num_results: Number of results to return
            
        Returns:
            List of search results with title, link, snippet
        """
        try:
            params = {
                'q': query,
                'key': self.api_key,
                'cx': self.search_engine_id,
                'num': min(num_results, 10),  # Google API max per request
            }
            
            response = requests.get(self.api_url, params=params, timeout=10)
            response.raise_for_status()
            
            results = []
            data = response.json()
            
            if 'items' in data:
                for item in data['items']:
                    result = {
                        'title': item.get('title'),
                        'link': item.get('link'),
                        'snippet': item.get('snippet'),
                        'source': 'google_search'
                    }
                    results.append(result)
            
            logger.info(f"Google search completed: {query} - {len(results)} results")
            return results
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Google Search API error: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error in Google search: {str(e)}")
            return None
    
    def search_with_fallback(self, query: str, 
                            local_search_func=None,
                            num_results: int = 10) -> Dict:
        """
        Perform Google search with fallback to local database search
        
        Args:
            query: Search query
            local_search_func: Function to call for local database search
            num_results: Number of results
            
        Returns:
            Dictionary with 'google_results' and 'local_results'
        """
        results = {
            'google_results': [],
            'local_results': [],
            'total_results': 0
        }
        
        # Try Google Search first
        google_results = self.search(query, num_results)
        if google_results:
            results['google_results'] = google_results
        
        # Try local database search if function provided
        if local_search_func and callable(local_search_func):
            try:
                local_results = local_search_func(query)
                results['local_results'] = local_results
            except Exception as e:
                logger.error(f"Local search error: {str(e)}")
        
        results['total_results'] = len(results['google_results']) + len(results['local_results'])
        return results
