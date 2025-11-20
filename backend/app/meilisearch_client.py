import meilisearch
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class MeilisearchClient:
    def __init__(self):
        self.client = meilisearch.Client(
            settings.meilisearch_url,
            settings.meilisearch_key
        )
        self.index_name = settings.meilisearch_index
        self._setup_index()
    
    def _setup_index(self):
        """Setup Meilisearch index with configuration"""
        try:
            # Create index if it doesn't exist
            try:
                self.client.get_index(self.index_name)
            except:
                self.client.create_index(self.index_name, {'primaryKey': 'id'})
                logger.info(f"Created Meilisearch index: {self.index_name}")
            
            # Configure searchable attributes
            index = self.client.index(self.index_name)
            index.update_searchable_attributes(['content', 'name', 'author'])
            index.update_filterable_attributes(['author', 'document_id'])
            
        except Exception as e:
            logger.error(f"Failed to setup Meilisearch index: {e}")
    
    def search(self, query: str, limit: int = 20):
        """Search documents in Meilisearch"""
        try:
            index = self.client.index(self.index_name)
            results = index.search(query, {
                'limit': limit,
                'attributesToHighlight': ['content'],
                'highlightPreTag': '<mark>',
                'highlightPostTag': '</mark>',
            })
            return results
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return {'hits': [], 'processingTimeMs': 0, 'query': query}


# Global client instance
meilisearch_client = MeilisearchClient()
