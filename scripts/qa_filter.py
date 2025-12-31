#!/usr/bin/env python3
"""
Quality Assurance Filter
Automated quality checking for generated NFTs.
"""

import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import click
from PIL import Image
import numpy as np

try:
    import torch
    from transformers import CLIPProcessor, CLIPModel
    HAS_TRANSFORMERS = True
except ImportError:
    HAS_TRANSFORMERS = False
    import logging
    logging.getLogger(__name__).warning(
        "transformers not installed. QA features will be limited."
    )


class NFTQualityFilter:
    """Quality assurance filter for NFT images."""
    
    def __init__(
        self,
        min_aesthetic: float = 6.0,
        min_clip_sim: float = 0.25,
        enable_clip: bool = True
    ):
        self.min_aesthetic = min_aesthetic
        self.min_clip_sim = min_clip_sim
        self.enable_clip = enable_clip and HAS_TRANSFORMERS
        
        if self.enable_clip:
            self._load_clip()
    
    def _load_clip(self):
        """Load CLIP model for prompt similarity."""
        try:
            self.clip_model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
            self.clip_processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
            import logging
            logging.getLogger(__name__).info("CLIP model loaded successfully")
        except Exception as e:
            import logging
            logging.getLogger(__name__).warning(f"Failed to load CLIP: {e}")
            self.enable_clip = False
    
    def check_image_exists(self, image_path: Path) -> bool:
        """Check if image file exists and is valid."""
        if not image_path.exists():
            return False
        
        try:
            img = Image.open(image_path)
            img.verify()
            return True
        except Exception:
            return False
    
    def check_resolution(self, image_path: Path, min_size: int = 512) -> Dict:
        """Check image resolution."""
        try:
            img = Image.open(image_path)
            width, height = img.size
            min_dim = min(width, height)
            
            return {
                "passed": min_dim >= min_size,
                "width": width,
                "height": height,
                "min_dimension": min_dim
            }
        except Exception as e:
            return {
                "passed": False,
                "error": str(e)
            }
    
    def check_clip_similarity(self, image_path: Path, prompt: str) -> Dict:
        """Check CLIP similarity between image and prompt."""
        if not self.enable_clip:
            return {
                "passed": True,
                "score": 0.0,
                "skipped": True
            }
        
        try:
            image = Image.open(image_path)
            
            inputs = self.clip_processor(
                text=[prompt],
                images=image,
                return_tensors="pt",
                padding=True
            )
            
            with torch.no_grad():
                outputs = self.clip_model(**inputs)
                # Normalize similarity score
                clip_sim = float(outputs.logits_per_image[0][0] / 100.0)
            
            return {
                "passed": clip_sim >= self.min_clip_sim,
                "score": clip_sim,
                "skipped": False
            }
        except Exception as e:
            return {
                "passed": False,
                "score": 0.0,
                "error": str(e)
            }
    
    def check_basic_quality(self, image_path: Path) -> Dict:
        """Basic quality checks (no ML models required)."""
        try:
            img = Image.open(image_path)
            img_array = np.array(img)
            
            # Check for completely black or white images
            mean_brightness = img_array.mean()
            is_black = mean_brightness < 10
            is_white = mean_brightness > 245
            
            # Check for low variance (might be uniform/broken)
            variance = img_array.var()
            is_uniform = variance < 100
            
            return {
                "passed": not (is_black or is_white or is_uniform),
                "mean_brightness": float(mean_brightness),
                "variance": float(variance),
                "is_black": is_black,
                "is_white": is_white,
                "is_uniform": is_uniform
            }
        except Exception as e:
            return {
                "passed": False,
                "error": str(e)
            }
    
    def check_quality(
        self,
        image_path: Path,
        prompt: Optional[str] = None
    ) -> Dict:
        """Run all quality checks."""
        results = {
            "passed": True,
            "checks": {}
        }
        
        # Check file exists
        if not self.check_image_exists(image_path):
            results["passed"] = False
            results["checks"]["file_exists"] = {"passed": False, "error": "File not found"}
            return results
        
        results["checks"]["file_exists"] = {"passed": True}
        
        # Resolution check
        resolution_check = self.check_resolution(image_path)
        results["checks"]["resolution"] = resolution_check
        if not resolution_check.get("passed", False):
            results["passed"] = False
        
        # Basic quality check
        basic_check = self.check_basic_quality(image_path)
        results["checks"]["basic_quality"] = basic_check
        if not basic_check.get("passed", False):
            results["passed"] = False
        
        # CLIP similarity (if prompt provided)
        if prompt:
            clip_check = self.check_clip_similarity(image_path, prompt)
            results["checks"]["clip_similarity"] = clip_check
            if not clip_check.get("skipped", False) and not clip_check.get("passed", False):
                results["passed"] = False
        
        return results
    
    def filter_batch(
        self,
        results: List[Dict],
        images_dir: Path
    ) -> Tuple[List[Dict], List[Dict]]:
        """Filter batch results into passed/failed."""
        passed = []
        failed = []
        
        for result in results:
            if result.get("status") != "success":
                failed.append({**result, "qa": {"passed": False, "reason": "Generation failed"}})
                continue
            
            # Find image path
            image_filename = result.get("image_filename")
            if not image_filename:
                failed.append({**result, "qa": {"passed": False, "reason": "No image filename"}})
                continue
            
            image_subfolder = result.get("image_subfolder", "")
            if image_subfolder:
                image_path = images_dir / image_subfolder / image_filename
            else:
                image_path = images_dir / image_filename
            
            # Run QA
            prompt = result.get("prompt", "")
            qa_result = self.check_quality(image_path, prompt)
            
            if qa_result["passed"]:
                passed.append({**result, "qa": qa_result})
            else:
                failed.append({**result, "qa": qa_result})
        
        return passed, failed


@click.command()
@click.option("--results-file", type=click.Path(exists=True), help="Results JSON file")
@click.option("--images-dir", default="./data/images", help="Images directory")
@click.option("--output", default="./data/qa_results.json", help="Output file")
@click.option("--min-aesthetic", default=6.0, type=float, help="Minimum aesthetic score")
@click.option("--min-clip", default=0.25, type=float, help="Minimum CLIP similarity")
def main(results_file, images_dir, output, min_aesthetic, min_clip):
    """Run QA filter on generation results."""
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent))
    from batch_orchestrator import NFTBatchOrchestrator
    
    # Load results
    if results_file:
        with open(results_file, "r") as f:
            results_dict = json.load(f)
    else:
        orchestrator = NFTBatchOrchestrator()
        results_dict = orchestrator.get_all_results()
    
    if not results_dict:
        click.echo("No results found", err=True)
        return
    
    # Convert to list
    results = [{"job_id": k, **v} for k, v in results_dict.items()]
    
    click.echo(f"Running QA on {len(results)} results...")
    
    # Initialize filter
    qa_filter = NFTQualityFilter(
        min_aesthetic=min_aesthetic,
        min_clip_sim=min_clip
    )
    
    # Filter
    passed, failed = qa_filter.filter_batch(results, Path(images_dir))
    
    # Save results
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, "w") as f:
        json.dump({
            "passed": passed,
            "failed": failed,
            "stats": {
                "total": len(results),
                "passed": len(passed),
                "failed": len(failed),
                "pass_rate": len(passed) / len(results) if results else 0
            }
        }, f, indent=2)
    
    click.echo(f"\nQA Results:")
    click.echo(f"  Total: {len(results)}")
    click.echo(f"  Passed: {len(passed)} ({len(passed)/len(results)*100:.1f}%)")
    click.echo(f"  Failed: {len(failed)} ({len(failed)/len(results)*100:.1f}%)")
    click.echo(f"\nResults saved to {output_path}")


if __name__ == "__main__":
    main()

