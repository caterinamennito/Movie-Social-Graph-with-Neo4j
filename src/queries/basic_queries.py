"""
Basic Cypher queries for exploring the movie graph.
"""

from typing import List, Dict, Any, Optional
from ..database.connection import Neo4jConnection


class BasicQueries:
    """Collection of basic queries for the movie graph."""

    def __init__(self, connection: Neo4jConnection):
        """Initialize with Neo4j connection."""
        self.connection = connection

    def find_movies_by_director(self, director_name: str) -> List[Dict[str, Any]]:
        """
        Find all movies directed by a specific director.

        Args:
            director_name: Name of the director

        Returns:
            List of movies with their details
        """
        query = """
        MATCH (p:Person {name: $director_name})-[:DIRECTED]->(m:Movie)
        RETURN m.title AS title, m.year AS year, m.overview AS overview
        ORDER BY m.year DESC
        """

        results = self.connection.execute_query(query, {"director_name": director_name})
        return [dict(record) for record in results]

    def find_actors_in_movie(self, movie_title: str) -> List[Dict[str, Any]]:
        """
        Find all actors who appeared in a specific movie.

        Args:
            movie_title: Title of the movie

        Returns:
            List of actors with their character names
        """
        query = """
        MATCH (p:Person)-[r:ACTED_IN]->(m:Movie {title: $movie_title})
        RETURN p.name AS actor, r.character AS character, r.order AS cast_order
        ORDER BY r.order
        """

        results = self.connection.execute_query(query, {"movie_title": movie_title})
        return [dict(record) for record in results]

    def find_movies_by_genre_and_year(
        self, genre_name: str, min_year: int
    ) -> List[Dict[str, Any]]:
        """
        Find movies in a specific genre after a given year.

        Args:
            genre_name: Name of the genre
            min_year: Minimum year for movies

        Returns:
            List of movies matching criteria
        """
        query = """
        MATCH (m:Movie)-[:HAS_GENRE]->(g:Genre {name: $genre_name})
        WHERE m.year >= $min_year
        RETURN m.title AS title, m.year AS year, m.vote_average AS rating
        ORDER BY m.vote_average DESC, m.year DESC
        """

        results = self.connection.execute_query(
            query, {"genre_name": genre_name, "min_year": min_year}
        )
        return [dict(record) for record in results]

    def find_co_actors(self, actor_name: str) -> List[Dict[str, Any]]:
        """
        Find actors who co-starred with a given actor.

        Args:
            actor_name: Name of the actor

        Returns:
            List of co-actors and movies they appeared in together
        """
        query = """
        MATCH (a1:Person {name: $actor_name})-[:ACTED_IN]->(m:Movie)<-[:ACTED_IN]-(a2:Person)
        WHERE a1 <> a2
        RETURN a2.name AS co_actor, m.title AS movie, m.year AS year
        ORDER BY m.year DESC
        """

        results = self.connection.execute_query(query, {"actor_name": actor_name})
        return [dict(record) for record in results]

    def find_person_filmography(
        self, person_name: str
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get complete filmography for a person (both acting and directing).

        Args:
            person_name: Name of the person

        Returns:
            Dictionary with 'acted' and 'directed' movie lists
        """
        # Acting roles
        acting_query = """
        MATCH (p:Person {name: $person_name})-[r:ACTED_IN]->(m:Movie)
        RETURN m.title AS title, m.year AS year, r.character AS character
        ORDER BY m.year DESC
        """

        # Directing roles
        directing_query = """
        MATCH (p:Person {name: $person_name})-[:DIRECTED]->(m:Movie)
        RETURN m.title AS title, m.year AS year
        ORDER BY m.year DESC
        """

        acted = self.connection.execute_query(
            acting_query, {"person_name": person_name}
        )
        directed = self.connection.execute_query(
            directing_query, {"person_name": person_name}
        )

        return {
            "acted": [dict(record) for record in acted],
            "directed": [dict(record) for record in directed],
        }
