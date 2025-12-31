#!/usr/bin/env python3
"""
Puzzle Tester
AI difficulty benchmarking - tests puzzles with GPT/LLM to measure solve time and accuracy.
"""

import json
import time
import os
from pathlib import Path
from typing import Dict, List, Optional
import click
from dotenv import load_dotenv

load_dotenv()

try:
    from openai import OpenAI
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False

try:
    import anthropic
    HAS_ANTHROPIC = True
except ImportError:
    HAS_ANTHROPIC = False


class PuzzleTester:
    """
    Test puzzles with AI to measure difficulty.
    
    This class uses LLM APIs (OpenAI, Anthropic) to solve puzzles
    and calculate difficulty scores based on solve time and accuracy.
    """
    
    def __init__(
        self,
        model: str = "gpt-4",
        provider: str = "openai",
        timeout: int = 60
    ):
        """
        Initialize puzzle tester.
        
        Args:
            model: Model name (gpt-4, gpt-3.5-turbo, claude-3-opus, etc.)
            provider: API provider (openai, anthropic)
            timeout: Timeout per puzzle test in seconds
        
        Raises:
            ImportError: If required packages not installed
            ValueError: If API keys not found
        """
        self.model = model
        self.provider = provider
        self.timeout = timeout
        
        if provider == "openai":
            if not HAS_OPENAI:
                raise ImportError("openai package required. Install with: pip install openai")
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY not found in environment")
            self.client = OpenAI(api_key=api_key)
        elif provider == "anthropic":
            if not HAS_ANTHROPIC:
                raise ImportError("anthropic package required. Install with: pip install anthropic")
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                raise ValueError("ANTHROPIC_API_KEY not found in environment")
            self.client = anthropic.Anthropic(api_key=api_key)
        else:
            raise ValueError(f"Unknown provider: {provider}")
    
    def test_puzzle(self, puzzle: Dict) -> Dict:
        """
        Test a single puzzle with AI and return difficulty metrics.
        
        Args:
            puzzle: Puzzle dictionary with puzzle_text, solution, etc.
        
        Returns:
            Dictionary with:
                - puzzle_id: Puzzle identifier
                - difficulty_score: Calculated score (0-10)
                - solve_time_seconds: Time taken to solve
                - is_correct: Whether AI solved correctly
                - status: "success" or "error"
        
        Raises:
            APIConnectionError: If API call fails
        """
        puzzle_text = puzzle.get("puzzle_text", "")
        solution = puzzle.get("solution", "")
        hint = puzzle.get("hint", "")
        category = puzzle.get("category", "unknown")
        difficulty = puzzle.get("difficulty", 0)
        
        # Construct prompt for AI
        prompt = f"""Solve this {category} puzzle:

{puzzle_text}

Provide your answer clearly. Do not use the hint unless absolutely necessary.

Hint (use only if needed): {hint}"""
        
        start_time = time.time()
        
        try:
            if self.provider == "openai":
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You are a puzzle solver. Provide clear, concise answers."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    max_tokens=500
                )
                ai_answer = response.choices[0].message.content.strip()
            else:  # anthropic
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=500,
                    messages=[
                        {"role": "user", "content": prompt}
                    ]
                )
                ai_answer = response.content[0].text.strip()
            
            solve_time = time.time() - start_time
            
            # Check if answer is correct
            is_correct = self._check_answer(ai_answer, solution)
            
            # Calculate difficulty score (0-10)
            difficulty_score = self._calculate_difficulty_score(
                is_correct,
                solve_time,
                difficulty,
                category
            )
            
            return {
                "puzzle_id": puzzle.get("id", "unknown"),
                "category": category,
                "difficulty": difficulty,
                "ai_answer": ai_answer,
                "correct_answer": solution,
                "is_correct": is_correct,
                "solve_time_seconds": round(solve_time, 2),
                "difficulty_score": round(difficulty_score, 2),
                "status": "success"
            }
        
        except Exception as e:
            return {
                "puzzle_id": puzzle.get("id", "unknown"),
                "status": "error",
                "error": str(e),
                "solve_time_seconds": time.time() - start_time
            }
    
    def _check_answer(self, ai_answer: str, correct_answer: str) -> bool:
        """Check if AI answer matches correct answer (fuzzy matching)."""
        ai_clean = ai_answer.upper().strip()
        correct_clean = correct_answer.upper().strip()
        
        # Exact match
        if ai_clean == correct_clean:
            return True
        
        # Check if correct answer is contained in AI answer
        if correct_clean in ai_clean:
            return True
        
        # Check if AI answer is contained in correct answer (for partial matches)
        if ai_clean in correct_clean:
            return True
        
        # For numeric answers, check if numbers match
        import re
        ai_numbers = re.findall(r'\d+', ai_clean)
        correct_numbers = re.findall(r'\d+', correct_clean)
        if ai_numbers and correct_numbers:
            if set(ai_numbers) == set(correct_numbers):
                return True
        
        return False
    
    def _calculate_difficulty_score(
        self,
        is_correct: bool,
        solve_time: float,
        base_difficulty: int,
        category: str
    ) -> float:
        """Calculate difficulty score (0-10) based on AI performance."""
        # Base score from puzzle difficulty (1-5 maps to 2-10)
        base_score = base_difficulty * 2
        
        # Adjust based on correctness
        if not is_correct:
            # If AI failed, increase difficulty score
            base_score += 2
        else:
            # If AI solved quickly, decrease difficulty
            if solve_time < 10:
                base_score -= 1
            elif solve_time > 30:
                # If AI took long, increase difficulty
                base_score += 1
        
        # Clamp to 0-10
        return max(0, min(10, base_score))
    
    def test_batch(self, puzzles: List[Dict]) -> Dict:
        """Test a batch of puzzles."""
        results = []
        total = len(puzzles)
        
        click.echo(f"Testing {total} puzzles with {self.provider}/{self.model}...")
        
        for i, puzzle in enumerate(puzzles, 1):
            click.echo(f"  [{i}/{total}] Testing {puzzle.get('category', 'unknown')} puzzle (difficulty {puzzle.get('difficulty', 0)})...")
            result = self.test_puzzle(puzzle)
            results.append(result)
            
            if result.get("status") == "success":
                status = "✓" if result.get("is_correct") else "✗"
                click.echo(f"    {status} {result.get('difficulty_score', 0):.1f}/10 - {result.get('solve_time_seconds', 0):.1f}s")
            else:
                click.echo(f"    ✗ Error: {result.get('error', 'Unknown')}")
        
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
        
        return {
            "results": results,
            "statistics": {
                "total": total,
                "successful": len(successful),
                "failed": total - len(successful),
                "average_difficulty_score": round(avg_score, 2),
                "average_solve_time": round(avg_time, 2),
                "accuracy": round(accuracy * 100, 1)
            }
        }


@click.command()
@click.option("--puzzle-file", type=click.Path(exists=True), required=True, help="JSON file with puzzles")
@click.option("--output", "-o", default=None, help="Output JSON file")
@click.option("--model", default=None, help="Model to use (overrides config)")
@click.option("--provider", type=click.Choice(["openai", "anthropic"]), default="openai", help="AI provider")
@click.option("--timeout", default=60, type=int, help="Timeout per puzzle (seconds)")
def main(puzzle_file, output, model, provider, timeout):
    """Test puzzles with AI to measure difficulty."""
    # Load puzzles
    with open(puzzle_file, "r") as f:
        puzzles = json.load(f)
    
    if not puzzles:
        click.echo("No puzzles found in file", err=True)
        return
    
    # Determine model
    if not model:
        model = os.getenv("DIFFICULTY_TEST_MODEL", "gpt-4")
    
    # Initialize tester
    try:
        tester = PuzzleTester(model=model, provider=provider, timeout=timeout)
    except Exception as e:
        click.echo(f"Error initializing tester: {e}", err=True)
        return
    
    # Test puzzles
    results = tester.test_batch(puzzles)
    
    # Save results
    if output:
        output_path = Path(output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(results, f, indent=2)
        click.echo(f"\n✓ Results saved to {output_path}")
    else:
        click.echo("\n" + json.dumps(results, indent=2))
    
    # Show summary
    stats = results["statistics"]
    click.echo(f"\n📊 Summary:")
    click.echo(f"  Total tested: {stats['total']}")
    click.echo(f"  Successful: {stats['successful']}")
    click.echo(f"  Average difficulty score: {stats['average_difficulty_score']}/10")
    click.echo(f"  Average solve time: {stats['average_solve_time']:.1f}s")
    click.echo(f"  AI accuracy: {stats['accuracy']}%")


if __name__ == "__main__":
    main()

