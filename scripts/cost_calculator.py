#!/usr/bin/env python3
"""
Cost Calculator
Estimate costs for NFT generation projects.
"""

import click
from typing import Dict


def estimate_costs(
    num_images: int,
    model_mode: str = "dev",
    cloud_provider: str = "vastai",
    gpu_type: str = "4090",
    include_storage: bool = True,
    include_training: bool = False,
    num_loras_to_train: int = 0
) -> Dict:
    """Estimate total costs for NFT generation."""
    
    # GPU hourly rates (USD)
    rates = {
        "vastai": {
            "4090": 0.40,
            "a100_40": 1.10,
            "a100_80": 1.50
        },
        "runpod": {
            "4090": 0.44,
            "a100_40": 1.29,
            "a100_80": 1.89
        },
        "lambda": {
            "4090": 0.50,
            "a100_40": 1.10,
            "a100_80": 1.89
        }
    }
    
    # Images per hour by mode and GPU
    throughput = {
        "dev": {
            "4090": 70,
            "a100_40": 90,
            "a100_80": 100
        },
        "schnell": {
            "4090": 350,
            "a100_40": 400,
            "a100_80": 450
        }
    }
    
    # Calculate generation cost
    hourly_rate = rates[cloud_provider][gpu_type]
    imgs_per_hour = throughput[model_mode][gpu_type]
    hours_needed = num_images / imgs_per_hour
    generation_cost = hours_needed * hourly_rate
    
    # Storage cost (2MB average per image, S3 pricing)
    storage_cost = 0
    if include_storage:
        storage_gb = (num_images * 2) / 1024  # MB to GB
        s3_cost = storage_gb * 0.023  # S3 Standard pricing
        ipfs_cost = max(0, storage_gb - 1) * 0.15  # Pinata (1GB free)
        storage_cost = s3_cost + ipfs_cost
    
    # Training cost
    training_cost = 0
    if include_training and num_loras_to_train > 0:
        # ~2 hours per LoRA on 4090, ~1 hour on A100
        training_hours = num_loras_to_train * (2 if gpu_type == "4090" else 1)
        training_cost = training_hours * hourly_rate
    
    total_cost = generation_cost + storage_cost + training_cost
    
    return {
        "generation_cost": round(generation_cost, 2),
        "storage_cost": round(storage_cost, 2),
        "training_cost": round(training_cost, 2),
        "total_cost": round(total_cost, 2),
        "hours_needed": round(hours_needed, 1),
        "cost_per_image": round(generation_cost / num_images, 4) if num_images > 0 else 0,
        "throughput": imgs_per_hour,
        "estimated_time_hours": round(hours_needed, 1)
    }


@click.command()
@click.option("--count", "-n", default=100, type=int, help="Number of images to generate")
@click.option("--mode", default="dev", type=click.Choice(["dev", "schnell"]), help="Model mode")
@click.option("--provider", default="vastai", type=click.Choice(["vastai", "runpod", "lambda"]), help="Cloud provider")
@click.option("--gpu", default="4090", type=click.Choice(["4090", "a100_40", "a100_80"]), help="GPU type")
@click.option("--storage/--no-storage", default=True, help="Include storage costs")
@click.option("--training/--no-training", default=False, help="Include LoRA training costs")
@click.option("--loras", default=0, type=int, help="Number of LoRAs to train")
def main(count, mode, provider, gpu, storage, training, loras):
    """Calculate NFT generation costs."""
    costs = estimate_costs(
        num_images=count,
        model_mode=mode,
        cloud_provider=provider,
        gpu_type=gpu,
        include_storage=storage,
        include_training=training,
        num_loras_to_train=loras
    )
    
    click.echo(f"\n💰 Cost Estimate for {count} NFTs")
    click.echo(f"{'='*50}")
    click.echo(f"Configuration:")
    click.echo(f"  Model: Flux.1-{mode}")
    click.echo(f"  Provider: {provider}")
    click.echo(f"  GPU: {gpu}")
    click.echo(f"  Throughput: ~{costs['throughput']} images/hour")
    click.echo(f"\nCosts:")
    click.echo(f"  Generation: ${costs['generation_cost']:.2f}")
    if storage:
        click.echo(f"  Storage: ${costs['storage_cost']:.2f}")
    if training:
        click.echo(f"  Training ({loras} LoRAs): ${costs['training_cost']:.2f}")
    click.echo(f"  {'─'*30}")
    click.echo(f"  TOTAL: ${costs['total_cost']:.2f}")
    click.echo(f"\nPer Image: ${costs['cost_per_image']:.4f}")
    click.echo(f"Estimated Time: {costs['estimated_time_hours']:.1f} hours")
    
    # Show comparison
    if mode == "dev":
        schnell_costs = estimate_costs(count, "schnell", provider, gpu, storage, False, 0)
        savings = costs['total_cost'] - schnell_costs['total_cost']
        click.echo(f"\n💡 Using Schnell mode would save: ${savings:.2f}")


if __name__ == "__main__":
    main()

