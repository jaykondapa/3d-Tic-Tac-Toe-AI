let board = [];
let gameOver = false;

const boardDiv = document.getElementById('board');
const statusDiv = document.getElementById('status');

function startGame(difficulty = 'Easy') {
  // Highlight the selected difficulty button
  document.querySelectorAll('.controls button').forEach(btn => {
    btn.classList.remove('active');
  });

  if (difficulty) {
    const selectedButton = Array.from(document.querySelectorAll('.controls button'))
      .find(btn => btn.innerText === difficulty);
    if (selectedButton) {
      selectedButton.classList.add('active');
    }
  }

  fetch('/start_game', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({difficulty: difficulty})
  })
    .then(response => response.json())
    .then(() => {
      board = Array(4).fill().map(() => Array(4).fill().map(() => Array(4).fill(null)));
      gameOver = false;
      statusDiv.innerText = "Your Turn (X)";
      renderBoard();
    });
}

function renderBoard() {
  boardDiv.innerHTML = '';
  for (let z = 0; z < 4; z++) {
    const layer = document.createElement('div');
    layer.className = 'layer';
    for (let y = 0; y < 4; y++) {
      for (let x = 0; x < 4; x++) {
        const cell = document.createElement('div');
        cell.className = 'cell';
        cell.innerText = board[z]?.[y]?.[x] || '';
        cell.dataset.z = z;
        cell.dataset.y = y;
        cell.dataset.x = x;
        if (!board[z][y][x] && !gameOver) {
          cell.addEventListener('click', () => makeMove(z, y, x));
        } else {
          cell.classList.add('taken');
        }
        layer.appendChild(cell);
      }
    }
    boardDiv.appendChild(layer);
  }
}

function makeMove(z, y, x) {
  if (gameOver) return;

  fetch('/player_move', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({z, y, x})
  })
    .then(response => response.json())
    .then(data => {
      board = data.board;
      statusDiv.innerText = data.status;
      gameOver = data.game_over;
      renderBoard();
    
      if (gameOver && data.winning_line) {
        data.winning_line.forEach(([z, y, x]) => {
          const cellElement = document.querySelector(`.cell[data-z="${z}"][data-y="${y}"][data-x="${x}"]`);
          if (cellElement) {
            if (data.status.includes('AI Wins')) {
              cellElement.classList.add('ai-win');
            } else {
              cellElement.classList.add('win');
            }
          }
        });
      }
    });    
}
