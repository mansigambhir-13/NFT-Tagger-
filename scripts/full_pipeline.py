#!/usr/bin/env python3
"""
Full Pipeline
End-to-end NFT generation pipeline.
"""

import json
import os
import time
from pathlib import Path
import click
from dotenv import load_dotenv

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from prompt_matrix import PromptMatrixGenerator
from batch_orchestrator import NFTBatchOrchestrator, create_jobs_from_prompts
from metadata_generator import NFTMetadataGenerator, IPFSUploader

load_dotenv()


@click.command()
@click.option("--count", "-n", default=100, type=int, help="Number of NFTs to generate")
@click.option("--collection", default=None, help="Collection name")
@click.option("--base-uri", default=None, help="Base URI")
@click.option("--config", default="config/traits.yaml", help="Traits config file")
@click.option("--lora-config", default="config/lora_config.yaml", help="LoRA config file")
@click.option("--model", default="flux1-dev-fp8", help="Model to use")
@click.option("--steps", default=25, type=int, help="Number of steps")
@click.option("--wait", is_flag=True, help="Wait for generation to complete")
@click.option("--upload", is_flag=True, help="Upload to IPFS")
@click.option("--qa", is_flag=True, help="Run QA filter")
def main(count, collection, base_uri, config, lora_config, model, steps, wait, upload, qa):
    """Run complete NFT generation pipeline."""
    import yaml
    
    click.echo("🎨 NFT Generation Pipeline")
    click.echo("="*50)
    
    # Load configs
    collection_name = collection or os.getenv("COLLECTION_NAME", "CyberWarriors")
    base_uri_val = base_uri or os.getenv("BASE_URI", "https://yourproject.com")
    
    # Step 1: Generate prompts
    click.echo("\n[1/6] Generating prompts...")
    with open(config, "r") as f:
        traits_config = yaml.safe_load(f)
    
    generator = PromptMatrixGenerator(
        traits_config=traits_config,
        prompt_template=traits_config.get("prompt_template", ""),
        negative_prompt=traits_config.get("negative_prompt", "")
    )
    
    prompts = generator.generate_prompts(num_prompts=count, seed=42)
    prompts_file = Path("data/prompts/prompt_batch.json")
    generator.save_prompts(prompts, str(prompts_file))
    click.echo(f"✓ Generated {len(prompts)} prompts")
    
    # Step 2: Load LoRA config
    click.echo("\n[2/6] Loading LoRA configuration...")
    lora_config_dict = {}
    if Path(lora_config).exists():
        with open(lora_config, "r") as f:
            lora_data = yaml.safe_load(f)
            default_loras = lora_data.get("default_loras", [])
            lora_config_dict = {
                lora["name"]: {
                    "weight_model": lora.get("weight_model", 0.8),
                    "weight_clip": lora.get("weight_clip", 0.8)
                }
                for lora in default_loras
            }
        click.echo(f"✓ Loaded {len(lora_config_dict)} LoRAs")
    else:
        click.echo("⚠ No LoRA config found, using defaults")
    
    # Step 3: Add jobs to queue
    click.echo("\n[3/6] Adding jobs to queue...")
    orchestrator = NFTBatchOrchestrator()
    
    jobs = create_jobs_from_prompts(
        prompts,
        lora_config=lora_config_dict,
        model=model,
        steps=steps
    )
    
    orchestrator.add_jobs(jobs)
    click.echo(f"✓ Added {len(jobs)} jobs to queue")
    
    # Step 4: Wait for generation (if requested)
    if wait:
        click.echo("\n[4/6] Waiting for generation to complete...")
        click.echo("(Start workers with: python scripts/comfy_worker.py)")
        
        last_stats = None
        while True:
            stats = orchestrator.get_stats()
            
            if stats != last_stats:
                click.echo(
                    f"  Queue: {stats['queue_length']} | "
                    f"Processing: {stats['processing']} | "
                    f"Completed: {stats['completed']}"
                )
                last_stats = stats
            
            if stats['queue_length'] == 0 and stats['processing'] == 0:
                if stats['completed'] > 0:
                    click.echo("✓ Generation complete!")
                    break
            
            time.sleep(5)
    else:
        click.echo("\n[4/6] Skipping wait (use --wait to monitor)")
        click.echo("  Start workers with: python scripts/comfy_worker.py")
    
    # Step 5: Generate metadata
    click.echo("\n[5/6] Generating metadata...")
    results = orchestrator.get_all_results()
    
    if not results:
        click.echo("⚠ No results found. Run workers first.", err=True)
        return
    
    metadata_gen = NFTMetadataGenerator(collection_name, base_uri_val)
    
    # Count traits for rarity
    all_results = list(results.values())
    all_metadata = []
    for result in all_results:
        if result.get("status") == "success":
            # This is simplified - you'd need to extract token_id and upload images
            # For now, we'll just prepare the structure
            all_metadata.append(result)
    
    if all_metadata:
        metadata_gen.count_traits(all_metadata)
        click.echo(f"✓ Processed {len(all_metadata)} results")
    
    # Step 6: Upload to IPFS (if requested)
    if upload:
        click.echo("\n[6/6] Uploading to IPFS...")
        click.echo("  (Run: python scripts/metadata_generator.py --upload)")
    else:
        click.echo("\n[6/6] Skipping IPFS upload (use --upload to enable)")
    
    # QA (if requested)
    if qa:
        click.echo("\n[QA] Running quality assurance...")
        click.echo("  (Run: python scripts/qa_filter.py)")
    
    # Summary
    click.echo("\n" + "="*50)
    click.echo("Pipeline Summary:")
    click.echo(f"  Prompts generated: {len(prompts)}")
    click.echo(f"  Jobs queued: {len(jobs)}")
    stats = orchestrator.get_stats()
    click.echo(f"  Completed: {stats['completed']}")
    click.echo(f"\nNext steps:")
    click.echo(f"  1. Start workers: python scripts/comfy_worker.py")
    if wait:
        click.echo(f"  2. Generate metadata: python scripts/metadata_generator.py")
        if upload:
            click.echo(f"  3. Upload to IPFS: python scripts/metadata_generator.py --upload")
        if qa:
            click.echo(f"  4. Run QA: python scripts/qa_filter.py")


if __name__ == "__main__":
    main()

