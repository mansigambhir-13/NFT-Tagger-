#!/usr/bin/env python3
"""
ComfyUI Worker
Processes jobs from Redis queue and submits to ComfyUI API.
"""

import json
import os
import time
import requests
from pathlib import Path
from typing import Dict, Optional
import click
from dotenv import load_dotenv

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from batch_orchestrator import NFTBatchOrchestrator, GenerationJob

load_dotenv()


class ComfyUIWorker:
    """Worker that processes jobs from queue and submits to ComfyUI."""
    
    def __init__(
        self,
        comfy_url: str,
        workflow_template: Optional[str] = None,
        workflow_dir: Optional[str] = None
    ):
        self.url = comfy_url.rstrip("/")
        self.workflow_dir = Path(workflow_dir or os.getenv("COMFYUI_WORKFLOW_DIR", "./workflows"))
        self.workflow_template = self._load_workflow(workflow_template)
        self.client_id = str(time.time())  # Unique client ID
    
    def _load_workflow(self, template_name: Optional[str] = None) -> Dict:
        """Load base workflow JSON."""
        if template_name:
            template_path = self.workflow_dir / template_name
        else:
            # Default to base_flux_dev.json
            template_path = self.workflow_dir / "base_flux_dev.json"
        
        if not template_path.exists():
            raise FileNotFoundError(
                f"Workflow template not found: {template_path}\n"
                f"Please create a workflow template or specify --workflow"
            )
        
        with open(template_path, "r") as f:
            return json.load(f)
    
    def _modify_workflow(self, job: Dict) -> Dict:
        """Modify workflow with job-specific parameters."""
        workflow = json.loads(json.dumps(self.workflow_template))  # Deep copy
        
        # Find and update nodes (node IDs may vary, so we search by type)
        # This is a simplified version - you may need to adjust based on your workflow
        
        # Update prompt (CLIPTextEncode node)
        for node_id, node in workflow.get("nodes", {}).items():
            node_type = node.get("class_type", "")
            
            if node_type == "CLIPTextEncode":
                if "inputs" in node and "text" in node["inputs"]:
                    node["inputs"]["text"] = job["prompt"]
            
            elif node_type == "CLIPTextEncode" and "negative" in str(node_id).lower():
                # Negative prompt node
                if "inputs" in node and "text" in node["inputs"]:
                    node["inputs"]["text"] = job.get("negative_prompt", "")
            
            elif node_type == "KSampler":
                if "inputs" in node:
                    if "seed" in node["inputs"]:
                        node["inputs"]["seed"] = job["seed"]
                    if "steps" in node["inputs"]:
                        node["inputs"]["steps"] = job.get("steps", 25)
                    if "cfg" in node["inputs"]:
                        node["inputs"]["cfg"] = job.get("cfg", 3.5)
            
            elif node_type == "SaveImage":
                if "inputs" in node and "filename_prefix" in node["inputs"]:
                    node["inputs"]["filename_prefix"] = f"nft/{job['job_id']}"
        
        # Update LoRAs if configured
        lora_config = job.get("lora_config", {})
        if lora_config:
            self._apply_loras(workflow, lora_config)
        
        return workflow
    
    def _apply_loras(self, workflow: Dict, lora_config: Dict):
        """Apply LoRA configurations to workflow."""
        # Find LoRA loader nodes
        lora_nodes = []
        for node_id, node in workflow.get("nodes", {}).items():
            if node.get("class_type") == "LoraLoader":
                lora_nodes.append((node_id, node))
        
        # Apply LoRAs (up to available nodes)
        for i, (lora_name, lora_params) in enumerate(lora_config.items()):
            if i >= len(lora_nodes):
                break
            
            node_id, node = lora_nodes[i]
            if "inputs" in node:
                node["inputs"]["lora_name"] = lora_name
                if isinstance(lora_params, dict):
                    node["inputs"]["strength_model"] = lora_params.get("weight_model", 0.8)
                    node["inputs"]["strength_clip"] = lora_params.get("weight_clip", 0.8)
                else:
                    node["inputs"]["strength_model"] = lora_params
                    node["inputs"]["strength_clip"] = lora_params
    
    def submit_job(self, workflow: Dict) -> Optional[str]:
        """Submit workflow to ComfyUI and return prompt ID."""
        try:
            response = requests.post(
                f"{self.url}/prompt",
                json={"prompt": workflow, "client_id": self.client_id},
                timeout=10
            )
            response.raise_for_status()
            return response.json().get("prompt_id")
        except requests.exceptions.RequestException as e:
            import logging
            logging.getLogger(__name__).error(f"Error submitting job: {e}")
            return None
    
    def wait_for_completion(
        self, 
        prompt_id: str, 
        timeout: int = 300,
        poll_interval: float = 2.0
    ) -> Optional[Dict]:
        """Wait for generation to complete and return result."""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                # Check history
                response = requests.get(
                    f"{self.url}/history/{prompt_id}",
                    timeout=5
                )
                response.raise_for_status()
                history = response.json()
                
                if prompt_id in history:
                    outputs = history[prompt_id].get("outputs", {})
                    if outputs:
                        # Extract image info
                        for node_id, output in outputs.items():
                            if "images" in output and output["images"]:
                                image_info = output["images"][0]
                                return {
                                    "status": "success",
                                    "image_filename": image_info.get("filename"),
                                    "image_subfolder": image_info.get("subfolder", ""),
                                    "image_type": image_info.get("type", "output"),
                                    "generation_time": time.time() - start_time
                                }
                
                # Check if failed
                response = requests.get(f"{self.url}/queue", timeout=5)
                queue_data = response.json()
                
                # Check queue for errors
                for item in queue_data.get("queue_running", []):
                    if item[1] == prompt_id:
                        # Still running
                        break
                else:
                    # Not in running queue, check if in pending
                    in_pending = any(
                        item[1] == prompt_id 
                        for item in queue_data.get("queue_pending", [])
                    )
                    if not in_pending:
                        # Might have failed
                        return {
                            "status": "unknown",
                            "error": "Job not found in queue"
                        }
                
            except requests.exceptions.RequestException as e:
                import logging
                logging.getLogger(__name__).error(f"Error checking status: {e}")
            
            time.sleep(poll_interval)
        
        return {
            "status": "timeout",
            "error": f"Generation timed out after {timeout}s"
        }
    
    def generate(self, job: Dict) -> Dict:
        """Generate image from job."""
        workflow = self._modify_workflow(job)
        
        # Submit job
        prompt_id = self.submit_job(workflow)
        if not prompt_id:
            return {
                "status": "error",
                "error": "Failed to submit job to ComfyUI"
            }
        
        # Wait for completion
        result = self.wait_for_completion(prompt_id)
        if result:
            result["job_id"] = job["job_id"]
            result["prompt_id"] = prompt_id
            result["traits"] = job.get("traits", {})
            result["seed"] = job.get("seed")
        
        return result


def run_worker(
    worker_id: int,
    comfy_url: str,
    orchestrator: NFTBatchOrchestrator,
    workflow_template: Optional[str] = None,
    max_jobs: Optional[int] = None
) -> None:
    """
    Run worker loop to process jobs from queue.
    
    Args:
        worker_id: Unique identifier for this worker
        comfy_url: URL of ComfyUI instance
        orchestrator: Batch orchestrator instance
        workflow_template: Optional workflow template name
        max_jobs: Optional maximum number of jobs to process
    
    Raises:
        KeyboardInterrupt: If interrupted by user
        Exception: If worker initialization fails
    """
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        worker = ComfyUIWorker(comfy_url, workflow_template)
        logger.info(f"Worker {worker_id} started, connected to {comfy_url}")
    except Exception as e:
        logger.error(f"Worker {worker_id} failed to initialize: {e}")
        raise
    
    jobs_processed = 0
    
    try:
        while True:
            # Get next job
            job_data = orchestrator.get_next_job(timeout=5)
            
            if not job_data:
                logger.debug(f"Worker {worker_id}: Queue empty, waiting...")
                continue
            
            if max_jobs and jobs_processed >= max_jobs:
                logger.info(f"Worker {worker_id}: Reached max jobs ({max_jobs}), stopping")
                break
            
            job_id = job_data["job_id"]
            logger.info(f"Worker {worker_id}: Processing {job_id}")
            
            try:
                # Generate
                result = worker.generate(job_data)
                
                if result.get("status") == "success":
                    orchestrator.mark_complete(job_id, result)
                    gen_time = result.get('generation_time', 0)
                    logger.info(
                        f"Worker {worker_id}: Completed {job_id} in {gen_time:.1f}s"
                    )
                else:
                    error = result.get("error", "Unknown error")
                    orchestrator.mark_failed(job_id, error)
                    logger.error(f"Worker {worker_id}: Failed {job_id}: {error}")
            
            except Exception as e:
                orchestrator.mark_failed(job_id, str(e))
                logger.error(
                    f"Worker {worker_id}: Error processing {job_id}: {e}",
                    exc_info=True
                )
            
            jobs_processed += 1
    
    except KeyboardInterrupt:
        logger.info(f"Worker {worker_id} stopped by user")
        raise


@click.command()
@click.option("--url", default=None, help="ComfyUI URL")
@click.option("--worker-id", default=0, type=int, help="Worker ID")
@click.option("--workflow", default=None, help="Workflow template name")
@click.option("--max-jobs", type=int, help="Maximum jobs to process")
def main(url, worker_id, workflow, max_jobs):
    """Run ComfyUI worker."""
    comfy_url = url or os.getenv("COMFYUI_URL", "http://localhost:8188")
    
    orchestrator = NFTBatchOrchestrator()
    
    try:
        run_worker(worker_id, comfy_url, orchestrator, workflow, max_jobs)
    except KeyboardInterrupt:
        print("\nWorker stopped by user")
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        raise


if __name__ == "__main__":
    main()

