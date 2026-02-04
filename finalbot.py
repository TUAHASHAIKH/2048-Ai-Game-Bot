from threading import Thread
from time import sleep, time
from copy import deepcopy
from random import sample, choice

import Game

def heuristicValue(board, score):
    """Enhanced heuristic function that considers both position and patterns"""
    value = 0
    flag = False
    freq = {}
    
    # Calculate position-based value
    for row in range(Game.CELL_COUNT):
        for col in range(Game.CELL_COUNT):
            freq[board[row][col]] = freq.get(board[row][col], 0) + 1
            value += (2 ** SCORE_MATRIX[row][col] * board[row][col])
            
            if not value:
                value += FREE_TILE_WEIGHT
                flag = True

            # Check for mergeable tiles
            if (row > 0 and board[row][col] == board[row - 1][col] or 
                col > 0 and board[row][col] == board[row][col - 1]):
                value += board[row][col] / 4
                flag = True
            
            # Penalize non-monotonic patterns
            if row > 0:
                value -= max(0, board[row - 1][col] - board[row][col])
            if col > 0:
                value -= max(0, board[row][col - 1] - board[row][col])
    
    if not flag:
        return 0
    
    # Reward having multiple tiles of the same value
    for freq in freq.values():
        value += freq * freq / 4

    return value + score

def shouldUseMonteCarlo(board, score):
    #print("mcts used")
    """Determine whether to use Monte Carlo or Expectimax based on game state"""
    empty_count = sum(1 for row in board for cell in row if cell == 0)
    max_tile = max(max(row) for row in board)
    
    # Use Monte Carlo when:
    # 1. Few empty cells (endgame scenario)
    # 2. High-value tiles present (more critical decisions)
    # 3. Score is above threshold (preserving good progress)
    return (empty_count <= 7 or 
            max_tile >= 512 or 
            score >= 15000)

def moveExpectimaxPruned(board, depth, isPlayerTurn, score, alpha=-float('inf'), beta=float('inf')):
    """Expectimax with alpha-beta pruning for efficient search"""
    
    # Base case: If the search depth is zero or the game is over, return the heuristic value of the board.
    if depth == 0 or Game.gameOver:
        return None, heuristicValue(board, score)

    if isPlayerTurn:  # Player's turn (maximizing player)
        bestScore = -float('inf')  # Initialize the best score to negative infinity
        bestMove = -1  # Initialize the best move to an invalid index (-1)

        # Iterate over all possible moves (up, down, left, right)
        for moveIndex, doMove in enumerate(possibleMoves):
            # Simulate the move by applying it to a copy of the board
            nextBoard, nextScore, isValid = doMove(deepcopy(board), score)
            
            if not isValid:  # Skip invalid moves
                continue

            # Recursive call to explore the environment's response
            _, childScore = moveExpectimaxPruned(nextBoard, depth - 1, False, nextScore, alpha, beta)

            # Update the best score and best move if a better score is found
            if childScore > bestScore:
                bestScore = childScore
                bestMove = moveIndex

            # Update the alpha value (best guaranteed score for the maximizing player)
            alpha = max(alpha, bestScore)

            # Prune the branch if the beta value (environment's worst guaranteed score) is less than or equal to alpha
            if beta <= alpha:
                break

        return bestMove, bestScore

    else:  # Environment's turn (chance node)
        # Find all empty cells on the board where new tiles can be spawned
        emptyCells = [(row, col) for row in range(Game.CELL_COUNT) 
                     for col in range(Game.CELL_COUNT) if board[row][col] == 0]

        if not emptyCells:  # If no empty cells are available, return the heuristic value of the board
            return None, heuristicValue(board, score)

        expectedValue = 0  # Initialize the expected value for the chance node

        # Iterate over all empty cells
        for row, col in emptyCells:
            # Simulate spawning a tile (2 with 90% probability, 4 with 10% probability)
            for tile, probability in [(2, 0.9), (4, 0.1)]:
                nextBoard = deepcopy(board)  # Create a copy of the board
                nextBoard[row][col] = tile  # Place the new tile on the board
                
                # Recursive call to explore the player's response
                _, childScore = moveExpectimaxPruned(nextBoard, depth - 1, True, score, alpha, beta)
                
                # Accumulate the weighted score based on the tile's probability
                expectedValue += probability * childScore

                # Update the beta value (environment's best guaranteed score)
                beta = min(beta, expectedValue)

                # Prune the branch if the beta value is less than or equal to alpha
                if beta <= alpha:
                    break

        # Return the expected value divided by the number of empty cells (averaged value)
        return None, expectedValue / len(emptyCells)


def moveMonteCarlo(board, score):
    """Enhanced Monte Carlo search with adaptive depth"""
    
    # Initialize an array to hold the scores for each possible move
    moveScores = [0] * len(possibleMoves)
    
    # Count the number of empty cells on the board (important for adjusting depth and moves)
    empty_count = sum(1 for row in board for cell in row if cell == 0)
    
    # Adapt search parameters based on the number of empty cells:
    # - search_depth: Determines how deep we will explore during simulations.
    #   The more empty cells, the deeper we explore (but limited by MAX_SEARCH_DEPTH).
    # - search_moves: Determines how many simulations we will run for each move.
    search_depth = min(MAX_SEARCH_DEPTH, empty_count + 3)
    search_moves = max(MIN_SEARCH_MOVES, int(30 / (empty_count + 1)))

    # For each possible move, simulate the outcome using Monte Carlo
    for moveCount, res in enumerate(doMove(board, score) for doMove in possibleMoves):
        # Get the resulting board, score, and whether the move is valid (nextFlag)
        nextBoard, nextScore, nextFlag = res

        # If the move is not valid, skip this move
        if not nextFlag:
            continue

        # Run multiple simulations (search_moves times) for this move
        for _ in range(search_moves):
            # Initialize the simulation parameters
            searchDepth = 1
            currBoard = deepcopy(nextBoard)  # Start with a copy of the next board
            flag = True  # Flag to control the simulation loop
            currScore = nextScore  # Start with the score after the move

            # Run the simulation until the max depth is reached or no valid moves remain
            while flag and searchDepth < search_depth:
                searchDepth += 1
                # Add a new number (either 2 or 4) to the board
                Game.addNewNum(currBoard, False)
                # Make a random move on the new board and update the score and flag
                currBoard, currScore, flag = choice(possibleMoves)(currBoard, currScore)

            # Add the final score from this simulation to the move score
            moveScores[moveCount] += currScore
    
    # Return the index of the move with the highest score from the simulations
    return max(range(len(possibleMoves)), key=lambda i: moveScores[i])


def hybridMove(board, score):
    """Choose and execute the appropriate algorithm based on game state"""
    if shouldUseMonteCarlo(board, score):
        return moveMonteCarlo(board, score)
    else:
        bestMove, _ = moveExpectimaxPruned(board, EXPECTIMAX_DEPTH, True, score)
        return bestMove

def startAI():
    """Main AI loop with performance monitoring"""
    global debug
    moves_count = 0
    total_time = 0
    
    while not Game.gameOver:
        startTime = time()
        
        bestMove = hybridMove(Game.board, Game.score)
        Game.board, Game.score, _ = possibleMoves[bestMove](Game.board, Game.score)
        
        try:
            Game.addNewNum(Game.board, True)
        except:
            return
            
        Game.checkGameOver(Game.board)
        
        # Performance monitoring
        moves_count += 1
        move_time = time() - startTime
        total_time += move_time
        
        # Ensure minimum display time per move
        sleep(max(0, SLEEP_TIME - move_time))

def runAI():
    """Initialize and run the game with the hybrid AI"""
    root = Game.runGame(False)
    thread = Thread(target=startAI)
    thread.start()
    root.mainloop()

SLEEP_TIME = 0.05
MAX_SEARCH_DEPTH = 7
MIN_SEARCH_MOVES = 10
MAX_SEARCH_MOVES = 30
EXPECTIMAX_DEPTH = 4
FREE_TILE_WEIGHT = 8
SCORE_MATRIX = [
	[8, 7, 6, 5, 4],
	[7, 6, 5, 4, 3],
	[6, 5, 4, 3, 2],
	[5, 4, 3, 2, 1]
]

# AI variables
possibleMoves = [Game.moveUp, Game.moveDown, Game.moveLeft, Game.moveRight]

if __name__ == '__main__':
    runAI()