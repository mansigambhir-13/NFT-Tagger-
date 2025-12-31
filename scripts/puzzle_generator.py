#!/usr/bin/env python3
"""
Puzzle Generator
Generates puzzles in multiple categories with variable difficulty.
"""

import random
import string
import yaml
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass
import click
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Puzzle:
    """
    Puzzle data structure.
    
    Attributes:
        category: Puzzle category (logic, math, cipher, pattern, riddle)
        difficulty: Difficulty level (1-5)
        puzzle_text: The puzzle question/description
        solution: Correct answer to the puzzle
        hint: Hint to help solve the puzzle
        metadata: Optional additional metadata dictionary
    """
    category: str
    difficulty: int
    puzzle_text: str
    solution: str
    hint: str
    metadata: Optional[Dict] = None
    
    def to_dict(self) -> Dict:
        """
        Convert puzzle to dictionary for JSON serialization.
        
        Returns:
            Dictionary representation of the puzzle with all fields
        """
        result = {
            "category": self.category,
            "difficulty": self.difficulty,
            "puzzle_text": self.puzzle_text,
            "solution": self.solution,
            "hint": self.hint
        }
        if self.metadata:
            result["metadata"] = self.metadata
        return result
    
    def validate(self) -> None:
        """
        Validate puzzle data integrity.
        
        Raises:
            ValueError: If puzzle data is invalid
        """
        valid_categories = ["logic", "math", "cipher", "pattern", "riddle"]
        if self.category not in valid_categories:
            raise ValueError(f"Invalid category: {self.category}")
        
        if not (1 <= self.difficulty <= 5):
            raise ValueError(f"Difficulty must be 1-5, got {self.difficulty}")
        
        if not self.puzzle_text or not self.puzzle_text.strip():
            raise ValueError("Puzzle text cannot be empty")
        
        if not self.solution or not self.solution.strip():
            raise ValueError("Solution cannot be empty")


class PuzzleGenerator:
    """
    Generate puzzles in various categories.
    
    This class handles puzzle generation across multiple categories
    and difficulty levels with proper error handling.
    
    Attributes:
        config: Configuration dictionary loaded from YAML file
        config_path: Path to configuration file
    """
    
    def __init__(self, config_path: str = "config/puzzle_config.yaml"):
        """
        Initialize puzzle generator.
        
        Args:
            config_path: Path to puzzle configuration YAML file
        
        Raises:
            FileNotFoundError: If config file doesn't exist
            yaml.YAMLError: If config file is invalid YAML
        """
        self.config_path = Path(config_path)
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                self.config = yaml.safe_load(f) or {}
        except FileNotFoundError:
            raise FileNotFoundError(f"Config file not found: {config_path}")
        except yaml.YAMLError as e:
            raise yaml.YAMLError(f"Error parsing config file: {e}") from e
    
    def generate_puzzle(
        self,
        category: str,
        difficulty_level: int,
        seed: Optional[int] = None
    ) -> Puzzle:
        """
        Generate a puzzle of specified category and difficulty.
        
        Args:
            category: Puzzle category (logic, math, cipher, pattern, riddle)
            difficulty_level: Difficulty level (1-5)
            seed: Optional random seed for reproducibility
        
        Returns:
            Puzzle object with text, solution, and hint
        
        Raises:
            ValueError: If category or difficulty is invalid
        
        Example:
            >>> generator = PuzzleGenerator()
            >>> puzzle = generator.generate_puzzle("logic", 3)
            >>> print(puzzle.puzzle_text)
        """
        # Validate inputs
        valid_categories = ["logic", "math", "cipher", "pattern", "riddle"]
        if category not in valid_categories:
            raise ValueError(
                f"Invalid category: {category}. "
                f"Must be one of: {', '.join(valid_categories)}"
            )
        
        if not (1 <= difficulty_level <= 5):
            raise ValueError(
                f"Invalid difficulty: {difficulty_level}. Must be between 1 and 5"
            )
        
        # Set random seed if provided
        if seed is not None:
            random.seed(seed)
        
        # Generate puzzle based on category
        category_methods = {
            "logic": self._generate_logic_puzzle,
            "math": self._generate_math_puzzle,
            "cipher": self._generate_cipher_puzzle,
            "pattern": self._generate_pattern_puzzle,
            "riddle": self._generate_riddle_puzzle
        }
        
        method = category_methods[category]
        puzzle = method(difficulty_level)
        puzzle.validate()  # Validate before returning
        return puzzle
    
    def _generate_logic_puzzle(self, difficulty: int) -> Puzzle:
        """
        Generate a logic puzzle.
        
        Args:
            difficulty: Difficulty level (1-5)
        
        Returns:
            Puzzle object with logic puzzle
        """
        if difficulty == 1:
            puzzle_text = "If all roses are flowers, and this is a rose, what is it?"
            solution = "flower"
            hint = "Think about categories"
        elif difficulty == 2:
            puzzle_text = "Alice is taller than Bob. Bob is taller than Charlie. Who is tallest?"
            solution = "Alice"
            hint = "Use transitive reasoning"
        elif difficulty == 3:
            puzzle_text = "In a room with 3 switches and 3 bulbs in another room, you can only enter the bulb room once. How do you determine which switch controls which bulb?"
            solution = "Turn on switch 1 for 5 min, turn off, turn on switch 2, enter room. Hot+off=1, Hot+on=2, Cold+on=3"
            hint = "Use heat as an indicator"
        elif difficulty == 4:
            puzzle_text = "Five people sit around a table. A sits next to B but not C. D sits opposite E. If C sits to the left of A, who sits to the right of E?"
            solution = "B"
            hint = "Draw a diagram and work through constraints"
        else:  # difficulty 5
            puzzle_text = "There are 12 coins, one is fake (lighter or heavier). Using a balance scale only 3 times, find the fake coin and determine if it's lighter or heavier."
            solution = "Divide into 3 groups of 4. Weigh groups 1 vs 2. If equal, fake in group 3. If not, fake in lighter/heavier group. Continue with 3-way split."
            hint = "Use divide and conquer strategy"
        
        return Puzzle(
            category="logic",
            difficulty=difficulty,
            puzzle_text=puzzle_text,
            solution=solution,
            hint=hint
        )
    
    def _generate_math_puzzle(self, difficulty: int) -> Puzzle:
        """
        Generate a math puzzle.
        
        Args:
            difficulty: Difficulty level (1-5)
        
        Returns:
            Puzzle object with math problem
        """
        if difficulty == 1:
            a, b = random.randint(1, 10), random.randint(1, 10)
            puzzle_text = f"What is {a} + {b}?"
            solution = str(a + b)
            hint = "Simple addition"
        elif difficulty == 2:
            a, b = random.randint(10, 50), random.randint(1, 10)
            puzzle_text = f"What is {a} × {b}?"
            solution = str(a * b)
            hint = "Multiplication"
        elif difficulty == 3:
            # Quadratic equation
            x1, x2 = random.randint(1, 10), random.randint(1, 10)
            a = 1
            b = -(x1 + x2)
            c = x1 * x2
            puzzle_text = f"Solve: x² + {b}x + {c} = 0"
            solution = f"x = {x1} or x = {x2}"
            hint = "Factor or use quadratic formula"
        elif difficulty == 4:
            # System of equations
            x, y = random.randint(1, 10), random.randint(1, 10)
            a1, b1 = random.randint(1, 5), random.randint(1, 5)
            a2, b2 = random.randint(1, 5), random.randint(1, 5)
            c1 = a1 * x + b1 * y
            c2 = a2 * x + b2 * y
            puzzle_text = f"Solve: {a1}x + {b1}y = {c1}, {a2}x + {b2}y = {c2}"
            solution = f"x = {x}, y = {y}"
            hint = "Use substitution or elimination"
        else:  # difficulty 5
            # Complex number problem
            puzzle_text = "Find all complex solutions to: z³ = 8i"
            solution = "z = 2i, z = -√3 - i, z = √3 - i"
            hint = "Use De Moivre's theorem or polar form"
        
        return Puzzle(
            category="math",
            difficulty=difficulty,
            puzzle_text=puzzle_text,
            solution=solution,
            hint=hint
        )
    
    def _generate_cipher_puzzle(self, difficulty: int) -> Puzzle:
        """
        Generate a cipher puzzle.
        
        Args:
            difficulty: Difficulty level (1-5)
        
        Returns:
            Puzzle object with cipher challenge
        """
        plaintext = "SECRET MESSAGE"
        
        if difficulty == 1:
            # Caesar cipher, shift = 3
            shift = 3
            ciphertext = self._caesar_cipher(plaintext, shift)
            puzzle_text = f"Decode this Caesar cipher: {ciphertext}"
            solution = plaintext
            hint = "Shift each letter by 3 positions"
        elif difficulty == 2:
            # Caesar cipher, unknown shift
            shift = random.randint(1, 25)
            ciphertext = self._caesar_cipher(plaintext, shift)
            puzzle_text = f"Decode this Caesar cipher: {ciphertext}"
            solution = plaintext
            hint = "Try different shifts, look for common words"
        elif difficulty == 3:
            # Substitution cipher
            ciphertext = self._substitution_cipher(plaintext)
            puzzle_text = f"Decode this substitution cipher: {ciphertext}"
            solution = plaintext
            hint = "Look for letter frequency patterns (E, T, A are common)"
        elif difficulty == 4:
            # Vigenère cipher
            key = "KEY"
            ciphertext = self._vigenere_cipher(plaintext, key)
            puzzle_text = f"Decode this Vigenère cipher: {ciphertext} (Hint: 3-letter key)"
            solution = plaintext
            hint = "Use repeating key pattern, try common 3-letter words"
        else:  # difficulty 5
            # Rail fence cipher
            rails = 3
            ciphertext = self._rail_fence_cipher(plaintext, rails)
            puzzle_text = f"Decode this rail fence cipher: {ciphertext} (3 rails)"
            solution = plaintext
            hint = "Write letters in zigzag pattern across 3 rows"
        
        return Puzzle(
            category="cipher",
            difficulty=difficulty,
            puzzle_text=puzzle_text,
            solution=solution,
            hint=hint
        )
    
    def _generate_pattern_puzzle(self, difficulty: int) -> Puzzle:
        """
        Generate a pattern recognition puzzle.
        
        Args:
            difficulty: Difficulty level (1-5)
        
        Returns:
            Puzzle object with pattern challenge
        """
        if difficulty == 1:
            sequence = [2, 4, 6, 8, 10]
            puzzle_text = f"What comes next: {', '.join(map(str, sequence))}?"
            solution = "12"
            hint = "Add 2 each time"
        elif difficulty == 2:
            sequence = [1, 4, 9, 16, 25]
            puzzle_text = f"What comes next: {', '.join(map(str, sequence))}?"
            solution = "36"
            hint = "Perfect squares"
        elif difficulty == 3:
            sequence = [1, 1, 2, 3, 5]
            puzzle_text = f"What comes next: {', '.join(map(str, sequence))}?"
            solution = "8"
            hint = "Fibonacci sequence"
        elif difficulty == 4:
            puzzle_text = "Complete the pattern: 1 2 3 | 4 5 6 | 7 8 ?"
            solution = "9"
            hint = "Sequential numbers in rows"
        else:  # difficulty 5
            puzzle_text = "Pattern: A=1, B=2, C=3... Z=26. What word has value 100?"
            solution = "JAZZ"
            hint = "J(10) + A(1) + Z(26) + Z(26) = 63... try different combinations"
        
        return Puzzle(
            category="pattern",
            difficulty=difficulty,
            puzzle_text=puzzle_text,
            solution=solution,
            hint=hint
        )
    
    def _generate_riddle_puzzle(self, difficulty: int) -> Puzzle:
        """
        Generate a riddle puzzle.
        
        Args:
            difficulty: Difficulty level (1-5)
        
        Returns:
            Puzzle object with riddle
        """
        riddles = {
            1: {
                "text": "I speak without a mouth and hear without ears. I have no body, but I come alive with wind. What am I?",
                "solution": "Echo",
                "hint": "Sound reflection"
            },
            2: {
                "text": "The more you take, the more you leave behind. What am I?",
                "solution": "Footsteps",
                "hint": "Think about walking"
            },
            3: {
                "text": "I have cities, but no houses. I have mountains, but no trees. I have water, but no fish. What am I?",
                "solution": "Map",
                "hint": "Representation of places"
            },
            4: {
                "text": "A man walks into a bar and asks the bartender for a glass of water. The bartender pulls out a gun. The man says 'thank you' and leaves. Why?",
                "solution": "The man had hiccups. The gun scared him, curing the hiccups.",
                "hint": "Think about unexpected cures"
            },
            5: {
                "text": "You are in a room with 3 switches. One controls a light bulb in another room. You can only enter that room once. How do you determine which switch controls the light?",
                "solution": "Turn on switch 1 for 5 minutes, turn it off. Turn on switch 2. Enter room. If bulb is on, it's switch 2. If off but warm, it's switch 1. If off and cold, it's switch 3.",
                "hint": "Use heat as an indicator"
            }
        }
        
        riddle = riddles.get(difficulty, riddles[1])
        return Puzzle(
            category="riddle",
            difficulty=difficulty,
            puzzle_text=riddle["text"],
            solution=riddle["solution"],
            hint=riddle["hint"]
        )
    
    # Cipher helper methods
    def _caesar_cipher(self, text: str, shift: int) -> str:
        """
        Encrypt text using Caesar cipher.
        
        Args:
            text: Text to encrypt
            shift: Shift amount (0-25)
        
        Returns:
            Encrypted text
        """
        result = []
        for char in text.upper():
            if char.isalpha():
                shifted = chr((ord(char) - ord('A') + shift) % 26 + ord('A'))
                result.append(shifted)
            else:
                result.append(char)
        return ''.join(result)
    
    def _substitution_cipher(self, text: str) -> str:
        """
        Encrypt text using substitution cipher.
        
        Args:
            text: Text to encrypt
        
        Returns:
            Encrypted text with shuffled alphabet
        """
        alphabet = list(string.ascii_uppercase)
        shuffled = alphabet.copy()
        random.shuffle(shuffled)
        mapping = dict(zip(alphabet, shuffled))
        
        result = []
        for char in text.upper():
            if char.isalpha():
                result.append(mapping[char])
            else:
                result.append(char)
        return ''.join(result)
    
    def _vigenere_cipher(self, text: str, key: str) -> str:
        """
        Encrypt text using Vigenère cipher.
        
        Args:
            text: Text to encrypt
            key: Encryption key
        
        Returns:
            Encrypted text
        """
        result = []
        key = key.upper()
        key_index = 0
        for char in text.upper():
            if char.isalpha():
                shift = ord(key[key_index % len(key)]) - ord('A')
                encrypted = chr((ord(char) - ord('A') + shift) % 26 + ord('A'))
                result.append(encrypted)
                key_index += 1
            else:
                result.append(char)
        return ''.join(result)
    
    def _rail_fence_cipher(self, text: str, rails: int) -> str:
        """
        Encrypt text using rail fence cipher.
        
        Args:
            text: Text to encrypt
            rails: Number of rails (rows)
        
        Returns:
            Encrypted text
        """
        text = text.replace(' ', '')
        fence = [[] for _ in range(rails)]
        rail = 0
        direction = 1
        
        for char in text:
            fence[rail].append(char)
            rail += direction
            if rail == 0 or rail == rails - 1:
                direction = -direction
        
        return ''.join(''.join(row) for row in fence)


@click.command()
@click.option("--category", "-c", 
              type=click.Choice(["logic", "math", "cipher", "pattern", "riddle"]),
              default="logic", help="Puzzle category")
@click.option("--difficulty", "-d", type=int, default=3, help="Difficulty level (1-5)")
@click.option("--count", "-n", type=int, default=1, help="Number of puzzles to generate")
@click.option("--output", "-o", default=None, help="Output JSON file")
@click.option("--seed", "-s", type=int, default=None, help="Random seed")
def main(category, difficulty, count, output, seed):
    """Generate puzzles."""
    generator = PuzzleGenerator()
    
    puzzles = []
    for i in range(count):
        puzzle = generator.generate_puzzle(category, difficulty, seed)
        puzzles.append(puzzle.to_dict())
    
    # Output
    if output:
        import json
        output_path = Path(output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(puzzles, f, indent=2)
        click.echo(f"✓ Generated {count} puzzles, saved to {output}")
    else:
        import json
        click.echo(json.dumps(puzzles, indent=2))
    
    # Show sample
    if puzzles:
        click.echo(f"\nSample puzzle:")
        click.echo(f"  Category: {puzzles[0]['category']}")
        click.echo(f"  Difficulty: {puzzles[0]['difficulty']}")
        click.echo(f"  Puzzle: {puzzles[0]['puzzle_text'][:80]}...")


if __name__ == "__main__":
    main()

