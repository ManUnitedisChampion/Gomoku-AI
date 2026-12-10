import sys
from pathlib import Path

import numpy as np
import torch

RL_DIR = Path(__file__).resolve().parent
if str(RL_DIR) not in sys.path:
    sys.path.insert(0, str(RL_DIR))

from env import Board
from mcts import MCTS
from model import PolicyValueNet


def render_board(board: Board) -> None:
    """In bàn cờ ra terminal với chỉ số hàng/cột và đánh dấu nước vừa đi."""
    size = board.size
    header = "   " + " ".join(f"{c:2d}" for c in range(size))
    print("\n" + header)
    print("   " + "---" * size)

    for r in range(size):
        row_cells = []
        for c in range(size):
            val = board.board[r, c]
            sym = "." if val == 0 else ("X" if val == 1 else "O")
            if board.last_move == (r, c):
                row_cells.append(f"[{sym}]")
            else:
                row_cells.append(f" {sym} ")
        print(f"{r:2d}|" + "".join(row_cells))
    print()


def get_human_move(board: Board) -> int:
    """Đọc tọa độ 'row col' hợp lệ từ người chơi."""
    while True:
        raw = input("Nhập nước đi (row col, hoặc 'q' để thoát): ").strip().lower()
        if raw in {"q", "quit", "exit"}:
            raise KeyboardInterrupt
        parts = raw.replace(",", " ").split()
        if len(parts) != 2:
            print("Vui lòng nhập đúng 2 số nguyên cách nhau bởi dấu cách (vd: 4 4).")
            continue
        try:
            r, c = int(parts[0]), int(parts[1])
        except ValueError:
            print("Tọa độ phải là số nguyên.")
            continue
        if not (0 <= r < board.size and 0 <= c < board.size):
            print(f"Tọa độ phải nằm trong [0, {board.size - 1}].")
            continue
        if board.board[r, c] != 0:
            print("Ô này đã có quân, hãy chọn ô khác.")
            continue
        return r * board.size + c


def main() -> None:
    board_size = 9
    win_length = 5
    n_simulations = 100
    ckpt_path = RL_DIR / "checkpoints" / "GomokuAI.pth"

    if not ckpt_path.exists():
        print(f"Không tìm thấy checkpoint tại: {ckpt_path}")
        return

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = PolicyValueNet(board_size=board_size).to(device)
    model.load_state_dict(torch.load(ckpt_path, map_location=device))
    model.eval()

    mcts = MCTS(model, device, c_puct=1.5, n_simulations=n_simulations)

    choice = input("Bạn muốn đi trước (X) hay đi sau (O)? [X/o]: ").strip().lower()
    human_player = -1 if choice == "o" else 1

    board = Board(size=board_size, win_length=win_length)
    print(f"\nBắt đầu ván Caro {board_size}x{board_size} (thắng {win_length} quân). Bạn cầm {'X' if human_player == 1 else 'O'}.")

    try:
        while not board.done:
            render_board(board)
            if board.current_player == human_player:
                action = get_human_move(board)
                board.step(action)
            else:
                print("AI đang suy nghĩ...")
                probs = mcts.get_action_probs(board, temp=0)
                action = int(np.argmax(probs))
                r, c = divmod(action, board_size)
                board.step(action)
                print(f"AI đánh vào: ({r}, {c})")
    except KeyboardInterrupt:
        print("\nĐã thoát trận đấu.")
        return

    render_board(board)
    if board.winner == 0:
        print("Kết quả: HÒA!")
    elif board.winner == human_player:
        print("Kết quả: BẠN THẮNG!")
    else:
        print("Kết quả: AI THẮNG!")


if __name__ == "__main__":
    main()
