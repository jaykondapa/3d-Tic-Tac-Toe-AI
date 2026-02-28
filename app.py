from flask import Flask, render_template, request, jsonify, session
import random
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

SIZE = 4

# --- Game Logic Functions ---

def init_board():
    return [[[None for _ in range(SIZE)] for _ in range(SIZE)] for _ in range(SIZE)]

def check_winner(board, player):
    lines = []
    for z in range(SIZE):
        for y in range(SIZE):
            lines.append([(z, y, x) for x in range(SIZE)])
            lines.append([(z, x, y) for x in range(SIZE)])
        lines.append([(z, i, i) for i in range(SIZE)])
        lines.append([(z, i, SIZE - 1 - i) for i in range(SIZE)])
    for y in range(SIZE):
        for x in range(SIZE):
            lines.append([(z, y, x) for z in range(SIZE)])
    for x in range(SIZE):
        lines.append([(i, i, x) for i in range(SIZE)])
        lines.append([(i, SIZE - 1 - i, x) for i in range(SIZE)])
    for y in range(SIZE):
        lines.append([(i, y, i) for i in range(SIZE)])
        lines.append([(i, y, SIZE - 1 - i) for i in range(SIZE)])
    lines.append([(i, i, i) for i in range(SIZE)])
    lines.append([(i, i, SIZE - 1 - i) for i in range(SIZE)])
    lines.append([(i, SIZE - 1 - i, i) for i in range(SIZE)])
    lines.append([(i, SIZE - 1 - i, SIZE - 1 - i) for i in range(SIZE)])
    
    for line in lines:
        if all(board[z][y][x] == player for z, y, x in line):
            return line
    return None

def get_moves(board):
    return [(z, y, x) for z in range(SIZE) for y in range(SIZE) for x in range(SIZE) if board[z][y][x] is None]

def minimax(board, depth, alpha, beta, maximizing, player, opponent):
    if check_winner(board, player):
        return 10 - depth
    if check_winner(board, opponent):
        return depth - 10
    if not get_moves(board) or depth == 0:
        return 0
    if maximizing:
        max_eval = -float('inf')
        for move in get_moves(board):
            z, y, x = move
            board[z][y][x] = player
            score = minimax(board, depth-1, alpha, beta, False, player, opponent)
            board[z][y][x] = None
            max_eval = max(max_eval, score)
            alpha = max(alpha, score)
            if beta <= alpha:
                break
        return max_eval
    else:
        min_eval = float('inf')
        for move in get_moves(board):
            z, y, x = move
            board[z][y][x] = opponent
            score = minimax(board, depth-1, alpha, beta, True, player, opponent)
            board[z][y][x] = None
            min_eval = min(min_eval, score)
            beta = min(beta, score)
            if beta <= alpha:
                break
        return min_eval

def best_move(board, depth, player, opponent):
    best_score = -float('inf')
    best = None
    for move in get_moves(board):
        z, y, x = move
        board[z][y][x] = player
        score = minimax(board, depth-1, -float('inf'), float('inf'), False, player, opponent)
        board[z][y][x] = None
        if score > best_score:
            best_score = score
            best = move
    return best if best else random.choice(get_moves(board))

# --- Flask Routes ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/start_game', methods=['POST'])
def start_game():
    data = request.get_json()
    difficulty = data.get('difficulty', 'Easy')

    depth_mapping = {
        "Easy": 2,
        "Difficult": 4,  
        "Insane": 6    
    }
    depth = depth_mapping.get(difficulty, 2)

    session['board'] = init_board()
    session['game_over'] = False
    session['difficulty'] = depth

    return jsonify({"message": f"Game started at {difficulty} difficulty"})


@app.route('/player_move', methods=['POST'])
def player_move():
    if session.get('game_over'):
        return jsonify({"board": session['board'], "status": "Game Over", "game_over": True})

    board = session['board']
    data = request.get_json()
    z, y, x = data['z'], data['y'], data['x']
    difficulty = session.get('difficulty', 2)

    if board[z][y][x] is not None:
        return jsonify({"board": board, "status": "Invalid move!", "game_over": False})

    board[z][y][x] = 'X'


    winning_cells = check_winner(board, 'X')
    if winning_cells:
        session['game_over'] = True
        return jsonify({"board": board, "status": "You Win!", "game_over": True, "winning_line": winning_cells})


    if not get_moves(board):
        session['game_over'] = True
        return jsonify({"board": board, "status": "It's a Tie!", "game_over": True})

    move = best_move(board, difficulty, 'O', 'X')
    if move:
        mz, my, mx = move
        board[mz][my][mx] = 'O'

    winning_cells = check_winner(board, 'O')
    if winning_cells:
        session['game_over'] = True
        return jsonify({"board": board, "status": "AI Wins!", "game_over": True, "winning_line": winning_cells})

    if not get_moves(board):
        session['game_over'] = True
        return jsonify({"board": board, "status": "It's a Tie!", "game_over": True})

    session['board'] = board
    return jsonify({"board": board, "status": "Your Turn (X)", "game_over": False})

if __name__ == "__main__":
    app.run(debug=True)
