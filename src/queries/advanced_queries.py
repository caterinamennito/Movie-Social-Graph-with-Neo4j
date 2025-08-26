"""
Advanced Cypher queries including aggregations and graph analysis.
"""

from typing import List, Dict, Any, Optional
from ..database.connection import Neo4jConnection


class AdvancedQueries:
    """Collection of advanced queries for graph analysis."""

    def __init__(self, connection: Neo4jConnection):
        """Initialize with Neo4j connection."""
        self.connection = connection

    def most_frequent_collaborators(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Find the most frequent actor-director collaboration pairs.

        Args:
            limit: Maximum number of results to return

        Returns:
            List of collaborator pairs with collaboration count
        """
        query = """
        MATCH (actor:Person)-[:ACTED_IN]->(movie:Movie)<-[:DIRECTED]-(director:Person)
        WITH actor, director, COUNT(movie) AS collaborations, COLLECT(movie.title) AS movies
        WHERE collaborations >= 2
        RETURN actor.name AS actor, director.name AS director, 
               collaborations, movies
        ORDER BY collaborations DESC
        LIMIT $limit
        """

        results = self.connection.execute_query(query, {"limit": limit})
        return [dict(record) for record in results]

    def most_popular_genres(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Find the most popular genres by number of movies.

        Args:
            limit: Maximum number of results to return

        Returns:
            List of genres with movie counts
        """
        query = """
        MATCH (g:Genre)<-[:HAS_GENRE]-(m:Movie)
        WITH g, COUNT(m) AS movie_count, AVG(m.vote_average) AS avg_rating
        RETURN g.name AS genre, movie_count, ROUND(avg_rating, 2) AS average_rating
        ORDER BY movie_count DESC
        LIMIT $limit
        """

        results = self.connection.execute_query(query, {"limit": limit})
        return [dict(record) for record in results]
