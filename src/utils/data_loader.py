"""
Data loading utilities for importing movie data into Neo4j.
"""

import ast
import pandas as pd
from typing import List, Dict, Any, Optional
from ..database.connection import Neo4jConnection
from ..models.graph_models import Movie, Person, Genre


class DataLoader:
    """Handles loading data from various sources into the Neo4j graph."""

    def __init__(self, connection: Neo4jConnection):
        """Initialize with Neo4j connection."""
        self.connection = connection

    def create_constraints_and_indexes(self):
        """Create database constraints and indexes for better performance."""
        constraints_and_indexes = [
            # Unique constraints
            "CREATE CONSTRAINT movie_title_unique IF NOT EXISTS FOR (m:Movie) REQUIRE m.title IS UNIQUE",
            "CREATE CONSTRAINT person_name_unique IF NOT EXISTS FOR (p:Person) REQUIRE p.name IS UNIQUE",
            "CREATE CONSTRAINT genre_name_unique IF NOT EXISTS FOR (g:Genre) REQUIRE g.name IS UNIQUE",
            # Indexes for common queries
            "CREATE INDEX movie_year_idx IF NOT EXISTS FOR (m:Movie) ON (m.year)",
            "CREATE INDEX movie_rating_idx IF NOT EXISTS FOR (m:Movie) ON (m.vote_average)",
            "CREATE INDEX person_popularity_idx IF NOT EXISTS FOR (p:Person) ON (p.popularity)",
        ]

        for constraint in constraints_and_indexes:
            try:
                self.connection.execute_query(constraint)
                print(f"✅ Created: {constraint.split()[1]}")
            except Exception as e:
                print(f"⚠️ Constraint/Index already exists or failed: {e}")

    def load_movies_from_csv(self, csv_file_path: str, batch_size: int = 100):
        """
        Load movies from CSV file.

        Args:
            csv_file_path: Path to the CSV file
            batch_size: Number of records to process at once
        """
        print(f"📁 Loading movies from {csv_file_path}")

        df = pd.read_csv(csv_file_path)
        total_rows = len(df)
        processed = 0

        # Process in batches
        for i in range(0, total_rows, batch_size):
            batch = df.iloc[i : i + batch_size]

            # Prepare batch data
            movies_data = []
            for _, row in batch.iterrows():
                movie_data = {
                    "title": str(row.get("title", "")),
                    "year": (
                        int(row.get("release_date", "1900")[:4])
                        if pd.notna(row.get("release_date"))
                        else 1900
                    ),
                    "overview": (
                        str(row.get("overview", ""))
                        if pd.notna(row.get("overview"))
                        else None
                    ),
                    "runtime": (
                        int(row.get("runtime", 0))
                        if pd.notna(row.get("runtime")) and row.get("runtime") != 0
                        else None
                    ),
                    "budget": (
                        int(row.get("budget", 0))
                        if pd.notna(row.get("budget")) and row.get("budget") != 0
                        else None
                    ),
                    "revenue": (
                        int(row.get("revenue", 0))
                        if pd.notna(row.get("revenue")) and row.get("revenue") != 0
                        else None
                    ),
                    "vote_average": (
                        float(row.get("vote_average", 0))
                        if pd.notna(row.get("vote_average"))
                        else None
                    ),
                    "vote_count": (
                        int(row.get("vote_count", 0))
                        if pd.notna(row.get("vote_count"))
                        else None
                    ),
                    "popularity": (
                        float(row.get("popularity", 0))
                        if pd.notna(row.get("popularity"))
                        else None
                    ),
                    "tmdb_id": (
                        int(row.get("id", 0)) if pd.notna(row.get("id")) else None
                    ),
                }
                movies_data.append(movie_data)

            # Batch insert movies
            query = """
            UNWIND $movies_data AS movie
            MERGE (m:Movie {title: movie.title})
            SET m.year = movie.year,
                m.overview = movie.overview,
                m.runtime = movie.runtime,
                m.budget = movie.budget,
                m.revenue = movie.revenue,
                m.vote_average = movie.vote_average,
                m.vote_count = movie.vote_count,
                m.popularity = movie.popularity,
                m.tmdb_id = movie.tmdb_id
            """

            self.connection.execute_write_transaction(
                query, {"movies_data": movies_data}
            )
            processed += len(batch)
            print(f"📊 Processed {processed}/{total_rows} movies")

        print(f"✅ Successfully loaded {total_rows} movies")

    def load_cast_and_crew_from_csv(self, csv_file_path: str, batch_size: int = 50):
        """
        Load cast and crew data from TMDB credits CSV file.
        Expected format: CSV with columns: movie_id, title, cast, crew
        Where cast and crew are JSON strings containing arrays of people data.

        Args:
            csv_file_path: Path to the TMDB credits CSV file
            batch_size: Number of records to process at once
        """
        print(f"👥 Loading cast and crew from {csv_file_path}")

        try:
            df = pd.read_csv(csv_file_path)
            total_rows = len(df)
            processed = 0

            print(f"📊 Found {total_rows} movies with cast/crew data")

            for i in range(0, total_rows, batch_size):
                batch = df.iloc[i : i + batch_size]

                cast_data = []
                crew_data = []

                for _, row in batch.iterrows():
                    movie_title = str(row.get("title", "")).strip()

                    # Skip if no movie title
                    if not movie_title:
                        continue

                    # Parse cast data (JSON string)
                    try:
                        cast_json = row.get("cast", "[]")
                        if pd.notna(cast_json) and str(cast_json).strip() not in [
                            "[]",
                            "",
                            "nan",
                        ]:
                            # Use ast.literal_eval to safely parse Python-style strings
                            cast_list = ast.literal_eval(cast_json)

                            for cast_member in cast_list:
                                if isinstance(cast_member, dict) and cast_member.get(
                                    "name"
                                ):
                                    cast_data.append(
                                        {
                                            "name": str(
                                                cast_member.get("name", "")
                                            ).strip(),
                                            "movie_title": movie_title,
                                            "character": str(
                                                cast_member.get("character", "")
                                            ).strip()
                                            or None,
                                            "order": cast_member.get("order", 999),
                                            "cast_id": cast_member.get("cast_id"),
                                            "credit_id": cast_member.get("credit_id"),
                                            "gender": cast_member.get("gender"),
                                            "profile_path": cast_member.get(
                                                "profile_path"
                                            ),
                                        }
                                    )
                    except (ValueError, SyntaxError, TypeError):
                        # Skip silently for malformed data
                        continue

                    # Parse crew data (JSON string)
                    try:
                        crew_json = row.get("crew", "[]")
                        if pd.notna(crew_json) and str(crew_json).strip() not in [
                            "[]",
                            "",
                            "nan",
                        ]:
                            # Use ast.literal_eval to safely parse Python-style strings
                            crew_list = ast.literal_eval(crew_json)

                            for crew_member in crew_list:
                                if isinstance(crew_member, dict) and crew_member.get(
                                    "name"
                                ):
                                    job = (
                                        str(crew_member.get("job", "")).strip().lower()
                                    )

                                    # Focus on key roles: directors, producers, writers
                                    if job in [
                                        "director",
                                        "producer",
                                        "executive producer",
                                        "writer",
                                        "screenplay",
                                        "cinematographer",
                                        "composer",
                                    ]:
                                        crew_data.append(
                                            {
                                                "name": str(
                                                    crew_member.get("name", "")
                                                ).strip(),
                                                "movie_title": movie_title,
                                                "job": job,
                                                "department": crew_member.get(
                                                    "department", ""
                                                ),
                                                "credit_id": crew_member.get(
                                                    "credit_id"
                                                ),
                                                "gender": crew_member.get("gender"),
                                                "profile_path": crew_member.get(
                                                    "profile_path"
                                                ),
                                            }
                                        )
                    except (ValueError, SyntaxError, TypeError):
                        # Skip silently for malformed data
                        continue

                # Load actors in batch
                if cast_data:
                    actor_query = """
                    UNWIND $cast_data AS cast
                    MERGE (p:Person {name: cast.name})
                    MERGE (m:Movie {title: cast.movie_title})
                    MERGE (p)-[r:ACTED_IN]->(m)
                    SET r.character = cast.character,
                        r.cast_order = cast.order,
                        r.cast_id = cast.cast_id,
                        r.credit_id = cast.credit_id
                    SET p.gender = COALESCE(p.gender, cast.gender),
                        p.profile_path = COALESCE(p.profile_path, cast.profile_path)
                    """
                    self.connection.execute_write_transaction(
                        actor_query, {"cast_data": cast_data}
                    )

                # Load crew in batch
                if crew_data:
                    # Group crew by job type for different relationship types
                    directors = [c for c in crew_data if c["job"] == "director"]
                    producers = [c for c in crew_data if "producer" in c["job"]]
                    writers = [
                        c for c in crew_data if c["job"] in ["writer", "screenplay"]
                    ]
                    others = [
                        c for c in crew_data if c not in directors + producers + writers
                    ]

                    # Load directors
                    if directors:
                        director_query = """
                        UNWIND $crew_data AS crew
                        MERGE (p:Person {name: crew.name})
                        MERGE (m:Movie {title: crew.movie_title})
                        MERGE (p)-[r:DIRECTED]->(m)
                        SET r.credit_id = crew.credit_id,
                            r.department = crew.department
                        SET p.gender = COALESCE(p.gender, crew.gender),
                            p.profile_path = COALESCE(p.profile_path, crew.profile_path)
                        """
                        self.connection.execute_write_transaction(
                            director_query, {"crew_data": directors}
                        )

                    # Load producers
                    if producers:
                        producer_query = """
                        UNWIND $crew_data AS crew
                        MERGE (p:Person {name: crew.name})
                        MERGE (m:Movie {title: crew.movie_title})
                        MERGE (p)-[r:PRODUCED]->(m)
                        SET r.job = crew.job,
                            r.credit_id = crew.credit_id,
                            r.department = crew.department
                        SET p.gender = COALESCE(p.gender, crew.gender),
                            p.profile_path = COALESCE(p.profile_path, crew.profile_path)
                        """
                        self.connection.execute_write_transaction(
                            producer_query, {"crew_data": producers}
                        )

                    # Load writers
                    if writers:
                        writer_query = """
                        UNWIND $crew_data AS crew
                        MERGE (p:Person {name: crew.name})
                        MERGE (m:Movie {title: crew.movie_title})
                        MERGE (p)-[r:WROTE]->(m)
                        SET r.job = crew.job,
                            r.credit_id = crew.credit_id,
                            r.department = crew.department
                        SET p.gender = COALESCE(p.gender, crew.gender),
                            p.profile_path = COALESCE(p.profile_path, crew.profile_path)
                        """
                        self.connection.execute_write_transaction(
                            writer_query, {"crew_data": writers}
                        )

                    # Load other crew members
                    if others:
                        other_query = """
                        UNWIND $crew_data AS crew
                        MERGE (p:Person {name: crew.name})
                        MERGE (m:Movie {title: crew.movie_title})
                        MERGE (p)-[r:WORKED_ON]->(m)
                        SET r.job = crew.job,
                            r.credit_id = crew.credit_id,
                            r.department = crew.department
                        SET p.gender = COALESCE(p.gender, crew.gender),
                            p.profile_path = COALESCE(p.profile_path, crew.profile_path)
                        """
                        self.connection.execute_write_transaction(
                            other_query, {"crew_data": others}
                        )

                processed += len(batch)
                print(
                    f"👥 Processed {processed}/{total_rows} movies ({len(cast_data)} cast, {len(crew_data)} crew)"
                )

            print(f"✅ Successfully loaded cast and crew data from {total_rows} movies")

        except FileNotFoundError:
            print(f"❌ File not found: {csv_file_path}")
        except Exception as e:
            print(f"❌ Error loading cast and crew data: {e}")

    def _load_genres_from_list(self, movie_genres_data: List[Dict[str, Any]]):
        """
        Load genre data from a list of dictionaries.
        Expected format: [{'movie_title': 'Title', 'genres': ['Action', 'Drama']}, ...]

        Args:
            movie_genres_data: List of dictionaries with movie titles and their genres
        """
        print(f"🏷️ Loading genres for {len(movie_genres_data)} movies")

        query = """
        UNWIND $movie_genres_data AS movie_genre
        MATCH (m:Movie {title: movie_genre.movie_title})
        UNWIND movie_genre.genres AS genre_name
        MERGE (g:Genre {name: genre_name})
        MERGE (m)-[:HAS_GENRE]->(g)
        """

        self.connection.execute_write_transaction(
            query, {"movie_genres_data": movie_genres_data}
        )
        print("✅ Successfully loaded genre data")

    def load_genres_from_csv(self, csv_file_path: str, batch_size: int = 100):
        """
        Load genre data from TMDB movies CSV file.
        The genres column contains JSON data like: [{"id": 28, "name": "Action"}, ...]

        Args:
            csv_file_path: Path to the TMDB movies CSV file
            batch_size: Number of records to process at once
        """
        print(f"🏷️ Loading genres from {csv_file_path}")

        try:
            df = pd.read_csv(csv_file_path)
            total_rows = len(df)
            processed = 0

            for i in range(0, total_rows, batch_size):
                batch = df.iloc[i : i + batch_size]

                movie_genres_data = []

                for _, row in batch.iterrows():
                    movie_title = str(row.get("title", "")).strip()

                    if not movie_title:
                        continue

                    try:
                        genres_json = row.get("genres", "[]")
                        if pd.notna(genres_json) and str(genres_json).strip() not in [
                            "[]",
                            "",
                            "nan",
                        ]:
                            # Use ast.literal_eval to safely parse Python-style strings
                            genres_list = ast.literal_eval(genres_json)

                            # Extract genre names
                            genre_names = []
                            for genre in genres_list:
                                if isinstance(genre, dict) and "name" in genre:
                                    genre_names.append(str(genre["name"]).strip())

                            if genre_names:
                                movie_genres_data.append(
                                    {"movie_title": movie_title, "genres": genre_names}
                                )

                    except (ValueError, SyntaxError, TypeError):
                        # Skip silently for malformed data
                        continue

                # Load genres in batch
                if movie_genres_data:
                    self._load_genres_from_list(movie_genres_data)

                processed += len(batch)
                print(f"🏷️ Processed {processed}/{total_rows} movies for genre data")

            print(f"✅ Successfully loaded genre data")

        except FileNotFoundError:
            print(f"❌ File not found: {csv_file_path}")
        except Exception as e:
            print(f"❌ Error loading genre data: {e}")