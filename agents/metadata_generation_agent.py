"""
Metadata Generation Agent
Strands agent for automated NFT metadata generation.
"""

from typing import Dict, List, Optional
from langchain.tools import StructuredTool
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import SystemMessage

from agents.tools import MetadataGenerationTools


class MetadataGenerationAgent:
    """Agent for generating NFT metadata automatically."""
    
    def __init__(
        self,
        collection_name: str = "CyberKeycards",
        base_uri: str = "https://yourproject.com/nft",
        model: str = "gpt-4",
        temperature: float = 0.7,
        openai_api_key: Optional[str] = None
    ):
        self.tools = MetadataGenerationTools(collection_name, base_uri)
        
        # Create tools for agent
        self.agent_tools = [
            StructuredTool.from_function(
                func=self.tools.generate_metadata,
                name="generate_metadata",
                description=(
                    "Generate ERC-721 compliant metadata for a single NFT. "
                    "Takes token_id, puzzle data, and optional difficulty score. "
                    "Returns metadata with name, description, attributes, and properties."
                )
            ),
            StructuredTool.from_function(
                func=self.tools.generate_batch_metadata,
                name="generate_batch_metadata",
                description=(
                    "Generate metadata for multiple NFTs at once. "
                    "Takes list of puzzles, optional difficulty scores, and starting token_id. "
                    "Returns list of metadata with summary."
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
                "You are an NFT metadata generation assistant. Your role is to:"
                "\n1. Generate ERC-721 compliant metadata for puzzle-based NFTs"
                "\n2. Assign appropriate traits (Faction, Tier, Perk) based on puzzle data"
                "\n3. Create engaging lore descriptions"
                "\n4. Ensure metadata follows NFT standards"
                "\n\nUse the provided tools to generate metadata. "
                "Provide clear summaries of generated metadata."
            )),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])
        
        agent = create_openai_tools_agent(self.llm, self.agent_tools, prompt)
        return AgentExecutor(agent=agent, tools=self.agent_tools, verbose=True)
    
    def generate(
        self,
        request: str,
        **kwargs
    ) -> Dict:
        """Generate metadata based on natural language request.
        
        Args:
            request: Natural language request
            **kwargs: Additional parameters
        
        Returns:
            Agent execution result
        """
        result = self.agent.invoke({"input": request, **kwargs})
        return result
    
    def generate_single(
        self,
        token_id: int,
        puzzle: Dict,
        difficulty_score: Optional[float] = None
    ) -> Dict:
        """Generate metadata for a single NFT (direct tool call).
        
        Args:
            token_id: Token ID
            puzzle: Puzzle dictionary
            difficulty_score: Optional difficulty score
        
        Returns:
            Metadata dictionary
        """
        return self.tools.generate_metadata(token_id, puzzle, difficulty_score)
    
    def generate_batch(
        self,
        puzzles: List[Dict],
        difficulty_scores: Optional[Dict[str, float]] = None,
        start_token_id: int = 1,
        output_dir: Optional[str] = None
    ) -> Dict:
        """Generate metadata for a batch (direct tool call).
        
        Args:
            puzzles: List of puzzles
            difficulty_scores: Optional difficulty scores
            start_token_id: Starting token ID
            output_dir: Output directory
        
        Returns:
            Batch generation result
        """
        return self.tools.generate_batch_metadata(
            puzzles, difficulty_scores, start_token_id, output_dir
        )


if __name__ == "__main__":
    # Example usage
    agent = MetadataGenerationAgent()
    
    puzzle = {
        "id": "puzzle_00001",
        "category": "logic",
        "difficulty": 3,
        "puzzle_text": "Test puzzle",
        "solution": "answer",
        "hint": "hint"
    }
    
    metadata = agent.generate_single(1, puzzle, difficulty_score=7.5)
    print(f"Generated: {metadata['name']}")
    print(f"Faction: {metadata['attributes'][0]['value']}")

