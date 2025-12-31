"""
Test Agent Tools
Tests the underlying tools used by agents.
"""

import sys
from pathlib import Path
import pytest

# Add paths
sys.path.insert(0, str(Path(__file__).parent.parent / "agents"))
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))


class TestPuzzleGenerationTools:
    """Test puzzle generation tools."""
    
    def test_single_puzzle_generation(self):
        """Test single puzzle generation tool."""
        from agents.tools import PuzzleGenerationTools
        
        tools = PuzzleGenerationTools()
        puzzle = tools.generate_single_puzzle("logic", 3)
        
        assert "category" in puzzle
        assert "difficulty" in puzzle
        assert "puzzle_text" in puzzle
        assert "solution" in puzzle
        assert "hint" in puzzle
        assert puzzle["category"] == "logic"
        assert puzzle["difficulty"] == 3
    
    def test_batch_generation(self):
        """Test batch puzzle generation."""
        from agents.tools import PuzzleGenerationTools
        
        tools = PuzzleGenerationTools()
        result = tools.generate_batch_puzzles(
            count=10,
            categories=["logic", "math"],
            difficulty_distribution={1: 0.3, 2: 0.3, 3: 0.4}
        )
        
        assert result["count"] == 10
        assert len(result["puzzles"]) == 10
        assert "categories" in result
        assert "difficulties" in result


class TestMetadataGenerationTools:
    """Test metadata generation tools."""
    
    def test_metadata_generation(self):
        """Test metadata generation tool."""
        from agents.tools import MetadataGenerationTools
        
        tools = MetadataGenerationTools()
        
        puzzle = {
            "id": "test_001",
            "category": "logic",
            "difficulty": 3,
            "puzzle_text": "Test",
            "solution": "answer",
            "hint": "hint"
        }
        
        metadata = tools.generate_metadata(1, puzzle, difficulty_score=7.5)
        
        assert "name" in metadata
        assert "description" in metadata
        assert "attributes" in metadata
        assert len(metadata["attributes"]) > 0


class TestArtGenerationTools:
    """Test art generation tools."""
    
    def test_prompt_generation(self):
        """Test art prompt generation."""
        from agents.tools import ArtGenerationTools
        
        tools = ArtGenerationTools()
        
        metadata = {
            "attributes": [
                {"trait_type": "Faction", "value": "Logic Lords"},
                {"trait_type": "Tier", "value": "Gold"},
                {"trait_type": "Category", "value": "Logic"}
            ]
        }
        
        prompt = tools.generate_art_prompt(metadata)
        assert isinstance(prompt, str)
        assert len(prompt) > 0



