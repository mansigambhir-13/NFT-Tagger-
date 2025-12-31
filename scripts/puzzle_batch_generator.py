#!/usr/bin/env python3
"""
Puzzle Batch Generator
Mass generate puzzles for testing and production.
"""

import json
import random
import sys
from pathlib import Path
from typing import List, Dict, Optional
import click
import yaml
from dotenv import load_dotenv

# Add scripts directory to path for imports
scripts_dir = Path(__file__).parent
sys.path.insert(0, str(scripts_dir))

from puzzle_generator import PuzzleGenerator

load_dotenv()


@click.command()
@click.option("--count", "-n", default=1000, type=int, help="Total number of puzzles to generate")
@click.option("--output-dir", "-o", default="./data/puzzles", help="Output directory")
@click.option("--categories", default=None, help="Comma-separated categories (default: all)")
@click.option("--difficulty-dist", default=None, help="Difficulty distribution (e.g., '1:10,2:20,3:40,4:20,5:10')")
@click.option("--seed", "-s", type=int, default=42, help="Random seed")
@click.option("--batch-size", default=100, type=int, help="Puzzles per file")
def main(
    count: int,
    output_dir: str,
    categories: Optional[str],
    difficulty_dist: Optional[str],
    seed: int,
    batch_size: int
) -> None:
    """
    Mass generate puzzles for testing and production.
    
    Args:
        count: Total number of puzzles to generate
        output_dir: Output directory for puzzle files
        categories: Comma-separated list of categories (default: all)
        difficulty_dist: Difficulty distribution string
        seed: Random seed for reproducibility
        batch_size: Number of puzzles per output file
    
    Raises:
        ValueError: If difficulty distribution is invalid
        OSError: If files cannot be written
    """
    random.seed(seed)
    
    # Load config
    config_path = Path("config/puzzle_config.yaml")
    try:
        if config_path.exists():
            with open(config_path, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f) or {}
        else:
            config = {}
    except Exception as e:
        click.echo(f"Warning: Could not load config: {e}", err=True)
        config = {}
    
    # Determine categories
    if categories:
        category_list = [c.strip() for c in categories.split(",")]
    else:
        category_list = ["logic", "math", "cipher", "pattern", "riddle"]
    
    # Determine difficulty distribution
    if difficulty_dist:
        # Parse distribution string like "1:10,2:20,3:40,4:20,5:10"
        try:
            dist_parts = difficulty_dist.split(",")
            difficulty_weights: Dict[int, int] = {}
            for part in dist_parts:
                diff_str, weight_str = part.split(":")
                difficulty_weights[int(diff_str)] = int(weight_str)
            
            # Normalize to probabilities
            total_weight = sum(difficulty_weights.values())
            if total_weight == 0:
                raise ValueError("Difficulty weights cannot sum to zero")
            difficulty_probs = {k: v/total_weight for k, v in difficulty_weights.items()}
        except (ValueError, KeyError) as e:
            raise ValueError(f"Invalid difficulty distribution format: {e}") from e
    else:
        # Default: uniform distribution
        difficulty_probs = {1: 0.2, 2: 0.2, 3: 0.2, 4: 0.2, 5: 0.2}
    
    click.echo(f"Generating {count} puzzles...")
    click.echo(f"Categories: {', '.join(category_list)}")
    click.echo(f"Difficulty distribution: {difficulty_probs}")
    
    # Initialize generator
    generator = PuzzleGenerator()
    
    # Generate puzzles
    all_puzzles = []
    puzzle_id = 1
    
    for _ in range(count):
        # Select category
        category = random.choice(category_list)
        
        # Select difficulty based on distribution
        rand = random.random()
        cumulative = 0
        difficulty = 1
        for diff, prob in sorted(difficulty_probs.items()):
            cumulative += prob
            if rand <= cumulative:
                difficulty = diff
                break
        
        # Generate puzzle
        puzzle = generator.generate_puzzle(category, difficulty, seed=None)
        puzzle_dict = puzzle.to_dict()
        puzzle_dict["id"] = f"puzzle_{puzzle_id:05d}"
        all_puzzles.append(puzzle_dict)
        puzzle_id += 1
    
    # Save in batches
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    num_batches = (len(all_puzzles) + batch_size - 1) // batch_size
    
    try:
        for batch_num in range(num_batches):
            start_idx = batch_num * batch_size
            end_idx = min(start_idx + batch_size, len(all_puzzles))
            batch = all_puzzles[start_idx:end_idx]
            
            batch_file = output_path / f"batch_{batch_num + 1:03d}.json"
            with open(batch_file, "w", encoding="utf-8") as f:
                json.dump(batch, f, indent=2, ensure_ascii=False)
            
            click.echo(f"  [OK] Saved batch {batch_num + 1}/{num_batches}: {len(batch)} puzzles → {batch_file}")
    except OSError as e:
        raise OSError(f"Failed to write batch files: {e}") from e
    
    # Generate summary
    summary = {
        "total_puzzles": count,
        "categories": {cat: sum(1 for p in all_puzzles if p["category"] == cat) 
                      for cat in category_list},
        "difficulties": {str(diff): sum(1 for p in all_puzzles if p["difficulty"] == diff) 
                            for diff in range(1, 6)},
        "files": [f"batch_{i+1:03d}.json" for i in range(num_batches)]
    }
    
    summary_file = output_path / "summary.json"
    try:
        with open(summary_file, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
    except OSError as e:
        click.echo(f"Warning: Could not save summary: {e}", err=True)
    
    click.echo(f"\n[OK] Generated {count} puzzles in {num_batches} batch files")
    click.echo(f"[OK] Summary saved to {summary_file}")
    
    # Show distribution
    click.echo(f"\nDistribution:")
    for cat, count_cat in summary["categories"].items():
        click.echo(f"  {cat}: {count_cat}")


if __name__ == "__main__":
    main()

