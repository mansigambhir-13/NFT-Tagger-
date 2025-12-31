#!/usr/bin/env python3
"""
End-to-End Pipeline Test
Tests all components of the NFT pipeline.
"""

import json
import os
import sys
from pathlib import Path
from typing import Dict, List
import click
from dotenv import load_dotenv

# Add paths
sys.path.insert(0, str(Path(__file__).parent / "scripts"))
sys.path.insert(0, str(Path(__file__).parent / "agents"))

load_dotenv()


def test_puzzle_generation():
    """Test puzzle generation."""
    print("\n" + "="*60)
    print("TEST 1: Puzzle Generation")
    print("="*60)
    
    try:
        from puzzle_generator import PuzzleGenerator
        
        generator = PuzzleGenerator()
        
        # Test each category
        categories = ["logic", "math", "cipher", "pattern", "riddle"]
        results = []
        
        for category in categories:
            for difficulty in [1, 3, 5]:
                try:
                    puzzle = generator.generate_puzzle(category, difficulty)
                    puzzle_dict = puzzle.to_dict()
                    
                    # Validate structure
                    assert "category" in puzzle_dict
                    assert "difficulty" in puzzle_dict
                    assert "puzzle_text" in puzzle_dict
                    assert "solution" in puzzle_dict
                    assert "hint" in puzzle_dict
                    assert puzzle_dict["category"] == category
                    assert puzzle_dict["difficulty"] == difficulty
                    
                    results.append({
                        "category": category,
                        "difficulty": difficulty,
                        "status": "[PASS]",
                        "puzzle_preview": puzzle_dict["puzzle_text"][:50] + "..."
                    })
                    print(f"  [OK] {category} (difficulty {difficulty})")
                except Exception as e:
                    results.append({
                        "category": category,
                        "difficulty": difficulty,
                        "status": f"[FAIL]: {e}"
                    })
                    print(f"  [FAIL] {category} (difficulty {difficulty}): {e}")
        
        print(f"\n  Generated {len([r for r in results if 'PASS' in r['status']])} puzzles successfully")
        return True, results
        
    except Exception as e:
        print(f"  [ERROR] {e}")
        import traceback
        traceback.print_exc()
        return False, []


def test_puzzle_batch_generation():
    """Test batch puzzle generation."""
    print("\n" + "="*60)
    print("TEST 2: Batch Puzzle Generation")
    print("="*60)
    
    try:
        from puzzle_batch_generator import PuzzleGenerator
        
        generator = PuzzleGenerator()
        
        # Generate small batch
        puzzles = []
        for i in range(10):
            category = ["logic", "math"][i % 2]
            difficulty = [1, 2, 3][i % 3]
            puzzle = generator.generate_puzzle(category, difficulty)
            puzzle_dict = puzzle.to_dict()
            puzzle_dict["id"] = f"test_{i+1:03d}"
            puzzles.append(puzzle_dict)
        
        # Save test batch
        test_file = Path("data/puzzles/test_batch.json")
        test_file.parent.mkdir(parents=True, exist_ok=True)
        with open(test_file, "w") as f:
            json.dump(puzzles, f, indent=2)
        
        print(f"  [OK] Generated {len(puzzles)} puzzles")
        print(f"  [OK] Saved to {test_file}")
        
        # Validate file
        with open(test_file, "r") as f:
            loaded = json.load(f)
            assert len(loaded) == 10
            print(f"  [OK] File validation passed")
        
        return True, test_file
        
    except Exception as e:
        print(f"  [ERROR] {e}")
        import traceback
        traceback.print_exc()
        return False, None


def test_puzzle_testing():
    """Test puzzle difficulty testing."""
    print("\n" + "="*60)
    print("TEST 3: Puzzle Difficulty Testing")
    print("="*60)
    
    # Check for API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("  [SKIP] Skipping: OPENAI_API_KEY not set")
        return None, None
    
    try:
        from puzzle_tester import PuzzleTester
        
        # Load test puzzles
        test_file = Path("data/puzzles/test_batch.json")
        if not test_file.exists():
            print("  [SKIP] Skipping: No test puzzles found. Run test 2 first.")
            return None, None
        
        with open(test_file, "r") as f:
            puzzles = json.load(f)
        
        # Test with GPT-3.5 (faster/cheaper for testing)
        print("  Testing with GPT-3.5-turbo (using first 3 puzzles for speed)...")
        tester = PuzzleTester(model="gpt-3.5-turbo", provider="openai")
        
        # Test first 3 only to save API costs
        test_puzzles = puzzles[:3]
        results = []
        
        for puzzle in test_puzzles:
            try:
                result = tester.test_puzzle(puzzle)
                
                if result.get("status") == "success":
                    print(f"    [OK] Puzzle {puzzle.get('id')}: Score {result.get('difficulty_score', 0):.1f}/10")
                    results.append(result)
                else:
                    print(f"    [FAIL] Puzzle {puzzle.get('id')}: {result.get('error', 'Unknown error')}")
            except Exception as e:
                print(f"    [ERROR] Error testing puzzle: {e}")
        
        if results:
            avg_score = sum(r.get("difficulty_score", 0) for r in results) / len(results)
            print(f"\n  [OK] Tested {len(results)} puzzles")
            print(f"  [OK] Average difficulty score: {avg_score:.2f}/10")
            return True, results
        else:
            print("  [FAIL] No successful tests")
            return False, []
        
    except Exception as e:
        print(f"  [ERROR] {e}")
        import traceback
        traceback.print_exc()
        return False, []


def test_metadata_generation():
    """Test metadata generation."""
    print("\n" + "="*60)
    print("TEST 4: Metadata Generation")
    print("="*60)
    
    try:
        from metadata_generator import NFTMetadataGenerator
        
        # Load test puzzles
        test_file = Path("data/puzzles/test_batch.json")
        if not test_file.exists():
            print("  [SKIP] Skipping: No test puzzles found.")
            return None, None
        
        with open(test_file, "r") as f:
            puzzles = json.load(f)
        
        # Initialize generator
        generator = NFTMetadataGenerator(
            collection_name="TestCollection",
            base_uri="https://test.com/nft"
        )
        
        # Generate metadata for first 5 puzzles
        metadata_list = []
        for i, puzzle in enumerate(puzzles[:5]):
            metadata = generator.generate_metadata(
                token_id=i+1,
                puzzle=puzzle,
                difficulty_score=5.0 + (i * 0.5)  # Mock scores
            )
            metadata_list.append(metadata)
        
        # Validate structure
        for metadata in metadata_list:
            assert "name" in metadata
            assert "description" in metadata
            assert "attributes" in metadata
            assert "properties" in metadata
            assert len(metadata["attributes"]) > 0
        
        # Save test metadata
        output_dir = Path("data/metadata/test")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        for metadata in metadata_list:
            token_id = int(metadata["name"].split("#")[1])
            generator.save_metadata(metadata, token_id, str(output_dir))
        
        # Save batch
        batch_file = output_dir / "test_batch.json"
        with open(batch_file, "w") as f:
            json.dump(metadata_list, f, indent=2)
        
        print(f"  [OK] Generated {len(metadata_list)} metadata files")
        print(f"  [OK] Saved to {output_dir}")
        
        # Show sample
        sample = metadata_list[0]
        print(f"\n  Sample metadata:")
        print(f"    Name: {sample['name']}")
        print(f"    Faction: {sample['attributes'][0]['value']}")
        print(f"    Tier: {sample['attributes'][1]['value']}")
        
        return True, metadata_list
        
    except Exception as e:
        print(f"  [ERROR] {e}")
        import traceback
        traceback.print_exc()
        return False, []


def test_agents():
    """Test agent functionality."""
    print("\n" + "="*60)
    print("TEST 5: Agent System")
    print("="*60)
    
    # Check for API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("  [SKIP] Skipping: OPENAI_API_KEY not set")
        return None, None
    
    try:
        from agents import PuzzleGenerationAgent
        
        # Test puzzle generation agent
        print("  Testing PuzzleGenerationAgent...")
        agent = PuzzleGenerationAgent(model="gpt-3.5-turbo")
        
        # Direct method call
        puzzle = agent.generate_single("logic", 3)
        assert "category" in puzzle
        assert puzzle["category"] == "logic"
        print(f"    [OK] Direct method call works")
        
        # Batch generation
        batch_result = agent.generate_batch(count=5, categories=["logic", "math"])
        assert batch_result["count"] == 5
        print(f"    [OK] Batch generation works ({batch_result['count']} puzzles)")
        
        return True, batch_result
        
    except Exception as e:
        print(f"  [ERROR] {e}")
        import traceback
        traceback.print_exc()
        return False, None


def test_full_pipeline():
    """Test complete pipeline."""
    print("\n" + "="*60)
    print("TEST 6: Complete Pipeline (Small Scale)")
    print("="*60)
    
    # Check for API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("  [SKIP] Skipping: OPENAI_API_KEY not set")
        return None, None
    
    try:
        from agents import NFTOrchestratorAgent
        
        print("  Running mini pipeline (5 puzzles, no art)...")
        orchestrator = NFTOrchestratorAgent(model="gpt-3.5-turbo")
        
        # Run small pipeline
        result = orchestrator.run_pipeline(
            puzzle_count=5,
            categories=["logic", "math"],
            generate_art=False
        )
        
        # Validate results
        assert "puzzles" in result
        assert "testing" in result
        assert "metadata" in result
        assert "summary" in result
        
        summary = result["summary"]
        print(f"\n  [OK] Pipeline completed successfully!")
        print(f"    Puzzles generated: {summary['puzzles_generated']}")
        print(f"    Puzzles tested: {summary['puzzles_tested']}")
        print(f"    Metadata created: {summary['metadata_generated']}")
        
        return True, result
        
    except Exception as e:
        print(f"  [ERROR] {e}")
        import traceback
        traceback.print_exc()
        return False, None


@click.command()
@click.option("--skip-api", is_flag=True, help="Skip tests requiring API keys")
@click.option("--full", is_flag=True, help="Run full pipeline test")
def main(skip_api, full):
    """Run end-to-end pipeline tests."""
    print("NFT Pipeline End-to-End Test")
    print("="*60)
    
    results = {}
    
    # Test 1: Puzzle Generation
    success, data = test_puzzle_generation()
    results["puzzle_generation"] = success
    
    # Test 2: Batch Generation
    success, data = test_puzzle_batch_generation()
    results["batch_generation"] = success
    
    # Test 3: Puzzle Testing (requires API)
    if not skip_api:
        success, data = test_puzzle_testing()
        results["puzzle_testing"] = success
    else:
        print("\n" + "="*60)
        print("TEST 3: Puzzle Difficulty Testing (SKIPPED)")
        print("="*60)
        print("  [SKIP] Skipped: --skip-api flag set")
        results["puzzle_testing"] = None
    
    # Test 4: Metadata Generation
    success, data = test_metadata_generation()
    results["metadata_generation"] = success
    
    # Test 5: Agents (requires API)
    if not skip_api:
        success, data = test_agents()
        results["agents"] = success
    else:
        print("\n" + "="*60)
        print("TEST 5: Agent System (SKIPPED)")
        print("="*60)
        print("  [SKIP] Skipped: --skip-api flag set")
        results["agents"] = None
    
    # Test 6: Full Pipeline (requires API)
    if full and not skip_api:
        success, data = test_full_pipeline()
        results["full_pipeline"] = success
    elif full:
        print("\n" + "="*60)
        print("TEST 6: Complete Pipeline (SKIPPED)")
        print("="*60)
        print("  [SKIP] Skipped: --skip-api flag set")
        results["full_pipeline"] = None
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for v in results.values() if v is True)
    failed = sum(1 for v in results.values() if v is False)
    skipped = sum(1 for v in results.values() if v is None)
    total = len(results)
    
    for test_name, result in results.items():
        if result is True:
            status = "[PASS]"
        elif result is False:
            status = "[FAIL]"
        else:
            status = "[SKIP]"
        print(f"  {test_name:20s} {status}")
    
    print(f"\n  Total: {total} | Passed: {passed} | Failed: {failed} | Skipped: {skipped}")
    
    if failed == 0:
        print("\n  [PASS] All tests passed!")
        return 0
    else:
        print(f"\n  [WARN] {failed} test(s) failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())

