#!/usr/bin/env python3
"""
Art Pipeline (Optional)
Batch-render consistent keycard visuals from trait metadata.
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional
import click
from dotenv import load_dotenv

load_dotenv()


class ArtPipeline:
    """Generate art for puzzle-based NFTs."""
    
    def __init__(
        self,
        model: str = "stabilityai/stable-diffusion-xl-base-1.0",
        output_dir: str = "./data/art"
    ):
        self.model = model
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_prompt(self, metadata: Dict) -> str:
        """Generate art prompt from metadata."""
        # Extract traits
        attributes = {attr["trait_type"]: attr["value"] for attr in metadata.get("attributes", [])}
        
        faction = attributes.get("Faction", "Oracle Temple")
        tier = attributes.get("Tier", "Bronze")
        category = attributes.get("Category", "Logic")
        
        # Build prompt template
        prompt = (
            f"metallic cyberpunk keycard, engraved with {faction} symbols, "
            f"embossed {tier} color palette, {category} puzzle theme, "
            f"futuristic design, high detail, 4k quality, "
            f"neon accents, holographic elements"
        )
        
        return prompt
    
    def generate_art(
        self,
        metadata: Dict,
        token_id: int,
        use_local: bool = False
    ) -> Optional[Path]:
        """Generate art for a single NFT."""
        prompt = self.generate_prompt(metadata)
        
        if use_local:
            # Use local model (requires diffusers/transformers)
            return self._generate_local(prompt, token_id)
        else:
            # Use API (Stability AI, OpenAI DALL-E, etc.)
            click.echo(f"  Using API generation (not implemented in this version)")
            click.echo(f"  Prompt: {prompt[:100]}...")
            return None
    
    def _generate_local(self, prompt: str, token_id: int) -> Optional[Path]:
        """Generate art using local model."""
        try:
            from diffusers import StableDiffusionXLPipeline
            import torch
            
            # Load model (first time only)
            if not hasattr(self, '_pipeline'):
                click.echo("Loading Stable Diffusion XL model (this may take a while)...")
                self._pipeline = StableDiffusionXLPipeline.from_pretrained(
                    self.model,
                    torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32
                )
                if torch.cuda.is_available():
                    self._pipeline = self._pipeline.to("cuda")
            
            # Generate image
            image = self._pipeline(prompt, num_inference_steps=30).images[0]
            
            # Save
            output_file = self.output_dir / f"{token_id:04d}.png"
            image.save(output_file)
            
            return output_file
        
        except ImportError:
            click.echo("Error: diffusers not installed. Install with: pip install diffusers", err=True)
            return None
        except Exception as e:
            click.echo(f"Error generating art: {e}", err=True)
            return None
    
    def generate_batch(
        self,
        metadata_list: List[Dict],
        use_local: bool = False
    ) -> List[Dict]:
        """Generate art for a batch of NFTs."""
        results = []
        
        click.echo(f"Generating art for {len(metadata_list)} NFTs...")
        
        for i, metadata in enumerate(metadata_list, 1):
            token_id = int(metadata["name"].split("#")[1])
            
            click.echo(f"  [{i}/{len(metadata_list)}] Token #{token_id:04d}...")
            
            art_path = self.generate_art(metadata, token_id, use_local)
            
            if art_path:
                results.append({
                    "token_id": token_id,
                    "art_path": str(art_path),
                    "status": "success"
                })
            else:
                results.append({
                    "token_id": token_id,
                    "status": "skipped"
                })
        
        return results


@click.command()
@click.option("--metadata-file", type=click.Path(exists=True), required=True, help="Metadata JSON file")
@click.option("--output-dir", "-o", default="./data/art", help="Output directory")
@click.option("--use-local", is_flag=True, help="Use local model (requires GPU)")
@click.option("--model", default="stabilityai/stable-diffusion-xl-base-1.0", help="Model to use")
def main(metadata_file, output_dir, use_local, model):
    """Generate art for puzzle-based NFTs."""
    # Load metadata
    with open(metadata_file, "r") as f:
        metadata_list = json.load(f)
    
    if not metadata_list:
        click.echo("No metadata found", err=True)
        return
    
    # Initialize pipeline
    pipeline = ArtPipeline(model=model, output_dir=output_dir)
    
    # Generate art
    results = pipeline.generate_batch(metadata_list, use_local=use_local)
    
    # Save results
    results_file = Path(output_dir) / "art_generation_results.json"
    with open(results_file, "w") as f:
        json.dump(results, f, indent=2)
    
    successful = sum(1 for r in results if r.get("status") == "success")
    click.echo(f"\n✓ Generated {successful}/{len(results)} art files")
    click.echo(f"✓ Results saved to {results_file}")
    
    if not use_local:
        click.echo("\nNote: API generation not implemented. Use --use-local for local generation.")


if __name__ == "__main__":
    main()

