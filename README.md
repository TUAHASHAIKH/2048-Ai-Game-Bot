# 2048 AI Game Bot

An intelligent AI bot that plays the popular 2048 puzzle game using advanced search algorithms and heuristics. This project implements multiple AI strategies including **Expectimax with Alpha-Beta Pruning**, **Monte Carlo Tree Search**, and a **Hybrid approach** that dynamically switches between algorithms based on game state.

![Python](https://img.shields.io/badge/python-3.x-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

## Features

- **Multiple AI Algorithms**:
  - **Expectimax with Alpha-Beta Pruning**: Strategic depth-limited search for mid-game decisions
  - **Monte Carlo Tree Search (MCTS)**: Probabilistic simulation for complex endgame scenarios
  - **Hybrid AI**: Intelligently switches between algorithms based on game state
  
- **Advanced Heuristics**:
  - Position-based tile evaluation using weight matrices
  - Monotonicity detection and penalty system
  - Merge opportunity detection
  - Empty tile weighting
  - Tile frequency analysis

- **Adaptive Decision Making**:
  - Dynamic algorithm selection based on:
    - Number of empty cells
    - Maximum tile value
    - Current game score
  - Adaptive search depth in Monte Carlo simulations

- **Interactive Gameplay**:
  - Play manually or watch the AI play
  - Real-time score display
  - Smooth GUI using Tkinter

## AI Algorithms Explained

### 1. Expectimax with Alpha-Beta Pruning
Searches the game tree by:
- Maximizing player moves (choosing best direction)
- Computing expected values for random tile placements
- Pruning branches that won't affect the final decision
- Evaluates positions using sophisticated heuristics

**Best for**: Early to mid-game when the board has many possibilities

### 2. Monte Carlo Tree Search (MCTS)
Simulates random game playouts:
- Tries each possible move
- Runs multiple random game simulations from that state
- Averages the results to find the most promising move
- Adapts search depth based on board complexity

**Best for**: Late-game scenarios with fewer options but critical decisions

### 3. Hybrid Approach (Recommended)
Combines both algorithms intelligently:
```python
# Switches to Monte Carlo when:
- Empty cells ≤ 6 (endgame)
- Max tile ≥ 1024 (high stakes)
- Score ≥ 20,000 (preserving progress)
```

## Getting Started

### Prerequisites
- Python 3.x
- Tkinter (usually comes with Python)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/TUAHASHAIKH/2048-Ai-Game-Bot.git
cd 2048-Ai-Game-Bot
```

2. Run the game:
```bash
python main.py
```

## Usage

### Run with AI
```bash
python finalbot.py  # Hybrid AI (Recommended)
```

### Play Manually
```bash
python main.py
# Choose 'N' when prompted
# Use arrow keys to play
```

### Run AI from Code
```python
# For Hybrid AI (Best Performance)
from finalbot import runAI
runAI()
```

## Performance

The Hybrid AI typically achieves:
- **Average Score**: 30,000 - 60,000+
- **Success Rate (512 tile)**: ~95%
- **Success Rate (1024 tile)**: ~80%
- **Success Rate (2048 tile)**: ~60-70%
- **Moves per second**: 15-20 (with visualization)

## Project Structure

```
2048-AI-main/
├── finalbot.py      # Hybrid AI bot (Expectimax + Monte Carlo)
├── Game.py          # Core game logic and GUI
├── main.py          # Entry point - choose AI or manual play
├── logo.ico         # Game icon
├── screenshot.png   # Game screenshot
└── README.md        # Project documentation
```

## Configuration

### Tuning AI Parameters

In `Hybrid.py`, you can adjust:
finalbot
```python
# Algorithm switching thresholds
SLEEP_TIME = 0.05          # Delay between moves (seconds)
MAX_SEARCH_DEPTH = 7       # Monte Carlo search depth
MIN_SEARCH_MOVES = 10      # Minimum simulations per move
EXPECTIMAX_DEPTH = 4       # Expectimax search depth

# Heuristic weights
FREE_TILE_WEIGHT = 8       # Weight for empty tiles
SCORE_MATRIX = [           # Position importance matrix
    [8, 7, 6, 5, 4],
    [7, 6, 5, 4, 3],
    [6, 5, 4, 3, 2],
    [5, 4, 3, 2, 1]
]
```

## Heuristic Function

The AI uses a multi-faceted evaluation function:

1. **Position Weight**: Higher values for tiles in preferred positions (top-left corner)
2. **Monotonicity**: Rewards decreasing tile values in rows/columns
3. **Merge Potential**: Bonuses for adjacent equal tiles
4. **Empty Tiles**: Higher weight for boards with more free space
5. **Tile Frequency**: Rewards having multiple tiles of the same value

## Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest new features
- Submit pull requests
- Improve AI algorithms

## License

This project is open source and available under the MIT License.

## Academic Context

This project was developed as part of an Artificial Intelligence course at NUST, demonstrating practical applications of:
- Search algorithms (Expectimax, Alpha-Beta Pruning)
- Heuristic evaluation functions
- Monte Carlo methods
- Game tree search optimization

## Acknowledgments

- Inspired by the original 2048 game by Gabriele Cirulli
- Built with Python and Tkinter
- Implements concepts from AI game-playing literature

## Contact

**Tuaha Shaikh**
- GitHub: [@TUAHASHAIKH](https://github.com/TUAHASHAIKH)

## Pictures
<img width="1093" height="1146" alt="image" src="https://github.com/user-attachments/assets/d81eea94-6b0e-42ee-bdb1-f51124142a30" />
<img width="1091" height="1144" alt="image" src="https://github.com/user-attachments/assets/f8b98865-647f-4e69-97e5-ddbf32d34dc3" />

---

If you found this project helpful, please consider giving it a star!
