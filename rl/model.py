import torch
from torch import nn
import torch.nn.functional as F

class ResBlock(nn.Module):
    def __init__(self,channels):
        super().__init__()
        self.channels = channels
        
        self.convd1 = nn.Conv2d(
            in_channels=self.channels,
            out_channels=self.channels,
            kernel_size=3,
            padding=1,
            bias=False
        )
        
        self.bn1 = nn.BatchNorm2d(
            num_features=self.channels
        )
        
        self.convd2 = nn.Conv2d(
            in_channels=self.channels,
            out_channels=self.channels,
            kernel_size=3,
            padding=1,
            bias=False
        )

        self.bn2 = nn.BatchNorm2d(
            num_features=self.channels
        ) #Batch Normalization, help standarlize data distribution(median ~ 0 and std ~ 1), prevent unstable gradient
    
    def forward(self, x):
        residual = x
        out = F.relu(self.bn1(self.convd1(x)))
        out = self.bn2(self.convd2(out))
        out = F.relu(out + residual) #Skip connection 
        
        return out

class PolicyValueNet(nn.Module):
    def __init__(self, board_size=20, num_channels=64, num_res_blocks=4):
        super().__init__()
        self.board_size = board_size
        self.num_channels = num_channels
        self.res_blocks = nn.ModuleList(
            [ResBlock(self.num_channels) for _ in range(num_res_blocks)]
        )

        # Input block
        self.stem = nn.Sequential(
            nn.Conv2d(
                in_channels=3,
                out_channels=self.num_channels,
                kernel_size=3,
                padding=1,
                bias=False
            ),
            nn.BatchNorm2d(self.num_channels),
            nn.ReLU()
        )
        
        # Body
        self.policy_conv = nn.Sequential(
            nn.Conv2d(
                in_channels=self.num_channels,
                out_channels=2,
                kernel_size=1,
                bias=False
            ),
            nn.BatchNorm2d(2),
            nn.ReLU()
        )
        
        self.policy_fc = nn.Linear(
            in_features=2 * self.board_size * self.board_size,
            out_features=self.board_size * self.board_size,
            bias=True
        )
        
        # Value head
        self.value_conv = nn.Sequential(
            nn.Conv2d(
                in_channels=self.num_channels,
                out_channels=1,
                kernel_size=1,
                bias=False
            ),
            nn.BatchNorm2d(1),
            nn.ReLU()
        )
        
        self.fc1 = nn.Linear(
            in_features=self.board_size ** 2,
            out_features=64
        )
        
        self.fc2 = nn.Linear(
            in_features=64,
            out_features=1
        )
    
    def forward(self, x):
        # shape of x: (batch, 3, size, size)
        feat = self.stem(x)
        
        for block in self.res_blocks:
            feat = block(feat) #Đi qua 4 khối với 4 trọng số khác nhau
        
        # Policy
        p = self.policy_conv(feat)
        p = torch.flatten(p, start_dim=1)
        policy_logits = self.policy_fc(p)
        
        #Value
        v = self.value_conv(feat)
        v = torch.flatten(v, start_dim=1)
        
        v = F.relu(self.fc1(v))
        value = torch.tanh(self.fc2(v))
    
        return (policy_logits, value)
    
    def predict(self, state, device):
        self.eval()
        with torch.no_grad():
            state = torch.tensor(state, dtype=torch.float32).unsqueeze(dim=0).to(device)
            policy_logits, value = self.forward(state)
            
            prob = F.softmax(policy_logits, dim=-1)
            prob = torch.squeeze(prob, 0).cpu().numpy()
            value = value.item()
            return (prob, value)

if __name__ == '__main__':
    pass