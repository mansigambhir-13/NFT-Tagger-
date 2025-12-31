"""
NFT Orchestrator Agent
Main Strands agent that orchestrates the entire pipeline.
"""

from typing import Dict, List, Optional
from langchain.tools import StructuredTool
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import SystemMessage

from agents.puzzle_generation_agent import PuzzleGenerationAgent
from agents.puzzle_testing_agent import PuzzleTestingAgent
from agents.metadata_generation_agent import MetadataGenerationAgent
from agents.art_generation_agent import ArtGenerationAgent


class NFTOrchestratorAgent:
    """Main orchestrator agent that coordinates all pipeline steps."""
    
    def __init__(
        self,
        collection_name: str = "CyberKeycards",
        base_uri: str = "https://yourproject.com/nft",
        model: str = "gpt-4",
        temperature: float = 0.7,
        openai_api_key: Optional[str] = None
    ):
        # Initialize sub-agents
        self.puzzle_agent = PuzzleGenerationAgent(openai_api_key=openai_api_key)
        self.testing_agent = PuzzleTestingAgent(openai_api_key=openai_api_key)
        self.metadata_agent = MetadataGenerationAgent(
            collection_name=collection_name,
            base_uri=base_uri,
            openai_api_key=openai_api_key
        )
        self.art_agent = ArtGenerationAgent(openai_api_key=openai_api_key)
        
        # Create orchestration tools
        self.agent_tools = [
            StructuredTool.from_function(
                func=self._generate_puzzles,
                name="generate_puzzles",
                description=(
                    "Generate puzzles for the NFT collection. "
                    "Specify count, categories, and difficulty distribution."
                )
            ),
            StructuredTool.from_function(
                func=self._test_puzzles,
                name="test_puzzles",
                description=(
                    "Test puzzles with AI to measure difficulty scores. "
                    "Takes puzzle data and returns difficulty scores."
                )
            ),
            StructuredTool.from_function(
                func=self._generate_metadata,
                name="generate_metadata",
                description=(
                    "Generate NFT metadata from puzzles and difficulty scores. "
                    "Creates ERC-721 compliant metadata with traits and lore."
                )
            ),
            StructuredTool.from_function(
                func=self._generate_art,
                name="generate_art",
                description=(
                    "Generate art for NFTs from metadata. "
                    "Creates visual assets matching metadata traits."
                )
            ),
            StructuredTool.from_function(
                func=self._run_full_pipeline,
                name="run_full_pipeline",
                description=(
                    "Run the complete NFT generation pipeline: "
                    "1. Generate puzzles, 2. Test difficulty, 3. Generate metadata, 4. Generate art (optional)"
                )
            )
        ]
        
        # Initialize LLM
        api_key = openai_api_key or self._get_api_key()
        self.llm = ChatOpenAI(
            model=model,
            temperature=temperature,
            api_key=api_key
        )
        
        # Create agent
        self.agent = self._create_agent()
    
    def _get_api_key(self) -> str:
        """Get OpenAI API key from environment."""
        import os
        from dotenv import load_dotenv
        load_dotenv()
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment")
        return api_key
    
    def _create_agent(self):
        """Create the agent executor."""
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content=(
                "You are the NFT Pipeline Orchestrator. Your role is to coordinate the entire "
                "puzzle-based NFT generation process:\n\n"
                "1. Generate puzzles in various categories and difficulties\n"
                "2. Test puzzles with AI to measure difficulty scores\n"
                "3. Generate ERC-721 compliant metadata with traits and lore\n"
                "4. Optionally generate art assets\n\n"
                "You can run individual steps or the complete pipeline. "
                "Always provide clear progress updates and summaries."
            )),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])
        
        agent = create_openai_tools_agent(self.llm, self.agent_tools, prompt)
        return AgentExecutor(agent=agent, tools=self.agent_tools, verbose=True)
    
    def _generate_puzzles(
        self,
        count: int,
        categories: Optional[List[str]] = None,
        difficulty_distribution: Optional[Dict[int, float]] = None,
        output_file: Optional[str] = None
    ) -> Dict:
        """Tool: Generate puzzles."""
        return self.puzzle_agent.generate_batch(
            count, categories, difficulty_distribution, output_file
        )
    
    def _test_puzzles(
        self,
        puzzles: List[Dict],
        output_file: Optional[str] = None
    ) -> Dict:
        """Tool: Test puzzles."""
        return self.testing_agent.test_batch(puzzles, output_file)
    
    def _generate_metadata(
        self,
        puzzles: List[Dict],
        difficulty_scores: Optional[Dict[str, float]] = None,
        start_token_id: int = 1,
        output_dir: Optional[str] = None
    ) -> Dict:
        """Tool: Generate metadata."""
        return self.metadata_agent.generate_batch(
            puzzles, difficulty_scores, start_token_id, output_dir
        )
    
    def _generate_art(
        self,
        metadata_list: List[Dict],
        use_local: bool = False
    ) -> Dict:
        """Tool: Generate art."""
        return self.art_agent.generate_batch(metadata_list, use_local)
    
    def _run_full_pipeline(
        self,
        puzzle_count: int,
        categories: Optional[List[str]] = None,
        difficulty_distribution: Optional[Dict[int, float]] = None,
        start_token_id: int = 1,
        generate_art: bool = False,
        use_local_art: bool = False
    ) -> Dict:
        """Tool: Run complete pipeline."""
        # Step 1: Generate puzzles
        puzzle_result = self.puzzle_agent.generate_batch(
            puzzle_count, categories, difficulty_distribution
        )
        puzzles = puzzle_result["puzzles"]
        
        # Step 2: Test puzzles
        test_result = self.testing_agent.test_batch(puzzles)
        difficulty_scores = {
            r.get("puzzle_id"): r.get("difficulty_score")
            for r in test_result["results"]
            if r.get("status") == "success"
        }
        
        # Step 3: Generate metadata
        metadata_result = self.metadata_agent.generate_batch(
            puzzles, difficulty_scores, start_token_id
        )
        metadata_list = metadata_result["metadata"]
        
        # Step 4: Generate art (optional)
        art_result = None
        if generate_art:
            art_result = self.art_agent.generate_batch(metadata_list, use_local_art)
        
        return {
            "puzzles": puzzle_result,
            "testing": test_result,
            "metadata": metadata_result,
            "art": art_result,
            "summary": {
                "puzzles_generated": len(puzzles),
                "puzzles_tested": test_result["statistics"]["total"],
                "metadata_generated": len(metadata_list),
                "art_generated": art_result["successful"] if art_result else 0
            }
        }
    
    def execute(
        self,
        request: str,
        **kwargs
    ) -> Dict:
        """Execute orchestration based on natural language request.
        
        Args:
            request: Natural language request
            **kwargs: Additional parameters
        
        Returns:
            Agent execution result
        """
        result = self.agent.invoke({"input": request, **kwargs})
        return result
    
    def run_pipeline(
        self,
        puzzle_count: int,
        categories: Optional[List[str]] = None,
        difficulty_distribution: Optional[Dict[int, float]] = None,
        start_token_id: int = 1,
        generate_art: bool = False,
        use_local_art: bool = False
    ) -> Dict:
        """Run the complete pipeline (direct method).
        
        Args:
            puzzle_count: Number of puzzles to generate
            categories: List of categories
            difficulty_distribution: Difficulty distribution
            start_token_id: Starting token ID
            generate_art: Whether to generate art
            use_local_art: Use local model for art
        
        Returns:
            Complete pipeline result
        """
        return self._run_full_pipeline(
            puzzle_count,
            categories,
            difficulty_distribution,
            start_token_id,
            generate_art,
            use_local_art
        )


if __name__ == "__main__":
    # Example usage
    orchestrator = NFTOrchestratorAgent()
    
    # Natural language request
    result = orchestrator.execute(
        "Generate 100 puzzles, test them, create metadata, and generate art"
    )
    print(result["output"])
    
    # Direct pipeline execution
    result = orchestrator.run_pipeline(
        puzzle_count=100,
        categories=["logic", "math", "cipher"],
        generate_art=False
    )
    print(f"Generated {result['summary']['puzzles_generated']} puzzles")
    print(f"Created {result['summary']['metadata_generated']} metadata files")

