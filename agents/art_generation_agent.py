"""
Art Generation Agent (Optional)
Strands agent for automated art generation.
"""

from typing import Dict, List, Optional
from langchain.tools import StructuredTool
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import SystemMessage

from agents.tools import ArtGenerationTools


class ArtGenerationAgent:
    """Agent for generating NFT art automatically (optional)."""
    
    def __init__(
        self,
        model: str = "stabilityai/stable-diffusion-xl-base-1.0",
        output_dir: str = "./data/art",
        agent_model: str = "gpt-4",
        temperature: float = 0.7,
        openai_api_key: Optional[str] = None
    ):
        self.tools = ArtGenerationTools(model=model, output_dir=output_dir)
        
        # Create tools for agent
        self.agent_tools = [
            StructuredTool.from_function(
                func=self.tools.generate_art_prompt,
                name="generate_art_prompt",
                description=(
                    "Generate an art prompt from NFT metadata. "
                    "Creates a detailed prompt for image generation based on traits."
                )
            ),
            StructuredTool.from_function(
                func=self.tools.generate_single_art,
                name="generate_single_art",
                description=(
                    "Generate art for a single NFT. "
                    "Takes metadata and token_id. "
                    "Returns path to generated image if successful."
                )
            ),
            StructuredTool.from_function(
                func=self.tools.generate_batch_art,
                name="generate_batch_art",
                description=(
                    "Generate art for multiple NFTs at once. "
                    "Returns results with success/failure status for each."
                )
            )
        ]
        
        # Initialize LLM
        api_key = openai_api_key or self._get_api_key()
        self.llm = ChatOpenAI(
            model=agent_model,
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
                "You are an NFT art generation assistant. Your role is to:"
                "\n1. Generate art prompts from NFT metadata"
                "\n2. Create consistent visual style for keycard NFTs"
                "\n3. Batch generate art for multiple NFTs"
                "\n4. Ensure art matches metadata traits (faction, tier, etc.)"
                "\n\nUse the provided tools to generate art. "
                "Provide clear summaries of generation progress."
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
        """Generate art based on natural language request.
        
        Args:
            request: Natural language request
            **kwargs: Additional parameters
        
        Returns:
            Agent execution result
        """
        result = self.agent.invoke({"input": request, **kwargs})
        return result
    
    def generate_prompt(
        self,
        metadata: Dict
    ) -> str:
        """Generate art prompt from metadata (direct tool call).
        
        Args:
            metadata: NFT metadata dictionary
        
        Returns:
            Art prompt string
        """
        return self.tools.generate_art_prompt(metadata)
    
    def generate_single(
        self,
        metadata: Dict,
        token_id: int,
        use_local: bool = False
    ) -> Dict:
        """Generate art for a single NFT (direct tool call).
        
        Args:
            metadata: NFT metadata
            token_id: Token ID
            use_local: Use local model
        
        Returns:
            Generation result
        """
        return self.tools.generate_single_art(metadata, token_id, use_local)
    
    def generate_batch(
        self,
        metadata_list: List[Dict],
        use_local: bool = False
    ) -> Dict:
        """Generate art for a batch (direct tool call).
        
        Args:
            metadata_list: List of metadata dictionaries
            use_local: Use local model
        
        Returns:
            Batch generation result
        """
        return self.tools.generate_batch_art(metadata_list, use_local)

