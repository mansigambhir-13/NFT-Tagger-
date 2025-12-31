#!/usr/bin/env python3
"""
Main Entry Point for Strands Agents
Run the NFT pipeline using AI agents.
"""

import click
from dotenv import load_dotenv
from agents.orchestrator_agent import NFTOrchestratorAgent
from agents.puzzle_generation_agent import PuzzleGenerationAgent
from agents.puzzle_testing_agent import PuzzleTestingAgent
from agents.metadata_generation_agent import MetadataGenerationAgent
from agents.art_generation_agent import ArtGenerationAgent

load_dotenv()


@click.group()
def cli():
    """NFT Pipeline Agents - AI-powered automation."""
    pass


@cli.command()
@click.option("--request", "-r", required=True, help="Natural language request")
@click.option("--model", default="gpt-4", help="Agent model")
def orchestrate(request, model):
    """Run orchestration agent with natural language request."""
    orchestrator = NFTOrchestratorAgent(model=model)
    result = orchestrator.execute(request)
    click.echo(result["output"])


@cli.command()
@click.option("--count", "-n", default=100, type=int, help="Number of puzzles")
@click.option("--categories", default=None, help="Comma-separated categories")
@click.option("--output", "-o", default=None, help="Output file")
@click.option("--request", "-r", default=None, help="Natural language request (overrides other options)")
def generate_puzzles(count, categories, output, request):
    """Generate puzzles using agent."""
    agent = PuzzleGenerationAgent()
    
    if request:
        result = agent.generate(request)
        click.echo(result["output"])
    else:
        cats = categories.split(",") if categories else None
        result = agent.generate_batch(count, categories=cats, output_file=output)
        click.echo(f"✓ Generated {result['count']} puzzles")
        if output:
            click.echo(f"✓ Saved to {output}")


@cli.command()
@click.option("--puzzle-file", required=True, help="Puzzle JSON file")
@click.option("--output", "-o", default=None, help="Output file")
@click.option("--model", default="gpt-4", help="Test model")
def test_puzzles(puzzle_file, output, model):
    """Test puzzles using agent."""
    import json
    
    with open(puzzle_file, "r") as f:
        puzzles = json.load(f)
    
    agent = PuzzleTestingAgent(test_model=model)
    result = agent.test_batch(puzzles, output)
    
    stats = result["statistics"]
    click.echo(f"✓ Tested {stats['total']} puzzles")
    click.echo(f"  Average difficulty: {stats['average_difficulty_score']}/10")
    click.echo(f"  AI accuracy: {stats['accuracy']}%")


@cli.command()
@click.option("--puzzle-file", required=True, help="Puzzle JSON file")
@click.option("--scores-file", default=None, help="Difficulty scores JSON file")
@click.option("--output-dir", "-o", default="./data/metadata", help="Output directory")
@click.option("--start-id", default=1, type=int, help="Starting token ID")
def generate_metadata(puzzle_file, scores_file, output_dir, start_id):
    """Generate metadata using agent."""
    import json
    
    with open(puzzle_file, "r") as f:
        puzzles = json.load(f)
    
    difficulty_scores = None
    if scores_file:
        with open(scores_file, "r") as f:
            scores_data = json.load(f)
            if "results" in scores_data:
                difficulty_scores = {
                    r.get("puzzle_id"): r.get("difficulty_score")
                    for r in scores_data["results"]
                    if r.get("status") == "success"
                }
    
    agent = MetadataGenerationAgent()
    result = agent.generate_batch(puzzles, difficulty_scores, start_id, output_dir)
    
    click.echo(f"✓ Generated {result['count']} metadata files")
    click.echo(f"✓ Saved to {output_dir}")


@cli.command()
@click.option("--metadata-file", required=True, help="Metadata JSON file")
@click.option("--use-local", is_flag=True, help="Use local model")
def generate_art(metadata_file, use_local):
    """Generate art using agent."""
    import json
    
    with open(metadata_file, "r") as f:
        metadata_list = json.load(f)
    
    agent = ArtGenerationAgent()
    result = agent.generate_batch(metadata_list, use_local)
    
    click.echo(f"✓ Generated {result['successful']}/{result['total']} art files")


@cli.command()
@click.option("--count", "-n", default=100, type=int, help="Number of puzzles")
@click.option("--categories", default=None, help="Comma-separated categories")
@click.option("--generate-art", is_flag=True, help="Generate art")
@click.option("--use-local-art", is_flag=True, help="Use local model for art")
def pipeline(count, categories, generate_art, use_local_art):
    """Run complete pipeline."""
    orchestrator = NFTOrchestratorAgent()
    
    cats = categories.split(",") if categories else None
    
    click.echo("🚀 Starting NFT Pipeline...")
    result = orchestrator.run_pipeline(
        puzzle_count=count,
        categories=cats,
        generate_art=generate_art,
        use_local_art=use_local_art
    )
    
    summary = result["summary"]
    click.echo("\n✅ Pipeline Complete!")
    click.echo(f"  Puzzles generated: {summary['puzzles_generated']}")
    click.echo(f"  Puzzles tested: {summary['puzzles_tested']}")
    click.echo(f"  Metadata created: {summary['metadata_generated']}")
    if generate_art:
        click.echo(f"  Art generated: {summary['art_generated']}")


if __name__ == "__main__":
    cli()

