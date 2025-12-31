#!/usr/bin/env python3
"""
Prompt Matrix Generator
Generates unique prompt combinations from trait definitions.
"""

import itertools
import json
import random
import yaml
from pathlib import Path
from typing import Dict, List, Optional
import click


class PromptMatrixGenerator:
    """Generate NFT prompts from trait combinations."""
    
    def __init__(self, traits_config: Dict, prompt_template: str, negative_prompt: Optional[str] = None):
        self.traits = traits_config.get("traits", {})
        self.prompt_template = prompt_template
        self.negative_prompt = negative_prompt or ""
        self.trait_counts = {}
    
    def generate_prompts(
        self, 
        num_prompts: int = 100, 
        seed: Optional[int] = 42,
        allow_duplicates: bool = False
    ) -> List[Dict]:
        """Generate unique prompt combinations."""
        if seed is not None:
            random.seed(seed)
        
        prompts = []
        
        # Generate all possible combinations
        trait_keys = [k for k in self.traits.keys() if k != "quality_tags"]
        trait_values = [self.traits[k] for k in trait_keys]
        
        all_combos = list(itertools.product(*trait_values))
        total_possible = len(all_combos)
        
        import logging
        logger = logging.getLogger(__name__)
        logger.debug(f"Total possible combinations: {total_possible}")
        
        # Randomly sample if we have too many
        if len(all_combos) > num_prompts:
            if allow_duplicates:
                selected = [random.choice(all_combos) for _ in range(num_prompts)]
            else:
                selected = random.sample(all_combos, num_prompts)
        else:
            selected = all_combos
            if num_prompts > len(all_combos):
                logger.warning(
                    f"Only {len(all_combos)} unique combinations available, "
                    f"requested {num_prompts}"
                )
        
        # Generate quality tags (can be combined)
        quality_tags = self.traits.get("quality_tags", [])
        
        for i, combo in enumerate(selected):
            prompt_parts = {}
            traits_dict = {}
            
            # Map combo to trait names
            for (category, value) in zip(trait_keys, combo):
                prompt_parts[category] = value
                traits_dict[category] = value
            
            # Add random quality tags (1-2 tags)
            num_quality = random.randint(1, min(2, len(quality_tags)))
            selected_quality = random.sample(quality_tags, num_quality)
            prompt_parts["quality_tags"] = ", ".join(selected_quality)
            traits_dict["quality_tags"] = selected_quality
            
            # Construct full prompt
            try:
                full_prompt = self.prompt_template.format(**prompt_parts)
            except KeyError as e:
                import logging
                logging.getLogger(__name__).warning(f"Missing key in template: {e}")
                full_prompt = " ".join([str(v) for v in combo.values()])
            
            prompts.append({
                "id": i + 1,
                "prompt": full_prompt,
                "negative_prompt": self.negative_prompt,
                "traits": traits_dict,
                "seed": random.randint(0, 2**32 - 1)
            })
        
        return prompts
    
    def save_prompts(self, prompts: List[Dict], filename: str) -> None:
        """
        Save prompts to JSON file.
        
        Args:
            prompts: List of prompt dictionaries
            filename: Output file path
        
        Raises:
            OSError: If file cannot be written
        """
        output_path = Path(filename)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(prompts, f, indent=2, ensure_ascii=False)
        except OSError as e:
            raise OSError(f"Failed to save prompts to {filename}: {e}") from e


@click.command()
@click.option("--count", "-n", default=100, help="Number of prompts to generate")
@click.option("--seed", "-s", default=42, help="Random seed for reproducibility")
@click.option("--config", "-c", default="config/traits.yaml", help="Traits config file")
@click.option("--output", "-o", default="data/prompts/prompt_batch.json", help="Output JSON file")
@click.option("--allow-duplicates", is_flag=True, help="Allow duplicate combinations")
def main(count, seed, config, output, allow_duplicates):
    """Generate NFT prompts from trait matrix."""
    # Load config
    config_path = Path(config)
    if not config_path.exists():
        click.echo(f"Error: Config file not found: {config}", err=True)
        return
    
    with open(config_path, "r") as f:
        config_data = yaml.safe_load(f)
    
    # Initialize generator
    generator = PromptMatrixGenerator(
        traits_config=config_data,
        prompt_template=config_data.get("prompt_template", ""),
        negative_prompt=config_data.get("negative_prompt", "")
    )
    
    # Generate prompts
    click.echo(f"Generating {count} prompts...")
    prompts = generator.generate_prompts(
        num_prompts=count,
        seed=seed,
        allow_duplicates=allow_duplicates
    )
    
    # Save
    generator.save_prompts(prompts, output)
    
    # Show sample
    click.echo("\nSample prompt:")
    click.echo(f"  ID: {prompts[0]['id']}")
    click.echo(f"  Prompt: {prompts[0]['prompt'][:100]}...")
    click.echo(f"  Traits: {list(prompts[0]['traits'].keys())}")


if __name__ == "__main__":
    main()

