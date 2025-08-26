"""
Data models for the movie social graph.
"""

from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from datetime import datetime


@dataclass
class Movie:
    """Represents a movie in the graph."""

    title: str
    year: int
    imdb_id: Optional[str] = None
    tmdb_id: Optional[int] = None
    overview: Optional[str] = None
    runtime: Optional[int] = None
    budget: Optional[int] = None
    revenue: Optional[int] = None
    popularity: Optional[float] = None
    vote_average: Optional[float] = None
    vote_count: Optional[int] = None
    release_date: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert movie to dictionary for Neo4j."""
        return {k: v for k, v in self.__dict__.items() if v is not None}


@dataclass
class Person:
    """Represents a person (actor/director) in the graph."""

    name: str
    imdb_id: Optional[str] = None
    tmdb_id: Optional[int] = None
    biography: Optional[str] = None
    birthday: Optional[str] = None
    deathday: Optional[str] = None
    place_of_birth: Optional[str] = None
    popularity: Optional[float] = None
    profile_path: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert person to dictionary for Neo4j."""
        return {k: v for k, v in self.__dict__.items() if v is not None}


@dataclass
class Genre:
    """Represents a movie genre."""

    name: str
    tmdb_id: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert genre to dictionary for Neo4j."""
        return {k: v for k, v in self.__dict__.items() if v is not None}


@dataclass
class ActedInRelationship:
    """Represents ACTED_IN relationship between Person and Movie."""

    character: Optional[str] = None
    order: Optional[int] = None  # Order in cast list

    def to_dict(self) -> Dict[str, Any]:
        """Convert relationship to dictionary for Neo4j."""
        return {k: v for k, v in self.__dict__.items() if v is not None}


@dataclass
class DirectedRelationship:
    """Represents DIRECTED relationship between Person and Movie."""

    job: str = "Director"  # Could be "Director", "Co-Director", etc.

    def to_dict(self) -> Dict[str, Any]:
        """Convert relationship to dictionary for Neo4j."""
        return {k: v for k, v in self.__dict__.items() if v is not None}
