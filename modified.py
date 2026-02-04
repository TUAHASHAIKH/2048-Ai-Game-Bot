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
    #print ("expectimax called")
    if depth == 0 or Game.gameOver:
        return None, heuristicValue(board, score)

    if isPlayerTurn:
        bestScore = -float('inf')
        bestMove = -1

        for moveIndex, doMove in enumerate(possibleMoves):
            nextBoard, nextScore, isValid = doMove(deepcopy(board), score)
            
            if not isValid:
                continue

            _, childScore = moveExpectimaxPruned(nextBoard, depth - 1, False, nextScore, alpha, beta)
            if childScore > bestScore:
                bestScore = childScore
                bestMove = moveIndex

            alpha = max(alpha, bestScore)
            if beta <= alpha:
                break

        return bestMove, bestScore
    else:
        emptyCells = [(row, col) for row in range(Game.CELL_COUNT) 
                     for col in range(Game.CELL_COUNT) if board[row][col] == 0]

        if not emptyCells:
            return None, heuristicValue(board, score)

        expectedValue = 0
        for row, col in emptyCells:
            for tile, probability in [(2, 0.9), (4, 0.1)]:
                nextBoard = deepcopy(board)
                nextBoard[row][col] = tile
                _, childScore = moveExpectimaxPruned(nextBoard, depth - 1, True, score, alpha, beta)
                expectedValue += probability * childScore

                beta = min(beta, expectedValue)
                if beta <= alpha:
                    break

        return None, expectedValue / len(emptyCells)

def moveMonteCarlo(board, score):
    """Enhanced Monte Carlo search with adaptive depth"""
    moveScores = [0] * len(possibleMoves)
    empty_count = sum(1 for row in board for cell in row if cell == 0)
    
    # Adapt search parameters based on empty cells
    search_depth = min(MAX_SEARCH_DEPTH, empty_count + 3)
    search_moves = max(MIN_SEARCH_MOVES, int(30 / (empty_count + 1)))

    for moveCount, res in enumerate(doMove(board, score) for doMove in possibleMoves):
        nextBoard, nextScore, nextFlag = res

        if not nextFlag:
            continue

        for _ in range(search_moves):
            searchDepth = 1
            currBoard = deepcopy(nextBoard)
            flag = True
            currScore = nextScore

            while flag and searchDepth < search_depth:
                searchDepth += 1
                Game.addNewNum(currBoard, False)
                currBoard, currScore, flag = choice(possibleMoves)(currBoard, currScore)

            moveScores[moveCount] += currScore
    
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

# Enhanced AI Constants
SLEEP_TIME = 0.05
MAX_SEARCH_DEPTH = 7
MIN_SEARCH_MOVES = 10
MAX_SEARCH_MOVES = 30
EXPECTIMAX_DEPTH = 4
FREE_TILE_WEIGHT = 8
SCORE_MATRIX = [
    [10, 7, 6, 5, 4],
    [10, 6, 5, 4, 3],
    [6, 5, 4, 3, 2],
    [5, 4, 3, 2, 1]
]

# AI variables
possibleMoves = [Game.moveUp, Game.moveDown, Game.moveLeft, Game.moveRight]

if __name__ == '__main__':
    runAI()