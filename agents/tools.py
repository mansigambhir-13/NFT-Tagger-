"""
Tools for Strands Agents
Shared tools and utilities for agent operations.
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Optional
import yaml

# Add scripts directory to path
scripts_dir = Path(__file__).parent.parent / "scripts"
sys.path.insert(0, str(scripts_dir))

try:
    from puzzle_generator import PuzzleGenerator, Puzzle
    from puzzle_tester import PuzzleTester
    from metadata_generator import NFTMetadataGenerator
    from art_pipeline import ArtPipeline
except ImportError as e:
    # Fallback: import from scripts module
    import importlib.util
    spec = importlib.util.spec_from_file_location("puzzle_generator", scripts_dir / "puzzle_generator.py")
    puzzle_gen_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(puzzle_gen_module)
    PuzzleGenerator = puzzle_gen_module.PuzzleGenerator
    Puzzle = puzzle_gen_module.Puzzle
    
    spec = importlib.util.spec_from_file_location("puzzle_tester", scripts_dir / "puzzle_tester.py")
    puzzle_test_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(puzzle_test_module)
    PuzzleTester = puzzle_test_module.PuzzleTester
    
    spec = importlib.util.spec_from_file_location("metadata_generator", scripts_dir / "metadata_generator.py")
    metadata_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(metadata_module)
    NFTMetadataGenerator = metadata_module.NFTMetadataGenerator
    
    spec = importlib.util.spec_from_file_location("art_pipeline", scripts_dir / "art_pipeline.py")
    art_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(art_module)
    ArtPipeline = art_module.ArtPipeline


class PuzzleGenerationTools:
    """
    Tools for puzzle generation.
    
    Provides puzzle generation functionality for agents.
    """
    
    def __init__(self) -> None:
        """
        Initialize puzzle generation tools.
        
        Raises:
            ImportError: If puzzle generator cannot be imported
        """
        try:
            self.generator = PuzzleGenerator()
        except Exception as e:
            raise ImportError(f"Failed to initialize PuzzleGenerator: {e}") from e
    
    def generate_single_puzzle(
        self,
        category: str,
        difficulty: int,
        seed: Optional[int] = None
    ) -> Dict[str, any]:
        """
        Generate a single puzzle.
        
        Args:
            category: Puzzle category (logic, math, cipher, pattern, riddle)
            difficulty: Difficulty level 1-5
            seed: Optional random seed for reproducibility
        
        Returns:
            Dictionary with puzzle data including id, category, difficulty,
            puzzle_text, solution, and hint
        
        Raises:
            ValueError: If category or difficulty is invalid
        """
        try:
            puzzle = self.generator.generate_puzzle(category, difficulty, seed)
            result = puzzle.to_dict()
            result["id"] = f"puzzle_{hash(str(result)) % 100000:05d}"
            return result
        except Exception as e:
            raise ValueError(f"Failed to generate puzzle: {e}") from e
    
    def generate_batch_puzzles(
        self,
        count: int,
        categories: Optional[List[str]] = None,
        difficulty_distribution: Optional[Dict[int, float]] = None,
        output_file: Optional[str] = None
    ) -> Dict:
        """Generate a batch of puzzles.
        
        Args:
            count: Number of puzzles to generate
            categories: List of categories (default: all)
            difficulty_distribution: Dict mapping difficulty to probability
            output_file: Optional output JSON file path
        
        Returns:
            Dictionary with generated puzzles and summary
        """
        import random
        
        if categories is None:
            categories = ["logic", "math", "cipher", "pattern", "riddle"]
        
        if difficulty_distribution is None:
            difficulty_distribution = {1: 0.2, 2: 0.2, 3: 0.2, 4: 0.2, 5: 0.2}
        
        puzzles = []
        for i in range(count):
            category = random.choice(categories)
            
            # Select difficulty based on distribution
            rand = random.random()
            cumulative = 0
            difficulty = 1
            for diff, prob in sorted(difficulty_distribution.items()):
                cumulative += prob
                if rand <= cumulative:
                    difficulty = diff
                    break
            
            puzzle = self.generator.generate_puzzle(category, difficulty)
            puzzle_dict = puzzle.to_dict()
            puzzle_dict["id"] = f"puzzle_{i+1:05d}"
            puzzles.append(puzzle_dict)
        
        result = {
            "puzzles": puzzles,
            "count": len(puzzles),
            "categories": {cat: sum(1 for p in puzzles if p["category"] == cat) 
                         for cat in categories},
            "difficulties": {str(diff): sum(1 for p in puzzles if p["difficulty"] == diff) 
                            for diff in range(1, 6)}
        }
        
        if output_file:
            output_path = Path(output_file)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, "w") as f:
                json.dump(puzzles, f, indent=2)
            result["output_file"] = str(output_path)
        
        return result


class PuzzleTestingTools:
    """
    Tools for puzzle difficulty testing.
    
    Provides AI-based puzzle testing functionality for agents.
    """
    
    def __init__(self, model: str = "gpt-4", provider: str = "openai") -> None:
        """
        Initialize puzzle testing tools.
        
        Args:
            model: Model name (gpt-4, gpt-3.5-turbo, claude-3-opus, etc.)
            provider: API provider (openai, anthropic)
        
        Raises:
            ImportError: If puzzle tester cannot be initialized
            ValueError: If API keys are missing
        """
        try:
            self.tester = PuzzleTester(model=model, provider=provider)
        except Exception as e:
            raise ImportError(f"Failed to initialize PuzzleTester: {e}") from e
    
    def test_single_puzzle(self, puzzle: Dict) -> Dict:
        """Test a single puzzle with AI.
        
        Args:
            puzzle: Puzzle dictionary
        
        Returns:
            Test result with difficulty score
        """
        return self.tester.test_puzzle(puzzle)
    
    def test_batch_puzzles(
        self,
        puzzles: List[Dict],
        output_file: Optional[str] = None
    ) -> Dict:
        """Test a batch of puzzles.
        
        Args:
            puzzles: List of puzzle dictionaries
            output_file: Optional output JSON file path
        
        Returns:
            Test results with statistics
        """
        results = []
        for puzzle in puzzles:
            result = self.tester.test_puzzle(puzzle)
            results.append(result)
        
        # Calculate statistics
        successful = [r for r in results if r.get("status") == "success"]
        if successful:
            avg_score = sum(r.get("difficulty_score", 0) for r in successful) / len(successful)
            avg_time = sum(r.get("solve_time_seconds", 0) for r in successful) / len(successful)
            accuracy = sum(1 for r in successful if r.get("is_correct")) / len(successful)
        else:
            avg_score = 0
            avg_time = 0
            accuracy = 0
        
        result_data = {
            "results": results,
            "statistics": {
                "total": len(puzzles),
                "successful": len(successful),
                "failed": len(puzzles) - len(successful),
                "average_difficulty_score": round(avg_score, 2),
                "average_solve_time": round(avg_time, 2),
                "accuracy": round(accuracy * 100, 1)
            }
        }
        
        if output_file:
            output_path = Path(output_file)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, "w") as f:
                json.dump(result_data, f, indent=2)
            result_data["output_file"] = str(output_path)
        
        return result_data


class MetadataGenerationTools:
    """
    Tools for NFT metadata generation.
    
    Provides ERC-721 compliant metadata generation for agents.
    """
    
    def __init__(
        self,
        collection_name: str = "CyberKeycards",
        base_uri: str = "https://yourproject.com/nft"
    ) -> None:
        """
        Initialize metadata generation tools.
        
        Args:
            collection_name: Name of the NFT collection
            base_uri: Base URI for external links and images
        
        Raises:
            ImportError: If metadata generator cannot be initialized
        """
        try:
            self.generator = NFTMetadataGenerator(collection_name, base_uri)
        except Exception as e:
            raise ImportError(f"Failed to initialize NFTMetadataGenerator: {e}") from e
    
    def generate_metadata(
        self,
        token_id: int,
        puzzle: Dict,
        difficulty_score: Optional[float] = None
    ) -> Dict:
        """Generate metadata for a single NFT.
        
        Args:
            token_id: NFT token ID
            puzzle: Puzzle dictionary
            difficulty_score: Optional AI difficulty score
        
        Returns:
            ERC-721 compliant metadata
        """
        return self.generator.generate_metadata(token_id, puzzle, difficulty_score)
    
    def generate_batch_metadata(
        self,
        puzzles: List[Dict],
        difficulty_scores: Optional[Dict[str, float]] = None,
        start_token_id: int = 1,
        output_dir: Optional[str] = None
    ) -> Dict:
        """Generate metadata for a batch of NFTs.
        
        Args:
            puzzles: List of puzzle dictionaries
            difficulty_scores: Optional dict mapping puzzle_id to difficulty score
            start_token_id: Starting token ID
            output_dir: Optional output directory
        
        Returns:
            Dictionary with metadata list and summary
        """
        metadata_list = []
        
        for i, puzzle in enumerate(puzzles):
            token_id = start_token_id + i
            puzzle_id = puzzle.get("id", f"puzzle_{i+1}")
            
            difficulty_score = None
            if difficulty_scores and puzzle_id in difficulty_scores:
                difficulty_score = difficulty_scores[puzzle_id]
            
            metadata = self.generator.generate_metadata(token_id, puzzle, difficulty_score)
            metadata_list.append(metadata)
        
        result = {
            "metadata": metadata_list,
            "count": len(metadata_list),
            "start_token_id": start_token_id,
            "end_token_id": start_token_id + len(metadata_list) - 1
        }
        
        if output_dir:
            output_path = Path(output_dir)
            output_path.mkdir(parents=True, exist_ok=True)
            
            # Save individual files
            for metadata in metadata_list:
                token_id = int(metadata["name"].split("#")[1])
                self.generator.save_metadata(metadata, token_id, str(output_path))
            
            # Save batch file
            batch_file = output_path / "batch_metadata.json"
            with open(batch_file, "w") as f:
                json.dump(metadata_list, f, indent=2)
            
            result["output_dir"] = str(output_path)
            result["batch_file"] = str(batch_file)
        
        return result


class ArtGenerationTools:
    """
    Tools for art generation (optional).
    
    Provides AI art generation functionality for agents.
    """
    
    def __init__(
        self,
        model: str = "stabilityai/stable-diffusion-xl-base-1.0",
        output_dir: str = "./data/art"
    ) -> None:
        """
        Initialize art generation tools.
        
        Args:
            model: Model name for art generation
            output_dir: Output directory for generated art
        
        Raises:
            ImportError: If art pipeline cannot be initialized
        """
        try:
            self.pipeline = ArtPipeline(model=model, output_dir=output_dir)
        except Exception as e:
            raise ImportError(f"Failed to initialize ArtPipeline: {e}") from e
    
    def generate_art_prompt(self, metadata: Dict) -> str:
        """Generate art prompt from metadata.
        
        Args:
            metadata: NFT metadata dictionary
        
        Returns:
            Art generation prompt
        """
        return self.pipeline.generate_prompt(metadata)
    
    def generate_single_art(
        self,
        metadata: Dict,
        token_id: int,
        use_local: bool = False
    ) -> Dict:
        """Generate art for a single NFT.
        
        Args:
            metadata: NFT metadata dictionary
            token_id: Token ID
            use_local: Use local model (requires GPU)
        
        Returns:
            Dictionary with art generation result
        """
        art_path = self.pipeline.generate_art(metadata, token_id, use_local)
        
        if art_path:
            return {
                "token_id": token_id,
                "art_path": str(art_path),
                "status": "success"
            }
        else:
            return {
                "token_id": token_id,
                "status": "skipped"
            }
    
    def generate_batch_art(
        self,
        metadata_list: List[Dict],
        use_local: bool = False
    ) -> Dict:
        """Generate art for a batch of NFTs.
        
        Args:
            metadata_list: List of metadata dictionaries
            use_local: Use local model (requires GPU)
        
        Returns:
            Dictionary with art generation results
        """
        results = self.pipeline.generate_batch(metadata_list, use_local)
        
        successful = sum(1 for r in results if r.get("status") == "success")
        
        return {
            "results": results,
            "total": len(metadata_list),
            "successful": successful,
            "failed": len(metadata_list) - successful
        }

