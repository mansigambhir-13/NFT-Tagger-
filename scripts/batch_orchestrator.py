#!/usr/bin/env python3
"""
Batch Orchestrator
Manages job queue and distribution for NFT generation.
"""

import json
import os
import redis
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional
from pathlib import Path
import click
from dotenv import load_dotenv

load_dotenv()


@dataclass
class GenerationJob:
    """NFT generation job definition."""
    job_id: str
    prompt: str
    negative_prompt: str = ""
    seed: int = 0
    traits: Dict = None
    lora_config: Dict = None
    model: str = "flux1-dev-fp8"
    steps: int = 25
    cfg: float = 3.5
    resolution: int = 1024
    priority: int = 0
    
    def __post_init__(self):
        if self.traits is None:
            self.traits = {}
        if self.lora_config is None:
            self.lora_config = {}


class NFTBatchOrchestrator:
    """Manages distributed NFT generation queue."""
    
    def __init__(
        self, 
        redis_url: Optional[str] = None,
        queue_name: Optional[str] = None,
        results_name: Optional[str] = None
    ):
        redis_url = redis_url or os.getenv("REDIS_URL", "redis://localhost:6379")
        queue_name = queue_name or os.getenv("REDIS_QUEUE_NAME", "nft_generation_queue")
        results_name = results_name or os.getenv("REDIS_RESULTS_NAME", "nft_generation_results")
        
        try:
            self.redis = redis.from_url(redis_url, decode_responses=True)
            self.redis.ping()  # Test connection
        except redis.ConnectionError as e:
            raise ConnectionError(f"Failed to connect to Redis at {redis_url}: {e}")
        
        self.queue_name = queue_name
        self.results_name = results_name
        self.processing_name = f"{queue_name}:processing"
    
    def add_job(self, job: GenerationJob):
        """Add a single job to the queue."""
        job_data = json.dumps(asdict(job))
        self.redis.rpush(self.queue_name, job_data)
        return job.job_id
    
    def add_jobs(self, jobs: List[GenerationJob]):
        """Add multiple jobs to the queue."""
        job_data_list = [json.dumps(asdict(job)) for job in jobs]
        if job_data_list:
            self.redis.rpush(self.queue_name, *job_data_list)
        return len(jobs)
    
    def get_queue_length(self) -> int:
        """Get current queue length."""
        return self.redis.llen(self.queue_name)
    
    def get_processing_count(self) -> int:
        """Get number of jobs currently being processed."""
        return self.redis.llen(self.processing_name)
    
    def get_next_job(self, timeout: int = 0) -> Optional[Dict]:
        """Get next job from queue (blocks if timeout > 0)."""
        if timeout > 0:
            result = self.redis.blpop(self.queue_name, timeout=timeout)
            if result:
                _, job_data = result
                job_dict = json.loads(job_data)
                # Move to processing queue
                self.redis.rpush(self.processing_name, job_data)
                return job_dict
        else:
            job_data = self.redis.lpop(self.queue_name)
            if job_data:
                job_dict = json.loads(job_data)
                self.redis.rpush(self.processing_name, job_data)
                return job_dict
        return None
    
    def mark_complete(self, job_id: str, result: Dict):
        """Mark job as complete and save result."""
        # Remove from processing
        processing_jobs = self.redis.lrange(self.processing_name, 0, -1)
        for job_data in processing_jobs:
            job_dict = json.loads(job_data)
            if job_dict.get("job_id") == job_id:
                self.redis.lrem(self.processing_name, 1, job_data)
                break
        
        # Save result
        self.redis.hset(self.results_name, job_id, json.dumps(result))
    
    def mark_failed(self, job_id: str, error: str):
        """Mark job as failed."""
        result = {
            "status": "failed",
            "job_id": job_id,
            "error": error
        }
        self.mark_complete(job_id, result)
    
    def get_result(self, job_id: str) -> Optional[Dict]:
        """Get result for a specific job."""
        result_data = self.redis.hget(self.results_name, job_id)
        if result_data:
            return json.loads(result_data)
        return None
    
    def get_all_results(self) -> Dict[str, Dict]:
        """Get all results."""
        results = self.redis.hgetall(self.results_name)
        return {k: json.loads(v) for k, v in results.items()}
    
    def get_stats(self) -> Dict:
        """Get queue statistics."""
        return {
            "queue_length": self.get_queue_length(),
            "processing": self.get_processing_count(),
            "completed": len(self.get_all_results())
        }
    
    def clear_queue(self) -> None:
        """
        Clear all jobs from queue.
        
        Warning: This operation cannot be undone!
        """
        self.redis.delete(self.queue_name)
        self.redis.delete(self.processing_name)
    
    def clear_results(self) -> None:
        """
        Clear all results.
        
        Warning: This operation cannot be undone!
        """
        self.redis.delete(self.results_name)


def load_prompts_from_file(filepath: str) -> List[Dict]:
    """Load prompts from JSON file."""
    with open(filepath, "r") as f:
        return json.load(f)


def create_jobs_from_prompts(
    prompts: List[Dict],
    lora_config: Optional[Dict] = None,
    model: str = "flux1-dev-fp8",
    steps: int = 25,
    cfg: float = 3.5
) -> List[GenerationJob]:
    """Create GenerationJob objects from prompt data."""
    jobs = []
    
    for prompt_data in prompts:
        job = GenerationJob(
            job_id=f"nft_{prompt_data['id']:05d}",
            prompt=prompt_data["prompt"],
            negative_prompt=prompt_data.get("negative_prompt", ""),
            seed=prompt_data.get("seed", 0),
            traits=prompt_data.get("traits", {}),
            lora_config=lora_config or {},
            model=model,
            steps=steps,
            cfg=cfg
        )
        jobs.append(job)
    
    return jobs


@click.group()
def cli():
    """NFT Batch Orchestrator CLI."""
    pass


@cli.command()
@click.argument("prompts_file", type=click.Path(exists=True))
@click.option("--lora-config", type=click.Path(exists=True), help="LoRA config YAML file")
@click.option("--model", default="flux1-dev-fp8", help="Model to use")
@click.option("--steps", default=25, type=int, help="Number of steps")
@click.option("--cfg", default=3.5, type=float, help="CFG scale")
def add_jobs(prompts_file, lora_config, model, steps, cfg):
    """Add jobs from prompts file to queue."""
    import yaml
    
    # Load prompts
    prompts = load_prompts_from_file(prompts_file)
    click.echo(f"Loaded {len(prompts)} prompts from {prompts_file}")
    
    # Load LoRA config if provided
    lora_config_dict = {}
    if lora_config:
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
    
    # Create jobs
    jobs = create_jobs_from_prompts(
        prompts,
        lora_config=lora_config_dict,
        model=model,
        steps=steps,
        cfg=cfg
    )
    
    # Add to queue
    orchestrator = NFTBatchOrchestrator()
    count = orchestrator.add_jobs(jobs)
    click.echo(f"✓ Added {count} jobs to queue")
    
    # Show stats
    stats = orchestrator.get_stats()
    click.echo(f"Queue status: {stats['queue_length']} queued, "
              f"{stats['processing']} processing, "
              f"{stats['completed']} completed")


@cli.command()
def stats():
    """Show queue statistics."""
    orchestrator = NFTBatchOrchestrator()
    stats = orchestrator.get_stats()
    
    click.echo("Queue Statistics:")
    click.echo(f"  Queued: {stats['queue_length']}")
    click.echo(f"  Processing: {stats['processing']}")
    click.echo(f"  Completed: {stats['completed']}")


@cli.command()
@click.option("--all", is_flag=True, help="Clear all data")
def clear(all):
    """Clear queue and/or results."""
    orchestrator = NFTBatchOrchestrator()
    
    if click.confirm("Clear queue?"):
        orchestrator.clear_queue()
    
    if all and click.confirm("Clear results?"):
        orchestrator.clear_results()


if __name__ == "__main__":
    cli()

