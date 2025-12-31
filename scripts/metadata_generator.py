#!/usr/bin/env python3
"""
Metadata Generator
Generates NFT metadata JSON for puzzle-based NFTs with traits, lore, and attributes.
"""

import json
import random
import os
from pathlib import Path
from typing import Dict, List, Optional
import click
import yaml
from dotenv import load_dotenv

load_dotenv()


class NFTMetadataGenerator:
    """
    Generate ERC-721 compliant metadata for puzzle-based NFTs.
    
    This class creates NFT metadata with traits, lore, and attributes
    based on puzzle data and difficulty scores.
    """
    
    def __init__(
        self,
        collection_name: str = "CyberKeycards",
        base_uri: str = "https://yourproject.com/nft",
        config_path: str = "config/traits_config.yaml"
    ):
        """
        Initialize metadata generator.
        
        Args:
            collection_name: Name of the NFT collection
            base_uri: Base URI for external links and images
            config_path: Path to traits configuration YAML file
        
        Raises:
            FileNotFoundError: If config file doesn't exist
            yaml.YAMLError: If config file is invalid
        """
        self.collection_name = collection_name
        self.base_uri = base_uri.rstrip("/")
        self.config_path = Path(config_path)
        
        # Load trait config
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                self.config = yaml.safe_load(f) or {}
        except FileNotFoundError:
            raise FileNotFoundError(f"Config file not found: {config_path}")
        except yaml.YAMLError as e:
            raise yaml.YAMLError(f"Error parsing config: {e}") from e
    
    def generate_metadata(
        self,
        token_id: int,
        puzzle: Dict,
        difficulty_score: Optional[float] = None
    ) -> Dict:
        """
        Generate ERC-721 compliant metadata for a single NFT.
        
        Args:
            token_id: Unique token ID for the NFT
            puzzle: Puzzle dictionary with category, difficulty, etc.
            difficulty_score: Optional AI-calculated difficulty score (0-10)
        
        Returns:
            ERC-721 compliant metadata dictionary
        
        Raises:
            ValueError: If required puzzle fields are missing
        """
        # Determine tier based on difficulty score
        tier = self._determine_tier(difficulty_score or puzzle.get("difficulty", 3))
        
        # Select faction based on puzzle category
        faction = self._select_faction(puzzle.get("category", "logic"))
        
        # Select perk based on tier
        perk = self._select_perk(tier)
        
        # Generate lore
        lore = self._generate_lore(faction, tier, puzzle)
        
        # Build attributes
        attributes = [
            {
                "trait_type": "Faction",
                "value": faction["name"]
            },
            {
                "trait_type": "Tier",
                "value": tier["name"]
            },
            {
                "trait_type": "Category",
                "value": puzzle.get("category", "unknown").title()
            },
            {
                "trait_type": "Difficulty",
                "value": puzzle.get("difficulty", 0),
                "display_type": "number"
            },
            {
                "trait_type": "Perk",
                "value": perk["name"]
            }
        ]
        
        # Add difficulty score if available
        if difficulty_score is not None:
            attributes.append({
                "trait_type": "AI Difficulty Score",
                "value": round(difficulty_score, 2),
                "display_type": "number"
            })
        
        # Build metadata
        metadata = {
            "name": f"{self.collection_name} #{token_id:04d}",
            "description": lore,
            "image": f"{self.base_uri}/images/{token_id:04d}.png",
            "external_url": f"{self.base_uri}/{token_id}",
            "attributes": attributes,
            "properties": {
                "puzzle_id": puzzle.get("id", ""),
                "puzzle_category": puzzle.get("category", ""),
                "puzzle_difficulty": puzzle.get("difficulty", 0),
                "faction": faction["name"],
                "tier": tier["name"],
                "perk": perk["name"]
            }
        }
        
        return metadata
    
    def _determine_tier(self, difficulty_score: float) -> Dict:
        """Determine tier based on difficulty score."""
        tiers = self.config.get("tiers", [])
        
        # Map difficulty score (0-10) to tier
        if difficulty_score >= 9:
            tier_name = "Diamond"
        elif difficulty_score >= 7:
            tier_name = "Platinum"
        elif difficulty_score >= 5:
            tier_name = "Gold"
        elif difficulty_score >= 3:
            tier_name = "Silver"
        else:
            tier_name = "Bronze"
        
        # Find tier in config
        for tier in tiers:
            if tier["name"] == tier_name:
                return tier
        
        # Default to first tier if not found
        return tiers[0] if tiers else {"name": "Bronze", "rarity": "common"}
    
    def _select_faction(self, category: str) -> Dict:
        """Select faction based on puzzle category."""
        factions = self.config.get("factions", [])
        
        # Map category to faction
        category_to_faction = {
            "logic": "Logic Lords",
            "math": "Math Consortium",
            "cipher": "Cipher Guild",
            "pattern": "Pattern Seekers",
            "riddle": "Riddle Masters"
        }
        
        faction_name = category_to_faction.get(category, "Oracle Temple")
        
        # Find faction in config
        for faction in factions:
            if faction["name"] == faction_name:
                return faction
        
        # Default to first faction
        return factions[0] if factions else {"name": "Oracle Temple", "rarity": "common"}
    
    def _select_perk(self, tier: Dict) -> Dict:
        """Select perk based on tier."""
        perks = self.config.get("perks", [])
        tier_name = tier.get("name", "Bronze")
        
        # Map tier to perk
        tier_to_perk = {
            "Bronze": "+1 Hint",
            "Silver": "+2 Hints",
            "Gold": "+3 Hints, Skip 1 Puzzle",
            "Platinum": "+5 Hints, Skip 2 Puzzles",
            "Diamond": "Unlimited Hints, Skip 3 Puzzles"
        }
        
        perk_name = tier_to_perk.get(tier_name, "+1 Hint")
        
        # Find perk in config
        for perk in perks:
            if perk["name"] == perk_name:
                return perk
        
        # Default
        return perks[0] if perks else {"name": "+1 Hint", "rarity": "common"}
    
    def _generate_lore(self, faction: Dict, tier: Dict, puzzle: Dict) -> str:
        """Generate lore description."""
        templates = self.config.get("lore_templates", [])
        
        if templates:
            template = random.choice(templates)
            lore = template.format(
                faction=faction["name"],
                tier=tier["name"],
                difficulty=puzzle.get("difficulty", 0)
            )
        else:
            # Default lore
            lore = (
                f"This {tier['name']} tier keycard belongs to the {faction['name']} faction. "
                f"It contains a {puzzle.get('category', 'unknown')} puzzle of difficulty {puzzle.get('difficulty', 0)}."
            )
        
        return lore
    
    def generate_batch(
        self,
        puzzles: List[Dict],
        difficulty_scores: Optional[Dict[str, float]] = None,
        start_token_id: int = 1
    ) -> List[Dict]:
        """Generate metadata for a batch of puzzles."""
        metadata_list = []
        
        for i, puzzle in enumerate(puzzles):
            token_id = start_token_id + i
            puzzle_id = puzzle.get("id", f"puzzle_{i+1}")
            
            difficulty_score = None
            if difficulty_scores and puzzle_id in difficulty_scores:
                difficulty_score = difficulty_scores[puzzle_id]
            
            metadata = self.generate_metadata(token_id, puzzle, difficulty_score)
            metadata_list.append(metadata)
        
        return metadata_list
    
    def save_metadata(
        self,
        metadata: Dict,
        token_id: int,
        output_dir: str = "./data/metadata"
    ) -> Path:
        """
        Save metadata to JSON file.
        
        Args:
            metadata: Metadata dictionary to save
            token_id: Token ID for filename
            output_dir: Output directory path
        
        Returns:
            Path to saved file
        
        Raises:
            OSError: If file cannot be written
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        filepath = output_path / f"{token_id}.json"
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
            return filepath
        except OSError as e:
            raise OSError(f"Failed to save metadata to {filepath}: {e}") from e


@click.command()
@click.option("--puzzles", type=click.Path(exists=True), required=True, help="Puzzles JSON file")
@click.option("--difficulty-scores", type=click.Path(exists=True), default=None, help="Difficulty scores JSON file")
@click.option("--output-dir", "-o", default="./data/metadata", help="Output directory")
@click.option("--start-id", default=1, type=int, help="Starting token ID")
@click.option("--collection", default=None, help="Collection name")
@click.option("--base-uri", default=None, help="Base URI")
def main(puzzles, difficulty_scores, output_dir, start_id, collection, base_uri):
    """Generate NFT metadata from puzzles."""
    # Load puzzles
    with open(puzzles, "r") as f:
        puzzle_list = json.load(f)
    
    if not puzzle_list:
        click.echo("No puzzles found", err=True)
        return
    
    # Load difficulty scores if provided
    scores_dict = None
    if difficulty_scores:
        with open(difficulty_scores, "r") as f:
            scores_data = json.load(f)
            # Extract scores from results
            if "results" in scores_data:
                scores_dict = {
                    r.get("puzzle_id"): r.get("difficulty_score")
                    for r in scores_data["results"]
                    if r.get("status") == "success"
                }
            else:
                scores_dict = scores_data
    
    # Initialize generator
    collection_name = collection or os.getenv("COLLECTION_NAME", "CyberKeycards")
    base_uri_val = base_uri or os.getenv("BASE_URI", "https://yourproject.com/nft")
    
    generator = NFTMetadataGenerator(collection_name, base_uri_val)
    
    # Generate metadata
    click.echo(f"Generating metadata for {len(puzzle_list)} puzzles...")
    metadata_list = generator.generate_batch(
        puzzle_list,
        difficulty_scores=scores_dict,
        start_token_id=start_id
    )
    
    # Save individual files
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    for metadata in metadata_list:
        token_id = int(metadata["name"].split("#")[1])
        generator.save_metadata(metadata, token_id, str(output_path))
    
    # Save batch file
    batch_file = output_path / "batch_metadata.json"
    with open(batch_file, "w") as f:
        json.dump(metadata_list, f, indent=2)
    
    click.echo(f"✓ Generated {len(metadata_list)} metadata files")
    click.echo(f"✓ Saved to {output_path}")
    click.echo(f"✓ Batch file: {batch_file}")
    
    # Show sample
    if metadata_list:
        sample = metadata_list[0]
        click.echo(f"\nSample metadata:")
        click.echo(f"  Name: {sample['name']}")
        click.echo(f"  Faction: {sample['attributes'][0]['value']}")
        click.echo(f"  Tier: {sample['attributes'][1]['value']}")


if __name__ == "__main__":
    main()
