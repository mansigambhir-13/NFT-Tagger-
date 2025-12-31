"""
Puzzle Generation Agent
Strands agent for automated puzzle generation.
"""

from typing import Dict, List, Optional
from langchain.tools import StructuredTool
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import SystemMessage

from agents.tools import PuzzleGenerationTools


class PuzzleGenerationAgent:
    """
    Agent for generating puzzles automatically.
    
    This agent uses LangChain to provide natural language interface
    for puzzle generation with automated tool selection.
    """
    
    def __init__(
        self,
        model: str = "gpt-4",
        temperature: float = 0.7,
        openai_api_key: Optional[str] = None
    ) -> None:
        """
        Initialize puzzle generation agent.
        
        Args:
            model: OpenAI model to use (gpt-4, gpt-3.5-turbo, etc.)
            temperature: Model temperature (0.0-1.0)
            openai_api_key: Optional API key (uses env var if not provided)
        
        Raises:
            ValueError: If API key not found
            ImportError: If required packages not installed
        """
        self.tools = PuzzleGenerationTools()
        
        # Create tools for agent
        self.agent_tools = [
            StructuredTool.from_function(
                func=self.tools.generate_single_puzzle,
                name="generate_single_puzzle",
                description=(
                    "Generate a single puzzle in a specific category and difficulty. "
                    "Categories: logic, math, cipher, pattern, riddle. "
                    "Difficulty: 1-5 (1=easy, 5=master). "
                    "Returns puzzle with text, solution, and hint."
                )
            ),
            StructuredTool.from_function(
                func=self.tools.generate_batch_puzzles,
                name="generate_batch_puzzles",
                description=(
                    "Generate multiple puzzles at once. "
                    "Can specify categories, difficulty distribution, and output file. "
                    "Returns list of puzzles with summary statistics."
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
        """
        Get OpenAI API key from environment.
        
        Returns:
            API key string
        
        Raises:
            ValueError: If API key not found in environment
        """
        import os
        from dotenv import load_dotenv
        load_dotenv()
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment")
        return api_key
    
    def _create_agent(self) -> AgentExecutor:
        """
        Create the agent executor.
        
        Returns:
            Configured AgentExecutor instance
        """
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content=(
                "You are a puzzle generation assistant. Your role is to:"
                "\n1. Generate puzzles in various categories (logic, math, cipher, pattern, riddle)"
                "\n2. Create puzzles with appropriate difficulty levels (1-5)"
                "\n3. Ensure puzzles are solvable and have clear solutions"
                "\n4. Generate batches of puzzles when requested"
                "\n\nAlways use the provided tools to generate puzzles. "
                "Provide clear summaries of what was generated."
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
    ) -> Dict[str, any]:
        """
        Generate puzzles based on natural language request.
        
        Args:
            request: Natural language request (e.g., "Generate 100 logic puzzles")
            **kwargs: Additional parameters for agent execution
        
        Returns:
            Dictionary with agent execution result including output and intermediate steps
        
        Raises:
            Exception: If agent execution fails
        """
        result = self.agent.invoke({"input": request, **kwargs})
        return result
    
    def generate_single(
        self,
        category: str,
        difficulty: int,
        seed: Optional[int] = None
    ) -> Dict[str, any]:
        """
        Generate a single puzzle (direct tool call).
        
        Args:
            category: Puzzle category (logic, math, cipher, pattern, riddle)
            difficulty: Difficulty level (1-5)
            seed: Optional random seed for reproducibility
        
        Returns:
            Dictionary with puzzle data
        
        Raises:
            ValueError: If category or difficulty is invalid
        """
        return self.tools.generate_single_puzzle(category, difficulty, seed)
    
    def generate_batch(
        self,
        count: int,
        categories: Optional[List[str]] = None,
        difficulty_distribution: Optional[Dict[int, float]] = None,
        output_file: Optional[str] = None
    ) -> Dict[str, any]:
        """
        Generate a batch of puzzles (direct tool call).
        
        Args:
            count: Number of puzzles to generate
            categories: Optional list of categories (default: all)
            difficulty_distribution: Optional difficulty distribution dict
            output_file: Optional output JSON file path
        
        Returns:
            Dictionary with generated puzzles and summary statistics
        
        Raises:
            ValueError: If parameters are invalid
            OSError: If file cannot be written
        """
        return self.tools.generate_batch_puzzles(
            count, categories, difficulty_distribution, output_file
        )


if __name__ == "__main__":
    # Example usage
    agent = PuzzleGenerationAgent()
    
    # Natural language request
    result = agent.generate(
        "Generate 10 logic puzzles with difficulty level 3"
    )
    print(result["output"])
    
    # Direct tool call
    puzzle = agent.generate_single("cipher", 4)
    print(f"Generated: {puzzle['puzzle_text'][:50]}...")

