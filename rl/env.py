import torch
from torch import nn
import numpy as np

class Board:
    def __init__(self, size, win_length):
        self.size = size
        self.win_length = win_length
        self.board = np.zeros((self.size, self.size))
        
        self.reset()
        
    def reset(self):
        self.board = np.zeros((self.size, self.size))
        self.last_move = None
        self.move_count = 0
        self.current_player = 1
        self.done = False
        self.winner = 0 # 0: draw, 1 or -1: winner
    
    def clone(self):
        new_board = Board(self.size, self.win_length)
        new_board.board = self.board.copy()
        new_board.last_move = self.last_move
        new_board.move_count = self.move_count
        new_board.current_player = self.current_player
        new_board.done = self.done
        new_board.winner = self.winner
        
        return new_board
    
    def step(self, action):
        row, col = divmod(action, self.size) # row = action // size, col = action % size
        if self.done == True or self.board[row, col] != 0:
            raise Exception('Invalid Move')
        
        self.board[row, col] = self.current_player
        self.move_count += 1
        self.last_move = (row, col) 
            
        if self.check_win(row, col):
            self.done = True
            self.winner = self.current_player
        elif self.move_count == self.size * self.size:
            self.done = True
            self.winner = 0
        else:
            self.current_player = -self.current_player
            
        return(self.done, self.winner)

    def check_win(self, row, col):
        player = self.board[row, col]
        direction = [(0, 1), (1, 0), (1, 1), (1, -1)]
        
        for dr, dc in direction:
            count = 1
            nr, nc = 0, 0

            i = 1
            while True:
                nr = row + i * dr
                nc = col + i * dc

                if 0 <= nr < self.size and 0 <= nc < self.size:
                    if self.board[nr, nc] == player:
                        count += 1
                    else:
                        break
                    i += 1
                else:
                    break
                
            j = 1
            while True:
                nr = row - j * dr
                nc = col - j * dc
                
                if 0 <= nr < self.size and 0 <= nc < self.size:
                    if self.board[nr, nc] == player:
                        count += 1
                    else:
                        break
                    j += 1
                else:
                    break
            
            if count >= self.win_length:
                return True
        
        return False
    
    def encode(self):
        state = np.zeros((3, self.size, self.size), dtype = np.float32)
        state[0] = (self.board == self.current_player)
        state[1] = (self.board == -self.current_player)
        
        if self.last_move != None:
            r, c = self.last_move
            state[2, r, c] = 1.0
        
        return state
    
    def render(self):
        return (self.board)

    def get_legal_mask(self):
        return (self.board.reshape(-1) == 0).astype(np.float32)
    
    def get_candidate_mask(self, radius=2):
        if self.move_count == 0:
            return self.get_legal_mask()
        
        mask_2d = np.zeros((self.size, self.size), dtype = np.float32)
        occupied = np.argwhere((self.board != 0))
        
        for (r, c) in occupied:
            r_start = max(0, r-radius)
            r_end = min(self.size, r + radius + 1)
            
            c_start = max(0, c - radius)
            c_end = min(self.size, c + radius + 1)
            
            mask_2d[r_start:r_end, c_start:c_end] = 1.0
        
        mask_2d[self.board != 0] = 0.0
        
        return mask_2d.reshape(-1)
        
if __name__ == '__main__':
    pass