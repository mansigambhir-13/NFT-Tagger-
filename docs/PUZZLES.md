# Puzzle Generation Guide

Complete guide to generating and testing puzzles for the NFT collection.

## Puzzle Categories

### Logic Puzzles
Reasoning-based puzzles requiring logical deduction.

**Difficulty Levels:**
- 1: Simple categorical reasoning
- 2: Transitive relationships
- 3: Multi-step logic problems
- 4: Constraint satisfaction
- 5: Complex logical systems

### Math Puzzles
Mathematical problems of varying complexity.

**Difficulty Levels:**
- 1: Basic arithmetic
- 2: Multiplication/division
- 3: Algebraic equations
- 4: Systems of equations
- 5: Advanced mathematics (complex numbers, calculus)

### Cipher Puzzles
Code-breaking and encryption challenges.

**Difficulty Levels:**
- 1: Caesar cipher (known shift)
- 2: Caesar cipher (unknown shift)
- 3: Substitution cipher
- 4: Vigenère cipher
- 5: Rail fence cipher

### Pattern Puzzles
Pattern recognition and sequence completion.

**Difficulty Levels:**
- 1: Simple arithmetic sequences
- 2: Geometric sequences
- 3: Fibonacci-like patterns
- 4: Matrix patterns
- 5: Complex pattern systems

### Riddle Puzzles
Wordplay and lateral thinking challenges.

**Difficulty Levels:**
- 1: Simple wordplay
- 2: Common riddles
- 3: Logic-based riddles
- 4: Story-based puzzles
- 5: Complex multi-step riddles

## Generating Puzzles

### Single Puzzle

```bash
python scripts/puzzle_generator.py --category logic --difficulty 3
```

### Batch Generation

```bash
python scripts/puzzle_batch_generator.py --count 1000 --output-dir data/puzzles
```

### Custom Distribution

```bash
python scripts/puzzle_batch_generator.py \
  --count 1000 \
  --difficulty-dist "1:10,2:20,3:40,4:20,5:10" \
  --categories "logic,math,cipher"
```

## Testing Difficulty

### Basic Testing

```bash
python scripts/puzzle_tester.py --puzzle-file data/puzzles/batch_001.json
```

### Using Different Models

```bash
# GPT-4 (default)
python scripts/puzzle_tester.py --puzzle-file data/puzzles/batch_001.json --model gpt-4

# GPT-3.5 (faster, cheaper)
python scripts/puzzle_tester.py --puzzle-file data/puzzles/batch_001.json --model gpt-3.5-turbo

# Claude (Anthropic)
python scripts/puzzle_tester.py \
  --puzzle-file data/puzzles/batch_001.json \
  --provider anthropic \
  --model claude-3-opus
```

## Difficulty Scoring

The AI tester assigns a difficulty score (0-10) based on:

1. **Base Difficulty**: Puzzle's declared difficulty level (1-5 maps to 2-10)
2. **AI Performance**: 
   - If AI fails: +2 to difficulty
   - If AI solves quickly (<10s): -1 to difficulty
   - If AI takes long (>30s): +1 to difficulty
3. **Category Complexity**: Some categories are inherently harder

### Score Interpretation

- **0-3**: Very Easy - AI solves instantly
- **4-6**: Medium - AI solves with some effort
- **7-8**: Hard - AI struggles or fails
- **9-10**: Expert - AI consistently fails

## Integration with Metadata

Difficulty scores are used to:

1. **Assign Tiers**: Higher scores → Higher tiers (Gold, Platinum, Diamond)
2. **Select Perks**: Better tiers get better perks
3. **Faction Assignment**: Category determines faction

## Best Practices

1. **Test Before Production**: Always run difficulty testing before generating metadata
2. **Balance Distribution**: Use difficulty distribution to ensure variety
3. **Category Diversity**: Generate puzzles across all categories
4. **Validate Solutions**: Manually verify a sample of generated puzzles
5. **Monitor AI Performance**: Track which puzzles AI struggles with

## Troubleshooting

### AI Solves Everything Too Fast

- Increase puzzle complexity
- Use harder categories (logic, pattern)
- Add more constraints

### AI Fails Everything

- Check puzzle clarity
- Verify solutions are correct
- Reduce difficulty level

### Inconsistent Scores

- Test with multiple models
- Run multiple test passes
- Average scores for reliability

