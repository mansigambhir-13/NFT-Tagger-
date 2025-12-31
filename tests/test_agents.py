"""
Comprehensive Agent Tests
Tests all Strands/LangChain agents.
"""

import os
import sys
from pathlib import Path
import pytest
from dotenv import load_dotenv

# Add paths
sys.path.insert(0, str(Path(__file__).parent.parent / "agents"))
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

load_dotenv()


@pytest.fixture
def api_key():
    """Get API key or skip tests."""
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        pytest.skip("OPENAI_API_KEY not set")
    return key


class TestPuzzleGenerationAgent:
    """Test PuzzleGenerationAgent."""
    
    def test_agent_initialization(self, api_key):
        """Test agent can be initialized."""
        from agents import PuzzleGenerationAgent
        
        agent = PuzzleGenerationAgent(model="gpt-3.5-turbo", openai_api_key=api_key)
        assert agent is not None
        assert agent.tools is not None
    
    def test_direct_puzzle_generation(self, api_key):
        """Test direct puzzle generation."""
        from agents import PuzzleGenerationAgent
        
        agent = PuzzleGenerationAgent(model="gpt-3.5-turbo", openai_api_key=api_key)
        puzzle = agent.generate_single("logic", 3)
        
        assert "category" in puzzle
        assert "difficulty" in puzzle
        assert "puzzle_text" in puzzle
        assert puzzle["category"] == "logic"
        assert puzzle["difficulty"] == 3
    
    def test_batch_generation(self, api_key):
        """Test batch puzzle generation."""
        from agents import PuzzleGenerationAgent
        
        agent = PuzzleGenerationAgent(model="gpt-3.5-turbo", openai_api_key=api_key)
        result = agent.generate_batch(count=5, categories=["logic", "math"])
        
        assert result["count"] == 5
        assert len(result["puzzles"]) == 5


class TestPuzzleTestingAgent:
    """Test PuzzleTestingAgent."""
    
    def test_agent_initialization(self, api_key):
        """Test agent can be initialized."""
        from agents import PuzzleTestingAgent
        
        agent = PuzzleTestingAgent(
            test_model="gpt-3.5-turbo",
            agent_model="gpt-3.5-turbo",
            openai_api_key=api_key
        )
        assert agent is not None
    
    def test_single_puzzle_testing(self, api_key):
        """Test single puzzle testing."""
        from agents import PuzzleTestingAgent
        
        agent = PuzzleTestingAgent(
            test_model="gpt-3.5-turbo",
            agent_model="gpt-3.5-turbo",
            openai_api_key=api_key
        )
        
        puzzle = {
            "id": "test_001",
            "category": "logic",
            "difficulty": 1,
            "puzzle_text": "If all roses are flowers, and this is a rose, what is it?",
            "solution": "flower",
            "hint": "Think about categories"
        }
        
        result = agent.test_single(puzzle)
        assert "difficulty_score" in result
        assert "solve_time_seconds" in result
        assert result["difficulty_score"] >= 0
        assert result["difficulty_score"] <= 10


class TestMetadataGenerationAgent:
    """Test MetadataGenerationAgent."""
    
    def test_agent_initialization(self, api_key):
        """Test agent can be initialized."""
        from agents import MetadataGenerationAgent
        
        agent = MetadataGenerationAgent(
            collection_name="TestCollection",
            base_uri="https://test.com",
            openai_api_key=api_key
        )
        assert agent is not None
    
    def test_metadata_generation(self, api_key):
        """Test metadata generation."""
        from agents import MetadataGenerationAgent
        
        agent = MetadataGenerationAgent(openai_api_key=api_key)
        
        puzzle = {
            "id": "test_001",
            "category": "logic",
            "difficulty": 3,
            "puzzle_text": "Test puzzle",
            "solution": "answer",
            "hint": "hint"
        }
        
        metadata = agent.generate_single(1, puzzle, difficulty_score=7.5)
        
        assert "name" in metadata
        assert "description" in metadata
        assert "attributes" in metadata
        assert "properties" in metadata
        assert metadata["name"].startswith("CyberKeycards")


class TestArtGenerationAgent:
    """Test ArtGenerationAgent."""
    
    def test_agent_initialization(self, api_key):
        """Test agent can be initialized."""
        from agents import ArtGenerationAgent
        
        agent = ArtGenerationAgent(openai_api_key=api_key)
        assert agent is not None
    
    def test_prompt_generation(self, api_key):
        """Test art prompt generation."""
        from agents import ArtGenerationAgent
        
        agent = ArtGenerationAgent(openai_api_key=api_key)
        
        metadata = {
            "name": "Test #1",
            "attributes": [
                {"trait_type": "Faction", "value": "Logic Lords"},
                {"trait_type": "Tier", "value": "Gold"},
                {"trait_type": "Category", "value": "Logic"}
            ]
        }
        
        prompt = agent.generate_prompt(metadata)
        assert isinstance(prompt, str)
        assert "keycard" in prompt.lower()
        assert "Logic Lords" in prompt or "logic" in prompt.lower()


class TestOrchestratorAgent:
    """Test NFTOrchestratorAgent."""
    
    def test_agent_initialization(self, api_key):
        """Test orchestrator can be initialized."""
        from agents import NFTOrchestratorAgent
        
        orchestrator = NFTOrchestratorAgent(openai_api_key=api_key)
        assert orchestrator is not None
        assert orchestrator.puzzle_agent is not None
        assert orchestrator.testing_agent is not None
        assert orchestrator.metadata_agent is not None
    
    def test_pipeline_execution(self, api_key):
        """Test complete pipeline execution."""
        from agents import NFTOrchestratorAgent
        
        orchestrator = NFTOrchestratorAgent(model="gpt-3.5-turbo", openai_api_key=api_key)
        
        # Run small pipeline
        result = orchestrator.run_pipeline(
            puzzle_count=3,
            categories=["logic"],
            generate_art=False
        )
        
        assert "puzzles" in result
        assert "testing" in result
        assert "metadata" in result
        assert "summary" in result
        
        summary = result["summary"]
        assert summary["puzzles_generated"] > 0
        assert summary["metadata_generated"] > 0



