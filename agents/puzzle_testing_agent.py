"""
Puzzle Testing Agent
Strands agent for automated puzzle difficulty testing.
"""

from typing import Dict, List, Optional
from langchain.tools import StructuredTool
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import SystemMessage

from agents.tools import PuzzleTestingTools


class PuzzleTestingAgent:
    """Agent for testing puzzles with AI to measure difficulty."""
    
    def __init__(
        self,
        test_model: str = "gpt-4",
        test_provider: str = "openai",
        agent_model: str = "gpt-4",
        temperature: float = 0.7,
        openai_api_key: Optional[str] = None
    ):
        self.tester = PuzzleTestingTools(model=test_model, provider=test_provider)
        
        # Create tools for agent
        self.agent_tools = [
            StructuredTool.from_function(
                func=self.tester.test_single_puzzle,
                name="test_single_puzzle",
                description=(
                    "Test a single puzzle with AI to measure difficulty. "
                    "Returns difficulty score (0-10), solve time, and correctness."
                )
            ),
            StructuredTool.from_function(
                func=self.tester.test_batch_puzzles,
                name="test_batch_puzzles",
                description=(
                    "Test multiple puzzles at once. "
                    "Returns test results with statistics including average difficulty score, "
                    "average solve time, and AI accuracy percentage."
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
                "You are a puzzle difficulty testing assistant. Your role is to:"
                "\n1. Test puzzles with AI models to measure their difficulty"
                "\n2. Analyze solve times and accuracy"
                "\n3. Assign difficulty scores (0-10) based on AI performance"
                "\n4. Generate reports with statistics"
                "\n\nUse the provided tools to test puzzles. "
                "Provide clear analysis of difficulty scores and recommendations."
            )),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])
        
        agent = create_openai_tools_agent(self.llm, self.agent_tools, prompt)
        return AgentExecutor(agent=agent, tools=self.agent_tools, verbose=True)
    
    def test(
        self,
        request: str,
        **kwargs
    ) -> Dict:
        """Test puzzles based on natural language request.
        
        Args:
            request: Natural language request (e.g., "Test these puzzles for difficulty")
            **kwargs: Additional parameters
        
        Returns:
            Agent execution result
        """
        result = self.agent.invoke({"input": request, **kwargs})
        return result
    
    def test_single(
        self,
        puzzle: Dict
    ) -> Dict:
        """Test a single puzzle (direct tool call).
        
        Args:
            puzzle: Puzzle dictionary
        
        Returns:
            Test result
        """
        return self.tester.test_single_puzzle(puzzle)
    
    def test_batch(
        self,
        puzzles: List[Dict],
        output_file: Optional[str] = None
    ) -> Dict:
        """Test a batch of puzzles (direct tool call).
        
        Args:
            puzzles: List of puzzle dictionaries
            output_file: Optional output file
        
        Returns:
            Test results with statistics
        """
        return self.tester.test_batch_puzzles(puzzles, output_file)


if __name__ == "__main__":
    # Example usage
    agent = PuzzleTestingAgent()
    
    # Test a puzzle
    puzzle = {
        "id": "test_001",
        "category": "logic",
        "difficulty": 3,
        "puzzle_text": "If all roses are flowers, and this is a rose, what is it?",
        "solution": "flower",
        "hint": "Think about categories"
    }
    
    result = agent.test_single(puzzle)
    print(f"Difficulty Score: {result.get('difficulty_score')}/10")
    print(f"Solve Time: {result.get('solve_time_seconds')}s")

