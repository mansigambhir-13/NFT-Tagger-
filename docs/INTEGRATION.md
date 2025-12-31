# Integration Guide

Complete guide for integrating the NFT pipeline with backend, blockchain, and frontend systems.

## Overview

This guide explains how other developers can integrate your AI-generated assets into their systems.

## Integration Points

### 1. Backend Integration

#### Puzzle Data Format

Backend developers receive puzzle JSON files:

```json
{
  "id": "puzzle_00001",
  "category": "logic",
  "difficulty": 3,
  "puzzle_text": "Solve this logic puzzle...",
  "solution": "ANSWER",
  "hint": "Think about constraints"
}
```

#### API Endpoints (Backend Should Implement)

```python
# Example backend endpoint structure
POST /api/puzzles/select
{
  "puzzle_id": "puzzle_00001",
  "user_id": "user_123"
}

GET /api/puzzles/{puzzle_id}
# Returns puzzle data

POST /api/puzzles/{puzzle_id}/submit
{
  "user_id": "user_123",
  "answer": "ANSWER"
}
```

#### Integration Steps

1. **Load Puzzle Files**
   ```python
   import json
   
   with open('data/puzzles/batch_001.json', 'r') as f:
       puzzles = json.load(f)
   
   # Store in database
   for puzzle in puzzles:
       db.puzzles.insert(puzzle)
   ```

2. **Select Puzzles for Users**
   ```python
   # Backend logic to select appropriate puzzles
   def select_puzzle(user_level, preferences):
       available = db.puzzles.find({
           "difficulty": {"$lte": user_level},
           "category": {"$in": preferences}
       })
       return random.choice(available)
   ```

3. **Validate Solutions**
   ```python
   def check_solution(puzzle_id, user_answer):
       puzzle = db.puzzles.find_one({"id": puzzle_id})
       return puzzle["solution"].upper() == user_answer.upper()
   ```

---

### 2. Blockchain Integration

#### Metadata Format

Blockchain developers receive ERC-721 compliant metadata:

```json
{
  "name": "CyberKeycards #0001",
  "description": "A legendary artifact from the Logic Lords...",
  "image": "ipfs://QmXXX...",
  "external_url": "https://yourproject.com/nft/1",
  "attributes": [
    {"trait_type": "Faction", "value": "Logic Lords"},
    {"trait_type": "Tier", "value": "Gold"},
    {"trait_type": "Difficulty", "value": 3}
  ],
  "properties": {
    "puzzle_id": "puzzle_00001",
    "faction": "Logic Lords",
    "tier": "Gold"
  }
}
```

#### Smart Contract Integration

```solidity
// Example Solidity contract structure
contract CyberKeycards is ERC721 {
    struct NFTMetadata {
        string puzzleId;
        string faction;
        string tier;
        uint256 difficulty;
    }
    
    mapping(uint256 => NFTMetadata) public nftMetadata;
    
    function mint(
        address to,
        uint256 tokenId,
        string memory puzzleId,
        string memory faction,
        string memory tier,
        uint256 difficulty
    ) public {
        _mint(to, tokenId);
        nftMetadata[tokenId] = NFTMetadata(
            puzzleId,
            faction,
            tier,
            difficulty
        );
    }
    
    function tokenURI(uint256 tokenId) 
        public 
        view 
        override 
        returns (string memory) 
    {
        // Return IPFS URI or baseURI + tokenId
        return string(abi.encodePacked(baseURI, tokenId.toString()));
    }
}
```

#### Integration Steps

1. **Upload Metadata to IPFS**
   ```bash
   # Using Pinata or similar
   python scripts/metadata_generator.py \
     --puzzles data/puzzles/batch_001.json \
     --upload
   ```

2. **Deploy Smart Contract**
   ```solidity
   // Set baseURI to IPFS directory
   contract.setBaseURI("ipfs://QmXXX.../");
   ```

3. **Mint NFTs**
   ```javascript
   // Frontend/Backend minting
   const metadata = await fetch(`ipfs://QmXXX.../${tokenId}.json`);
   await contract.mint(
     userAddress,
     tokenId,
     metadata.properties.puzzle_id,
     metadata.attributes[0].value, // Faction
     metadata.attributes[1].value,  // Tier
     metadata.attributes[3].value    // Difficulty
   );
   ```

---

### 3. Frontend Integration

#### Displaying NFT Data

```javascript
// Fetch metadata
async function fetchNFTMetadata(tokenId) {
  const response = await fetch(
    `https://yourproject.com/nft/metadata/${tokenId}.json`
  );
  return await response.json();
}

// Display NFT
function displayNFT(metadata) {
  return `
    <div class="nft-card">
      <h2>${metadata.name}</h2>
      <p>${metadata.description}</p>
      <img src="${metadata.image}" alt="${metadata.name}">
      <div class="attributes">
        ${metadata.attributes.map(attr => `
          <div class="attribute">
            <span class="trait-type">${attr.trait_type}:</span>
            <span class="trait-value">${attr.value}</span>
          </div>
        `).join('')}
      </div>
    </div>
  `;
}
```

#### Puzzle Display

```javascript
// Fetch puzzle for NFT
async function fetchPuzzle(puzzleId) {
  const response = await fetch(
    `https://api.yourproject.com/puzzles/${puzzleId}`
  );
  return await response.json();
}

// Display puzzle
function displayPuzzle(puzzle) {
  return `
    <div class="puzzle">
      <h3>${puzzle.category} Puzzle</h3>
      <p>${puzzle.puzzle_text}</p>
      <button onclick="showHint()">Show Hint</button>
      <input type="text" id="answer" placeholder="Your answer">
      <button onclick="submitAnswer()">Submit</button>
    </div>
  `;
}
```

---

## Data Flow

```
AI Pipeline → Generates Assets
     ↓
Backend → Selects Puzzles → Stores in DB
     ↓
Blockchain → Mints NFTs → Stores Metadata on IPFS
     ↓
Frontend → Displays NFTs → Shows Puzzles → Validates Answers
```

## File Locations

### For Backend Developers

- **Puzzles:** `data/puzzles/*.json`
- **Difficulty Scores:** `data/puzzles/*_scores.json`
- **Format:** Standard JSON, one puzzle per object

### For Blockchain Developers

- **Metadata:** `data/metadata/*.json`
- **Format:** ERC-721 compliant
- **IPFS:** Upload using `metadata_generator.py --upload`

### For Frontend Developers

- **Metadata API:** Use backend API or IPFS directly
- **Puzzle API:** Use backend API
- **Images:** IPFS or CDN

## API Specifications

### Puzzle API (Backend Should Implement)

```
GET /api/puzzles
  - Returns list of available puzzles
  - Query params: category, difficulty, limit

GET /api/puzzles/{puzzle_id}
  - Returns specific puzzle (without solution)

POST /api/puzzles/{puzzle_id}/solve
  - Body: { "answer": "USER_ANSWER" }
  - Returns: { "correct": true/false }

GET /api/puzzles/{puzzle_id}/hint
  - Returns hint for puzzle
```

### NFT Metadata API

```
GET /api/nfts/{token_id}
  - Returns ERC-721 metadata

GET /api/nfts/{token_id}/puzzle
  - Returns associated puzzle
```

## Testing Integration

### Test Puzzle Loading

```python
import json

# Load puzzles
with open('data/puzzles/test_batch.json', 'r') as f:
    puzzles = json.load(f)

# Verify structure
for puzzle in puzzles:
    assert 'id' in puzzle
    assert 'category' in puzzle
    assert 'puzzle_text' in puzzle
    assert 'solution' in puzzle
```

### Test Metadata Loading

```python
import json

# Load metadata
with open('data/metadata/test/1.json', 'r') as f:
    metadata = json.load(f)

# Verify ERC-721 compliance
assert 'name' in metadata
assert 'description' in metadata
assert 'attributes' in metadata
assert 'image' in metadata
```

## Troubleshooting

### Common Issues

1. **Metadata not ERC-721 compliant**
   - Check: All required fields present
   - Fix: Use `metadata_generator.py` to regenerate

2. **Puzzle format mismatch**
   - Check: JSON structure matches expected format
   - Fix: Regenerate using `puzzle_batch_generator.py`

3. **IPFS upload failures**
   - Check: API keys configured
   - Fix: Verify Pinata credentials in `.env`

## Next Steps

1. **Backend Dev:** Implement puzzle selection and validation logic
2. **Blockchain Dev:** Deploy smart contract and set up IPFS
3. **Frontend Dev:** Build UI components for NFT and puzzle display

---

**Remember:** Your AI system generates the assets. Others integrate them into the platform.



