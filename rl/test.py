from env import Board
import numpy as np
import torch
from model import PolicyValueNet

env = Board(size=5, win_length=3)
env.reset()
done, winner = env.step(0)  # X đánh (0, 0)
assert not done and winner == 0, "Mới đánh 1 nước chưa thể kết thúc"
assert env.current_player == -1, "Sau lượt X (1) phải đổi sang O (-1)"
print(f"Pass round 1")

# 2. Test encode() theo góc nhìn người đang tới lượt
state = env.encode()
assert state.shape == (3, 5, 5) and state.dtype == np.float32
assert state[0, 0, 0] == 0.0 and state[1, 0, 0] == 1.0, "Đang lượt O nên quân X ở (0,0) phải nằm ở kênh 1"
assert state[2, 0, 0] == 1.0, "Kênh 2 phải đánh dấu nước vừa đánh (0,0)"
print(f"Pass round 2")

# 3. Test clone() độc lập với bản gốc
cloned = env.clone()
cloned.step(1)  # O đánh (0, 1) trên bản sao
assert env.board[0, 1] == 0, "Thay đổi bản sao không được làm hỏng bàn cờ gốc"
print(f"Pass round 3")

# 4. Test check_win() đủ win_length (đánh nối ở giữa: (2,0), (2,2), rồi (2,1))
env.reset()
env.step(2 * 5 + 0)  # X: (2, 0)
env.step(0 * 5 + 0)  # O: (0, 0)
env.step(2 * 5 + 2)  # X: (2, 2)
env.step(0 * 5 + 1)  # O: (0, 1)
done, winner = env.step(2 * 5 + 1)  # X: (2, 1) -> nối thành 3 quân ngang
assert done and winner == 1, "X phải thắng với 3 quân ngang liên tiếp"
print("Pass round 4")

# 5. Test hòa khi đầy bàn cờ (3x3, win_length=4 -> không ai thắng được)
draw_env = Board(size=3, win_length=4)
draw_env.reset()
for action in range(9):
    done, winner = draw_env.step(action)
assert done and winner == 0, "Đầy bàn cờ mà chưa ai thắng thì phải hòa (winner=0)"

net = PolicyValueNet(20)
env = Board(20, 5)
env.step(2 * 5 + 0)  # X: (2, 0)
env.step(0 * 5 + 0)  # O: (0, 0)
env.step(2 * 5 + 2)  # X: (2, 2)
env.step(0 * 5 + 1)  # O: (0, 1)

try:
    a = torch.randn(size=(4, 3, 20, 20))
    print(net.forward(a))
    print(f"Pass round 5")
    
    state = env.encode()
    prob, val = net.predict(state, 'cpu')
    print(prob.shape)
    print(val)
except Exception as e:
    raise Exception("Neuron does not work")

print("All tests passed!")