"""
Neo4j database connection and session management.
"""

import os
from typing import Optional, Any, Dict
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()


class Neo4jConnection:
    """Manages Neo4j database connection and provides session handling."""

    def __init__(self, uri: str, user: str, password: str):
        """
        Initialize Neo4j connection.

        Args:
            uri: Neo4j database URI
            user: Database username
            password: Database password
        """
        self.uri = uri
        self.user = user
        self.password = password
        self._driver = None

    def connect(self):
        """Establish connection to Neo4j database."""
        try:
            self._driver = GraphDatabase.driver(
                self.uri, auth=(self.user, self.password)
            )
            print(f"✅ Connected to Neo4j at {self.uri}")
        except Exception as e:
            print(f"❌ Failed to connect to Neo4j: {e}")
            raise

    def close(self):
        """Close the database connection."""
        if self._driver:
            self._driver.close()
            print("🔐 Neo4j connection closed")

    def execute_query(self, query: str, parameters: Optional[Dict[str, Any]] = None):
        """
        Execute a Cypher query and return results.

        Args:
            query: Cypher query string
            parameters: Query parameters

        Returns:
            Query results
        """
        if not self._driver:
            raise RuntimeError("Database not connected. Call connect() first.")

        with self._driver.session() as session:
            result = session.run(query, parameters or {})
            return [record for record in result]

    def execute_write_transaction(
        self, query: str, parameters: Optional[Dict[str, Any]] = None
    ):
        """
        Execute a write transaction.

        Args:
            query: Cypher query string
            parameters: Query parameters

        Returns:
            Transaction result
        """
        if not self._driver:
            raise RuntimeError("Database not connected. Call connect() first.")

        def _execute_write(tx):
            return tx.run(query, parameters or {})

        with self._driver.session() as session:
            return session.execute_write(_execute_write)


def get_neo4j_connection() -> Neo4jConnection:
    """
    Create Neo4j connection using environment variables.

    Returns:
        Configured Neo4j connection instance
    """
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD", "password")

    connection = Neo4jConnection(uri, user, password)
    connection.connect()
    return connection
