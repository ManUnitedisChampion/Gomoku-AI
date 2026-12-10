import sys
import torch
import numpy as np
from torch import nn
from collections import deque
from pathlib import Path
import torch.nn.functional as F
import random, time

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from rl.model import PolicyValueNet
from rl.env import Board
from rl.mcts import MCTS
from main import AlphaBetaAI, Board as MainBoard

def augment_data(state, pi, z, board_size):
    pi_2d = np.reshape(pi, (board_size, board_size))
    augmented = []
    
    for k in range(4):
        rot_s = np.rot90(state, k, axes=(1, 2))
        rot_p = np.rot90(pi_2d, k)
        augmented.append((rot_s, rot_p.flatten(), z))
        
        flip_s = np.flip(rot_s, axis=2)
        flip_p = np.flip(rot_p, axis=1)
        augmented.append((flip_s, flip_p.flatten(), z))
    
    return augmented

def _to_main_board(rl_board):
    """Chuyển rl.env.Board (1, -1, 0) sang main.Board ('X', 'O', ' ') cho AlphaBetaAI."""
    mb = MainBoard(rl_board.size)
    for r in range(rl_board.size):
        for c in range(rl_board.size):
            val = rl_board.board[r, c]
            if val == 1:
                mb.board[r][c] = 'X'
            elif val == -1:
                mb.board[r][c] = 'O'
    return mb

def collect_self_play_game(board_size, win_length, mcts, temp_threshold=10, ab_bot=None, rl_player=-1):
    board = Board(board_size, win_length)
    history = []

    while not board.done:
        if ab_bot is None or board.current_player == rl_player:
            temp = 1.0 if board.move_count < temp_threshold else 0.1
            pi = mcts.get_action_probs(board, temp, add_noise=True)
            history.append((board.encode(), pi, board.current_player))
            action = int(np.random.choice(board.size ** 2, p=pi))
        else:
            main_board = _to_main_board(board)
            r, c = ab_bot.get_move(main_board)
            action = r * board.size + c
            pi_ab = np.zeros(board.size ** 2, dtype=np.float32)
            pi_ab[action] = 1.0
            history.append((board.encode(), pi_ab, board.current_player))

        board.step(action)

    dataset = []
    for (state, pi, player) in history:
        if board.winner == 0:
            z = 0.0
        elif player == board.winner:
            z = 1.0
        else:
            z = -1.0

        dataset.extend(augment_data(state, pi, z, board.size))

    return dataset
        
def train_step(model, optimizer, replay_buffer, batch_size, device):
    batch = random.sample(replay_buffer, batch_size)
    
    states, target_pis, target_zs = zip(*batch)
    
    states = torch.FloatTensor(np.array(states)).to(device)
    target_pis = torch.FloatTensor(np.array(target_pis)).to(device)
    target_zs = torch.FloatTensor(np.array(target_zs)).unsqueeze(dim=1).to(device)
    
    model.train()
    pred_logits, pred_vs = model(states)
    
    #Value loss
    value_loss = F.mse_loss(pred_vs, target_zs)
    
    #Policy loss
    log_probs = F.log_softmax(pred_logits, dim=1)
    policy_loss = -torch.sum(target_pis * log_probs, dim=-1).mean()
    
    total_loss = value_loss + policy_loss
    
    optimizer.zero_grad()
    total_loss.backward()
    optimizer.step()
    
    return (total_loss.item(), policy_loss.item(), value_loss.item())

def train():
    BOARD_SIZE = 20
    WIN_LENGTH = 5
    N_SIMULATIONS = 400
    BATCH_SIZE = 256
    EPOCHS = 5
    SELF_PLAY_GAMES = 2
    VS_AB_GAMES = 4
    TRAIN_STEPS_PER_EPOCH = 20
    TEMP_THRESHOLD = 10
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    checkpoint_dir = Path(__file__).resolve().parent / "checkpoints"
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    model_path = checkpoint_dir / "GomokuAI.pth"

    model = PolicyValueNet(board_size=BOARD_SIZE).to(device)
    if model_path.exists():
        model.load_state_dict(torch.load(model_path, map_location=device))
        print(f"Loaded model from {model_path}")

    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-4, weight_decay=1e-4)
    mcts = MCTS(model, device, c_puct=1.5, n_simulations=N_SIMULATIONS)
    ab_bot_x = AlphaBetaAI(symbol='X', depth=1)
    ab_bot_o = AlphaBetaAI(symbol='O', depth=1)
    replay_buffer = deque(maxlen=50000)

    for epoch in range(EPOCHS):
        start_time = time.time()
        for _ in range(SELF_PLAY_GAMES):
            replay_buffer.extend(collect_self_play_game(
                BOARD_SIZE, WIN_LENGTH, mcts, temp_threshold=TEMP_THRESHOLD
            ))
        for i in range(VS_AB_GAMES):
            if (epoch + i) % 2 == 0:
                cur_ab, cur_rl_player = ab_bot_o, 1   # RL đi trước (X)
            else:
                cur_ab, cur_rl_player = ab_bot_x, -1  # RL đi sau (O)
            replay_buffer.extend(collect_self_play_game(
                BOARD_SIZE, WIN_LENGTH, mcts, temp_threshold=TEMP_THRESHOLD,
                ab_bot=cur_ab, rl_player=cur_rl_player
            ))

        loss = p_loss = v_loss = None
        if len(replay_buffer) >= BATCH_SIZE:
            for _ in range(TRAIN_STEPS_PER_EPOCH):
                loss, p_loss, v_loss = train_step(
                    model, optimizer, replay_buffer, BATCH_SIZE, device
                )

        if epoch % 1 == 0 or epoch == EPOCHS - 1:
            torch.save(model.state_dict(), model_path)
            elapsed = time.time() - start_time
            if loss is not None:
                print(
                    f"Epoch: {epoch}/{EPOCHS} | Time: {elapsed:.1f}s | "
                    f"loss: {loss:.4f} (p: {p_loss:.4f}, v: {v_loss:.4f}) | "
                    f"Saved: {model_path}"
                )
            else:
                print(
                    f"Epoch: {epoch}/{EPOCHS} | Time: {elapsed:.1f}s | "
                    f"Buffer: {len(replay_buffer)}/{BATCH_SIZE} | Saved: {model_path}"
                )
if __name__ == "__main__":
    train()