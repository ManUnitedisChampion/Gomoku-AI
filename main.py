import sys
import pygame
import random
from abc import ABC, abstractmethod
<<<<<<< HEAD
from rl.model import PolicyValueNet
import torch
from rl.mcts import MCTS
from rl.env import Board as RLBoard
import numpy as np
from pathlib import Path
=======

# Khởi tạo Pygame
pygame.init()
>>>>>>> faaced254f948e56ed9f9bb5161ce627b09df0db

# 1. Cấu hình hằng số Giao diện
CELL_SIZE = 35  # Kích thước mỗi ô (pixels)
BOARD_SIZE = 20  # Bàn cờ 20x20
WIDTH = CELL_SIZE * BOARD_SIZE
HEIGHT = CELL_SIZE * BOARD_SIZE

# Màu sắc (RGB)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (235, 64, 52)  # Quân X
BLUE = (52, 107, 235)  # Quân O

<<<<<<< HEAD
=======
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Caro 20x20 AI Game")

>>>>>>> faaced254f948e56ed9f9bb5161ce627b09df0db
#Pattern Score
patterns_scores = {
    # Tấn công (AI)
    'AI_5': 10000000,
    'AI_OPEN_4': 1000000,
    'AI_BLOCKED_4': 100000,
    'AI_OPEN_3': 10000,
    'AI_BLOCKED_3': 1000,
    'AI_OPEN_2': 100,
    # Phòng thủ (Ngăn đối thủ - Hệ số cao hơn để ưu tiên chặn)
    'PLAYER_5': 100000000,
    'PLAYER_OPEN_4': 10000000,  # Bắt buộc chặn ngay
    'PLAYER_BLOCKED_4': 1000000,
    'PLAYER_OPEN_3': 500000,
    'PLAYER_BLOCKED_3': 5000,
    'PLAYER_OPEN_2': 500,
}

DARK_BLUE = (30, 50, 100)
HOVER_COLOR = (100, 150, 240)
SELECTED_COLOR = (40, 200, 80)
#Heuristic function
def evaluate_board(board, ai_symbol):
    direction = [
        (0, 1),
        (1, 0),
        (1, 1),
        (1, -1)
    ]
    ai_score = 0
    
    
    for r in range(board.size):
        for c in range(board.size):
            if board.board[r][c] == ' ':
                continue
            
            current_p = board.board[r][c]
            is_ai = current_p == ai_symbol
            
            for drow, dcol in direction:
                prev_r, prev_c = r - drow, c - dcol
                if 0 <= prev_r < board.size and 0 <= prev_c < board.size and board.board[prev_r][prev_c] == current_p:
                    continue
                
                length = 0
                curr_r, curr_c = r, c
                
                while (0 <= curr_r < board.size) and (0 <= curr_c < board.size) and board.board[curr_r][curr_c] == current_p:
                    length += 1 
                    curr_r += drow
                    curr_c += dcol
                
                open_ends = 0
                
                #Đầu trên
                if 0 <= prev_r < board.size and 0 <= prev_c < board.size and board.board[prev_r][prev_c] == ' ':
                    open_ends += 1
                    
                #Đầu dưới
                if (0 <= curr_r < board.size) and (0 <= curr_c < board.size) and board.board[curr_r][curr_c] == ' ':
                    open_ends += 1
                
                score = 0
                if length >= 5:
                    score = patterns_scores['AI_5'] if is_ai else patterns_scores['PLAYER_5']
                elif length == 4:
                    if open_ends == 2:
                        score = patterns_scores['AI_OPEN_4'] if is_ai else patterns_scores['PLAYER_OPEN_4']
                    elif open_ends == 1:
                        score = patterns_scores['AI_BLOCKED_4'] if is_ai else patterns_scores['PLAYER_BLOCKED_4']
                elif length == 3:
                    if open_ends == 2:
                        score = patterns_scores['AI_OPEN_3'] if is_ai else patterns_scores['PLAYER_OPEN_3']
                    elif open_ends == 1:
                        score = patterns_scores['AI_BLOCKED_3'] if is_ai else patterns_scores['PLAYER_BLOCKED_3']
                elif length == 2:
                    if open_ends == 2:
                        score = (
                            patterns_scores['AI_OPEN_2']
                            if is_ai
                            else patterns_scores['PLAYER_OPEN_2']
                        )

                if is_ai:
                    ai_score += score
                else:
                    ai_score -= score
<<<<<<< HEAD

    ai_score += _score_gapped_patterns(board, ai_symbol)
    return ai_score


def _iter_board_lines(board):
    """Sinh toàn bộ các hàng, cột và đường chéo có độ dài >= 5."""
    n = board.size
    g = board.board
    for r in range(n):
        yield g[r]
    for c in range(n):
        yield [g[r][c] for r in range(n)]
    for d in range(-(n - 5), n - 4):
        yield [g[r][r - d] for r in range(n) if 0 <= r - d < n]
        yield [g[r][d + n - 1 - r] for r in range(n) if 0 <= d + n - 1 - r < n]


def _score_gapped_patterns(board, ai_symbol):
    """Chấm điểm các thế cờ đứt quãng (XX_XX, XXX_X, X_XXX, _XX_X_, _X_XX_)."""
    opp_symbol = 'O' if ai_symbol == 'X' else 'X'
    ai_gapped = [
        ('AA_AA', patterns_scores['AI_BLOCKED_4']),
        ('AAA_A', patterns_scores['AI_BLOCKED_4']),
        ('A_AAA', patterns_scores['AI_BLOCKED_4']),
        ('_AA_A_', patterns_scores['AI_OPEN_3']),
        ('_A_AA_', patterns_scores['AI_OPEN_3']),
    ]
    opp_gapped = [
        ('PP_PP', patterns_scores['PLAYER_BLOCKED_4']),
        ('PPP_P', patterns_scores['PLAYER_BLOCKED_4']),
        ('P_PPP', patterns_scores['PLAYER_BLOCKED_4']),
        ('_PP_P_', patterns_scores['PLAYER_OPEN_3']),
        ('_P_PP_', patterns_scores['PLAYER_OPEN_3']),
    ]

    score = 0
    for line in _iter_board_lines(board):
        s = ''.join(
            'A' if ch == ai_symbol else ('P' if ch == opp_symbol else '_')
            for ch in line
        )
        for pat, val in ai_gapped:
            if pat in s:
                score += s.count(pat) * val
        for pat, val in opp_gapped:
            if pat in s:
                score -= s.count(pat) * val
    return score

def draw_winner_overlay(screen, text_message, stats_lines=None, replay_label="Chơi lại"):
    """Vẽ bảng thông báo chiến thắng (kèm thống kê nếu có) và các nút bấm."""
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(190)
    overlay.fill((0, 0, 0))
    screen.blit(overlay, (0, 0))

    font_large = pygame.font.SysFont('Arial', 44, bold=True)
    font_stats = pygame.font.SysFont('Arial', 24, bold=True)
    font_btn = pygame.font.SysFont('Arial', 22, bold=True)
    font_small = pygame.font.SysFont('Arial', 18)

    center_y = HEIGHT // 2 - (70 if stats_lines else 40)
    text_surface = font_large.render(text_message, True, (255, 215, 0))
    text_rect = text_surface.get_rect(center=(WIDTH // 2, center_y))
    screen.blit(text_surface, text_rect)

    cur_y = center_y + 48
    if stats_lines:
        for line in stats_lines:
            line_surf = font_stats.render(line, True, WHITE)
            screen.blit(line_surf, line_surf.get_rect(center=(WIDTH // 2, cur_y)))
            cur_y += 34
        cur_y += 14

    btn_replay = pygame.Rect(WIDTH // 2 - 190, cur_y, 175, 45)
    btn_menu = pygame.Rect(WIDTH // 2 + 15, cur_y, 175, 45)
    mouse_pos = pygame.mouse.get_pos()

    for rect, label, base_col in [
        (btn_replay, replay_label, SELECTED_COLOR),
        (btn_menu, "Về Menu", DARK_BLUE),
    ]:
        col = HOVER_COLOR if rect.collidepoint(mouse_pos) else base_col
        pygame.draw.rect(screen, col, rect, border_radius=10)
        pygame.draw.rect(screen, WHITE, rect, width=2, border_radius=10)
        lbl_surf = font_btn.render(label, True, WHITE)
        screen.blit(lbl_surf, lbl_surf.get_rect(center=rect.center))

    sub_surface = font_small.render("R-Replay | Q-Quit | M-Menu", True, (200, 200, 200))
    screen.blit(sub_surface, sub_surface.get_rect(center=(WIDTH // 2, cur_y + 70)))

    return btn_replay, btn_menu

def draw_menu(screen, play_type, selected_symbol, num_bot_games):
    screen.fill((25, 35, 60))

    font_title = pygame.font.SysFont('Arial', 44, bold=True)
    font_section = pygame.font.SysFont('Arial', 19, bold=True)
    font_btn = pygame.font.SysFont('Arial', 22, bold=True)
    font_info = pygame.font.SysFont('Arial', 18)
    mouse_pos = pygame.mouse.get_pos()

    # 1. TIÊU ĐỀ
    title_surface = font_title.render("CARO 20x20", True, (255, 215, 0))
    screen.blit(title_surface, title_surface.get_rect(center=(WIDTH // 2, 48)))

    # 2. CHỌN CHẾ ĐỘ (Human vs Bot / Bot vs Bot)
    sec0_surface = font_section.render("1. CHỌN CHẾ ĐỘ CHƠI:", True, (200, 220, 255))
    screen.blit(sec0_surface, sec0_surface.get_rect(center=(WIDTH // 2, 98)))

    btn_human = pygame.Rect(WIDTH // 2 - 185, 118, 175, 42)
    btn_bot = pygame.Rect(WIDTH // 2 + 10, 118, 175, 42)
    for rect, label, active in [
        (btn_human, "Human vs Bot", play_type == "human_vs_bot"),
        (btn_bot, "Bot vs Bot", play_type == "bot_vs_bot"),
    ]:
        col = SELECTED_COLOR if active else (80, 90, 110)
        pygame.draw.rect(screen, col, rect, border_radius=10)
        if active:
            pygame.draw.rect(screen, WHITE, rect, width=3, border_radius=10)
        t = font_btn.render(label, True, WHITE)
        screen.blit(t, t.get_rect(center=rect.center))

    # 3. CHỌN QUÂN CỜ
    sym_label = "2. QUÂN CỦA BẠN (X ĐI TRƯỚC):" if play_type == "human_vs_bot" else "2. QUÂN CỦA RL AI (X ĐI TRƯỚC):"
    sec1_surface = font_section.render(sym_label, True, (200, 220, 255))
    screen.blit(sec1_surface, sec1_surface.get_rect(center=(WIDTH // 2, 185)))

    btn_x = pygame.Rect(WIDTH // 2 - 140, 205, 130, 42)
    btn_o = pygame.Rect(WIDTH // 2 + 10, 205, 130, 42)
    for rect, label, col, active in [
        (btn_x, "Quân X", RED, selected_symbol == 'X'),
        (btn_o, "Quân O", BLUE, selected_symbol == 'O'),
    ]:
        draw_col = col if active else (80, 90, 110)
        pygame.draw.rect(screen, draw_col, rect, border_radius=10)
        if active:
            pygame.draw.rect(screen, WHITE, rect, width=3, border_radius=10)
        t = font_btn.render(label, True, WHITE)
        screen.blit(t, t.get_rect(center=rect.center))

    # 4. KHU VỰC ĐỘNG THEO CHẾ ĐỘ
    mode_buttons = []
    count_buttons = []
    start_bot_btn = None

    if play_type == "human_vs_bot":
        sec2_surface = font_section.render("3. CHỌN ĐỐI THỦ AI:", True, (200, 220, 255))
        screen.blit(sec2_surface, sec2_surface.get_rect(center=(WIDTH // 2, 275)))

        specs = [
            ("EASY (Random)", "easy"),
            ("MEDIUM (Greedy)", "medium"),
            ("HARD (AlphaBeta)", "hard"),
            ("RL AI (CNN + MCTS)", "rl"),
        ]
        for idx, (label, mode) in enumerate(specs):
            rect = pygame.Rect(WIDTH // 2 - 150, 300 + idx * 52, 300, 42)
            mode_buttons.append({"text": label, "mode": mode, "rect": rect})
            is_hover = rect.collidepoint(mouse_pos)
            pygame.draw.rect(screen, HOVER_COLOR if is_hover else WHITE, rect, border_radius=12)
            t = font_btn.render(label, True, WHITE if is_hover else BLACK)
            screen.blit(t, t.get_rect(center=rect.center))
    else:
        sec2_surface = font_section.render("3. SỐ VÁN ĐẤU THỬ (RL vs AlphaBeta):", True, (200, 220, 255))
        screen.blit(sec2_surface, sec2_surface.get_rect(center=(WIDTH // 2, 280)))

        counts = [3, 5, 10, 20, 100]
        btn_w, gap = 64, 12
        total_w = len(counts) * btn_w + (len(counts) - 1) * gap
        start_x = WIDTH // 2 - total_w // 2
        for idx, cnt in enumerate(counts):
            rect = pygame.Rect(start_x + idx * (btn_w + gap), 310, btn_w, 44)
            count_buttons.append({"count": cnt, "rect": rect})
            active = (num_bot_games == cnt)
            col = SELECTED_COLOR if active else (80, 90, 110)
            pygame.draw.rect(screen, col, rect, border_radius=10)
            if active:
                pygame.draw.rect(screen, WHITE, rect, width=3, border_radius=10)
            t = font_btn.render(str(cnt), True, WHITE)
            screen.blit(t, t.get_rect(center=rect.center))

        start_bot_btn = pygame.Rect(WIDTH // 2 - 150, 385, 300, 52)
        is_hover = start_bot_btn.collidepoint(mouse_pos)
        pygame.draw.rect(screen, HOVER_COLOR if is_hover else SELECTED_COLOR, start_bot_btn, border_radius=12)
        pygame.draw.rect(screen, WHITE, start_bot_btn, width=2, border_radius=12)
        t = font_btn.render(f"BẮT ĐẦU ({num_bot_games} VÁN)", True, WHITE)
        screen.blit(t, t.get_rect(center=start_bot_btn.center))

    # 5. HƯỚNG DẪN PHÍM TẮT
    guide_box = pygame.Rect(WIDTH // 2 - 200, 545, 400, 115)
=======
    return ai_score

def draw_winner_overlay(screen, text_message):
    """Vẽ bảng thông báo chiến thắng đè lên màn hình bàn cờ."""
    # 1. Tạo một bề mặt (Surface) bán trong suốt màu đen
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(180)  # Độ trong suốt (0-255)
    overlay.fill((0, 0, 0))
    screen.blit(overlay, (0, 0))

    # 2. Cấu hình Font chữ thông báo
    font_large = pygame.font.SysFont('Arial', 48, bold=True)
    font_small = pygame.font.SysFont('Arial', 24)

    # 3. Tạo chữ Thông báo thắng
    text_surface = font_large.render(text_message, True, (255, 215, 0))  # Màu vàng
    text_rect = text_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30))

    # 4. Tạo chữ Hướng dẫn chơi lại / Thoát
    sub_surface = font_small.render("R-Replay | Q-Quit | M-Menu", True, WHITE)
    sub_rect = sub_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 30))

    # 5. Vẽ lên màn hình
    screen.blit(text_surface, text_rect)
    screen.blit(sub_surface, sub_rect)

def draw_menu(screen, selected_symbol):
    screen.fill((25, 35, 60))  # Nền xanh tối hiện đại hơn

    font_title = pygame.font.SysFont('Arial', 46, bold=True)
    font_section = pygame.font.SysFont('Arial', 20, bold=True)
    font_btn = pygame.font.SysFont('Arial', 24, bold=True)
    font_info = pygame.font.SysFont('Arial', 18)

    # 1. TIÊU ĐỀ
    title_surface = font_title.render("CARO 20x20", True, (255, 215, 0))
    screen.blit(title_surface, title_surface.get_rect(center=(WIDTH // 2, 80)))

    # 2. KHU VỰC CHỌN QUÂN CỜ (Giữa top)
    sec1_surface = font_section.render(
        "1. CHỌN QUÂN CỜ (X ĐI TRƯỚC):", True, (200, 220, 255)
    )
    screen.blit(sec1_surface, sec1_surface.get_rect(center=(WIDTH // 2, 160)))

    btn_x = pygame.Rect(WIDTH // 2 - 140, 190, 130, 50)
    btn_o = pygame.Rect(WIDTH // 2 + 10, 190, 130, 50)

    # Màu nút X / O khi được chọn
    color_x = RED if selected_symbol == 'X' else (80, 90, 110)
    color_o = BLUE if selected_symbol == 'O' else (80, 90, 110)

    # Viền sáng nếu được chọn
    border_x = 4 if selected_symbol == 'X' else 0
    border_o = 4 if selected_symbol == 'O' else 0

    pygame.draw.rect(screen, color_x, btn_x, border_radius=10)
    pygame.draw.rect(screen, color_o, btn_o, border_radius=10)

    if border_x:
        pygame.draw.rect(
            screen, WHITE, btn_x, width=border_x, border_radius=10
        )
    if border_o:
        pygame.draw.rect(
            screen, WHITE, btn_o, width=border_o, border_radius=10
        )

    text_x = font_btn.render("Quân X", True, WHITE)
    text_o = font_btn.render("Quân O", True, WHITE)
    screen.blit(text_x, text_x.get_rect(center=btn_x.center))
    screen.blit(text_o, text_o.get_rect(center=btn_o.center))

    # 3. KHU VỰC CHỌN MỨC ĐỘ (Giữa màn hình)
    sec2_surface = font_section.render(
        "2. CHỌN MỨC ĐỘ AI:", True, (200, 220, 255)
    )
    screen.blit(sec2_surface, sec2_surface.get_rect(center=(WIDTH // 2, 280)))

    buttons = [
        {
            "text": "EASY",
            "mode": "easy",
            "rect": pygame.Rect(WIDTH // 2 - 150, 315, 300, 50),
        },
        {
            "text": "MEDIUM",
            "mode": "medium",
            "rect": pygame.Rect(WIDTH // 2 - 150, 380, 300, 50),
        },
        {
            "text": "HARD",
            "mode": "hard",
            "rect": pygame.Rect(WIDTH // 2 - 150, 445, 300, 50),
        },
    ]

    mouse_pos = pygame.mouse.get_pos()

    for btn in buttons:
        is_hover = btn["rect"].collidepoint(mouse_pos)
        color = HOVER_COLOR if is_hover else WHITE
        text_color = WHITE if is_hover else BLACK

        pygame.draw.rect(screen, color, btn["rect"], border_radius=12)
        text_surf = font_btn.render(btn["text"], True, text_color)
        screen.blit(text_surf, text_surf.get_rect(center=btn["rect"].center))

    # 4. KHU VỰC HƯỚNG DẪN BẮT PHÍM (Tận dụng vùng trống phía dưới)
    guide_box = pygame.Rect(WIDTH // 2 - 200, 530, 400, 120)
>>>>>>> faaced254f948e56ed9f9bb5161ce627b09df0db
    pygame.draw.rect(screen, (35, 48, 80), guide_box, border_radius=10)
    pygame.draw.rect(screen, (70, 90, 130), guide_box, width=2, border_radius=10)

    g_title = font_section.render("Phím tắt trong game:", True, (255, 215, 0))
    g_line1 = font_info.render("- Phím R: Chơi lại ván mới", True, WHITE)
    g_line2 = font_info.render("- Phím M: Quay về Menu chính", True, WHITE)
    g_line3 = font_info.render("- Phím Q: Thoát game", True, WHITE)

<<<<<<< HEAD
    screen.blit(g_title, (guide_box.x + 20, guide_box.y + 10))
    screen.blit(g_line1, (guide_box.x + 20, guide_box.y + 38))
    screen.blit(g_line2, (guide_box.x + 20, guide_box.y + 62))
    screen.blit(g_line3, (guide_box.x + 20, guide_box.y + 86))

    return btn_human, btn_bot, btn_x, btn_o, mode_buttons, count_buttons, start_bot_btn
=======
    screen.blit(g_title, (guide_box.x + 20, guide_box.y + 12))
    screen.blit(g_line1, (guide_box.x + 20, guide_box.y + 40))
    screen.blit(g_line2, (guide_box.x + 20, guide_box.y + 65))
    screen.blit(g_line3, (guide_box.x + 20, guide_box.y + 90))

    return btn_x, btn_o, buttons
>>>>>>> faaced254f948e56ed9f9bb5161ce627b09df0db
    
#Board class
class Board:
    def __init__(self, size):
        self.size = size
        self.board = [[' ' for _ in range(size)] for _ in range(size)]

    def is_valid_move(self, row, col):
        return 0 <= row < 20 and 0 <= col < 20 and self.board[row][col] == ' '

    def make_move(self, row, col, player):
        if self.is_valid_move(row, col):
            self.board[row][col] = player
            return True
        return False

    def check_win(self, r, c, player):
        direction = [
            (0, 1),
            (1, 0),
            (1, 1),
            (1, -1)
        ]
        
        for drow, dcol in direction:
            count = 1
            
            i = 1
            while True:
                nrow = r + drow * i
                ncol = c + dcol * i
                
                if (0 <= nrow < self.size) and (0 <= ncol < self.size) and (self.board[nrow][ncol] == player):
                    count += 1
                    i += 1
                else:
                    break
            
            j = 1
            while True:
                nrow = r - drow * j
                ncol = c - dcol * j
                
                if (0 <= nrow < self.size) and (0 <= ncol < self.size) and (self.board[nrow][ncol] == player):
                    count += 1
                    j += 1
                else:
                    break
                    
            if count >= 5:
                return True
        return False
             
    def get_empty_cell(self):
        empty_cell = []
        for r in range(len(self.board)):
            for c in range(len(self.board)):
                if self.board[r][c] == ' ':
                    empty_cell.append((r, c))
        return empty_cell
    
    def undo_move(self, r, c):
        self.board[r][c] = ' '
        
class BaseAI:
    def __init__(self, symbol):
        self.symbol = symbol
        self.symbol_of_opponent = 'O' if symbol == 'X' else 'X'
    @abstractmethod
    def get_move(self, board):
        pass   

class RandomAI(BaseAI): #Random AI --very weak
    def __init__(self, symbol):
        super().__init__(symbol)
    def get_move(self, board):
        empty_cell = Board.get_empty_cell(board)   
        ai_row, ai_col = random.choice(empty_cell)
        
        return ai_row, ai_col

class AlphaBetaAI(BaseAI):
    def __init__(self, symbol, depth):
        super().__init__(symbol)
        self.depth = depth
        
    def get_move(self, board):
        candidate_moves = self.get_candidate_move(board)
        
        for r, c in candidate_moves:
            board.make_move(r, c, self.symbol)
            if board.check_win(r, c, self.symbol):
                board.undo_move(r, c)
                return (r, c)
            board.undo_move(r, c)

        # 2. ƯU TIÊN 2: Bắt buộc CHẶN NGAY nếu người chơi chuẩn bị thắng (3 hoặc 4 quân)
        for r, c in candidate_moves:
            board.make_move(r, c, self.symbol_of_opponent)
            if board.check_win(r, c, self.symbol_of_opponent):
                board.undo_move(r, c)
                return (r, c)  # Chặn ngay lập tức!
            board.undo_move(r, c)
            
        best_score = float('-inf')
        best_move = None
        alpha = float('-inf')
        beta = float('inf')
        for r, c in candidate_moves:
            board.make_move(r, c, self.symbol)
            
            score = self._alpha_beta(board, self.depth - 1, alpha, beta, False, (r, c), self.symbol)
            board.undo_move(r, c)
            
            if score > best_score:
                best_score = score
                best_move = (r, c)
            alpha = max(alpha, best_score)
            
        return best_move
    
    def get_candidate_move(self, board, distance = 1):
        candidates = set()
        
        for r in range(board.size):
            for c in range(board.size):
                if board.board[r][c] != ' ':
                   
                    for drow in range(-distance, distance + 1):
                        for dcol in range(-distance, distance + 1):
                            if drow == 0 and dcol == 0:
                                continue
                            nrow = r + drow
                            ncol = c + dcol
                            
                            if 0 <= ncol < board.size and 0 <= nrow < board.size and board.board[nrow][ncol] == ' ':
                                candidates.add((nrow, ncol))
        if not candidates:
            return [(board.size // 2, board.size // 2)]
        return list(candidates)
    
    def _alpha_beta(self, board, depth, alpha, beta, is_maximizing, last_move, player_symbol):
        if last_move is not None:
            if board.check_win(last_move[0], last_move[1], player_symbol):
                if player_symbol == self.symbol:
                    return patterns_scores["AI_5"]
                else:
                    return patterns_scores["PLAYER_5"]
                
        if depth == 0 or len(board.get_empty_cell()) == 0:
            return evaluate_board(board, self.symbol)

        candidates_move = self.get_candidate_move(board)
        
        if is_maximizing:
            max_eval = -100000000000
            
            for r, c in candidates_move:
                board.make_move(r, c, self.symbol)
                
                eval = self._alpha_beta(board, depth - 1, alpha, beta, False, (r, c), self.symbol)
                board.undo_move(r, c)
                
                max_eval = max(max_eval, eval)
                alpha = max(alpha, eval)
                
                if beta <= alpha:
                    break
            return max_eval
        else:
            min_eval = +100000000000
            
            for r, c in candidates_move:
                board.make_move(r, c, player_symbol)
                
                eval = self._alpha_beta(board, depth - 1, alpha, beta, True, (r, c), self.symbol_of_opponent)
                board.undo_move(r, c)
                
                min_eval = min(min_eval, eval)
                beta = min(beta, eval)
                
                if beta <= alpha:
                    break
            return min_eval

class GreedyBFS_AI(BaseAI):
    def __init__(self, symbol):
        super().__init__(symbol)
    
    def get_candidate_move(self, board, distance = 1):
        candidates = set()
        
        for r in range(board.size):
            for c in range(board.size):
                if board.board[r][c] != ' ':
                    
                    for drow in range(-distance, distance + 1):
                        for dcol in range(-distance, distance + 1):
                            if drow == 0 and dcol == 0:
                                continue
                            nrow = r + drow
                            ncol = c + dcol
                            
                            if 0 <= ncol < board.size and 0 <= nrow < board.size and board.board[nrow][ncol] == ' ':
                                candidates.add((nrow, ncol))
        if not candidates:
            return [(board.size // 2, board.size // 2)]
        return list(candidates)
        
    def get_move(self, board):
        candidate_moves = self.get_candidate_move(board)
                
        for r, c in candidate_moves:
            board.make_move(r, c, self.symbol)
            if board.check_win(r, c, self.symbol):
                board.undo_move(r, c)
                return (r, c)
            board.undo_move(r, c)

        # 2. ƯU TIÊN 2: Bắt buộc CHẶN NGAY nếu người chơi chuẩn bị thắng (3 hoặc 4 quân)
        for r, c in candidate_moves:
            board.make_move(r, c, self.symbol_of_opponent)
            if board.check_win(r, c, self.symbol_of_opponent):
                board.undo_move(r, c)
                return (r, c)  # Chặn ngay lập tức!
            board.undo_move(r, c)
            
        best_score = float('-inf')
        best_move = None

        for r, c in candidate_moves:
            board.make_move(r, c, self.symbol)
            
            score = evaluate_board(board, self.symbol)
            
            if score > best_score:
                best_score = score
                best_move = (r, c)  
            board.undo_move(r, c)
        return best_move
    
def draw_board(screen, board_obj):
    """Hàm View: Đảm nhận vẽ lưới và quân cờ từ dữ liệu của class Board."""
    screen.fill(WHITE)

    # 1. Vẽ các đường lưới
    for i in range(BOARD_SIZE):
        pygame.draw.line(
            screen,
            BLACK,
            (0, i * CELL_SIZE),
            (WIDTH, i * CELL_SIZE),
            1,
        )
        pygame.draw.line(
            screen,
            BLACK,
            (i * CELL_SIZE, 0),
            (i * CELL_SIZE, HEIGHT),
            1,
        )

    # 2. Vẽ quân cờ 'X' và 'O' dựa trên board_obj.board
    font = pygame.font.SysFont('Arial', int(CELL_SIZE * 0.8), bold=True)

    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            symbol = board_obj.board[r][c]
            if symbol != ' ':
                color = RED if symbol == 'X' else BLUE
                text = font.render(symbol, True, color)
                # Căn giữa chữ vào ô
                text_rect = text.get_rect(
                    center=(
                        c * CELL_SIZE + CELL_SIZE // 2,
                        r * CELL_SIZE + CELL_SIZE // 2,
                    )
                )
                screen.blit(text, text_rect)

<<<<<<< HEAD
class RL_AI(BaseAI):
    def __init__(self, symbol, checkpoint_path, board_size=20, n_simulations=500):
        super().__init__(symbol)
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.board_size = board_size
        self.n_simulations = n_simulations
        self.model = PolicyValueNet(board_size).to(self.device)
        self.model.load_state_dict(torch.load(checkpoint_path, map_location=self.device))
        self.model.eval()

        self.mcts = MCTS(self.model, self.device, c_puct=1.5, n_simulations=self.n_simulations)

    def _convert_board(self, main_board, last_move=None):
        rl_board = RLBoard(size=self.board_size, win_length=5)

        for r in range(self.board_size):
            for c in range(self.board_size):
                if main_board.board[r][c] == self.symbol:
                    rl_board.board[r, c] = 1
                    rl_board.move_count += 1
                elif main_board.board[r][c] == self.symbol_of_opponent:
                    rl_board.board[r, c] = -1
                    rl_board.move_count += 1
        rl_board.current_player = 1
        rl_board.last_move = last_move

        return rl_board

    def _creates_open_four(self, main_board, r, c, symbol):
        """Kiểm tra nước vừa đặt tại (r, c) có tạo thành 4 quân liên tiếp hở 2 đầu không."""
        for dr, dc in [(0, 1), (1, 0), (1, 1), (1, -1)]:
            count = 1
            fr, fc = r + dr, c + dc
            while 0 <= fr < main_board.size and 0 <= fc < main_board.size and main_board.board[fr][fc] == symbol:
                count += 1
                fr += dr
                fc += dc

            br, bc = r - dr, c - dc
            while 0 <= br < main_board.size and 0 <= bc < main_board.size and main_board.board[br][bc] == symbol:
                count += 1
                br -= dr
                bc -= dc

            if count == 4:
                front_open = 0 <= fr < main_board.size and 0 <= fc < main_board.size and main_board.board[fr][fc] == ' '
                back_open = 0 <= br < main_board.size and 0 <= bc < main_board.size and main_board.board[br][bc] == ' '
                if front_open and back_open:
                    return True
        return False

    def get_move(self, main_board, last_move=None):
        rl_board = self._convert_board(main_board, last_move=last_move)
        candidate_actions = np.flatnonzero(rl_board.get_candidate_mask(radius=2))

        tactical_checks = [
            (self.symbol, lambda b, r, c, s: b.check_win(r, c, s)),
            (self.symbol_of_opponent, lambda b, r, c, s: b.check_win(r, c, s)),
            (self.symbol, self._creates_open_four),
            (self.symbol_of_opponent, self._creates_open_four),
        ]
        for sym, predicate in tactical_checks:
            for action in candidate_actions:
                row, col = divmod(int(action), self.board_size)
                main_board.make_move(row, col, sym)
                hit = predicate(main_board, row, col, sym)
                main_board.undo_move(row, col)
                if hit:
                    return (row, col)
        if rl_board.move_count < 2:
            probs = self.mcts.get_action_probs(rl_board, temp=0.3)
            best_action = int(np.random.choice(len(probs), p=probs))
        else:
            probs = self.mcts.get_action_probs(rl_board, temp=0)
            best_action = int(np.argmax(probs))
        row, col = divmod(best_action, self.board_size)

        return (row, col)
=======
>>>>>>> faaced254f948e56ed9f9bb5161ce627b09df0db
# ==========================================
# LUỒNG CHẠY CHÍNH (GAME LOOP)
# ==========================================
def main():
<<<<<<< HEAD
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Caro 20x20 AI Game")

    game_board = None
    play_type = "human_vs_bot"
    player_symbol = 'X'
    ai_symbol = 'O'
    num_bot_games = 5
=======
    
    game_board = None
    player_symbol = 'X'
    ai_symbol = 'O'
>>>>>>> faaced254f948e56ed9f9bb5161ce627b09df0db
    current_player = 'X'
    running = True
    game_over = False
    winner_text = ""
    clock = pygame.time.Clock()
    game_state = "Menu"
    ai_player = None
<<<<<<< HEAD
    bot1_player = None
    bot_stats = {"rl": 0, "ab": 0, "draw": 0, "played": 0}
    series_finished = False
    btn_replay, btn_menu = None, None
    last_move = None

    def reset_single_game():
        nonlocal game_board, current_player, game_over, winner_text, last_move
        game_board = Board(size=BOARD_SIZE)
        current_player = 'X'
        game_over = False
        winner_text = ""
        last_move = None

    def reset_bot_series():
        nonlocal bot_stats, series_finished
        bot_stats = {"rl": 0, "ab": 0, "draw": 0, "played": 0}
        series_finished = False
        reset_single_game()

    while running:
        if game_state == "Menu":
            pygame.display.set_caption("Caro 20x20 AI Game")
            btn_human, btn_bot, btn_x, btn_o, mode_buttons, count_buttons, start_bot_btn = draw_menu(
                screen, play_type, player_symbol, num_bot_games
            )
            pygame.display.flip()

=======
    
    while running:
        if game_state == "Menu":
            btn_x, btn_o, buttons = draw_menu(screen, player_symbol)
            pygame.display.flip()
            
>>>>>>> faaced254f948e56ed9f9bb5161ce627b09df0db
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.MOUSEBUTTONDOWN:
                    pos = pygame.mouse.get_pos()
<<<<<<< HEAD
                    if btn_human.collidepoint(pos):
                        play_type = "human_vs_bot"
                    elif btn_bot.collidepoint(pos):
                        play_type = "bot_vs_bot"
                    elif btn_x.collidepoint(pos):
=======
                    # Chọn quân cờ
                    if btn_x.collidepoint(pos):
>>>>>>> faaced254f948e56ed9f9bb5161ce627b09df0db
                        player_symbol = 'X'
                        ai_symbol = 'O'
                    elif btn_o.collidepoint(pos):
                        player_symbol = 'O'
                        ai_symbol = 'X'
<<<<<<< HEAD

                    ckpt_path = Path(__file__).resolve().parent / "rl" / "checkpoints" / "GomokuAI.pth"
                    if play_type == "human_vs_bot":
                        for btn in mode_buttons:
                            if btn["rect"].collidepoint(pos):
                                mode = btn["mode"]
                                bot1_player = None
                                if mode == "easy":
                                    ai_player = RandomAI(symbol=ai_symbol)
                                elif mode == "medium":
                                    ai_player = GreedyBFS_AI(symbol=ai_symbol)
                                elif mode == "hard":
                                    ai_player = AlphaBetaAI(symbol=ai_symbol, depth=2)
                                elif mode == "rl":
                                    ai_player = RL_AI(
                                        symbol=ai_symbol,
                                        checkpoint_path=ckpt_path,
                                        board_size=BOARD_SIZE,
                                        n_simulations=500,
                                    )
                                reset_single_game()
                                game_state = "Playing"
                    else:
                        for c_btn in count_buttons:
                            if c_btn["rect"].collidepoint(pos):
                                num_bot_games = c_btn["count"]
                        if start_bot_btn is not None and start_bot_btn.collidepoint(pos):
                            bot1_player = RL_AI(
                                symbol=player_symbol,
                                checkpoint_path=ckpt_path,
                                board_size=BOARD_SIZE,
                                n_simulations=200,
                            )
                            ai_player = AlphaBetaAI(symbol=ai_symbol, depth=1)
                            reset_bot_series()
                            game_state = "Playing"

        elif game_state == "Playing":
            if bot1_player is not None:
                cur_game = min(bot_stats["played"] + 1, num_bot_games)
                pygame.display.set_caption(
                    f"Caro 20x20 | Ván {cur_game}/{num_bot_games} | "
                    f"RL({player_symbol}): {bot_stats['rl']} - AB({ai_symbol}): {bot_stats['ab']} - Hòa: {bot_stats['draw']}"
                )

=======
                    
                    for btn in buttons:
                        if btn["rect"].collidepoint(pos):
                            mode = btn["mode"]
                            if mode == "easy":
                                ai_player = RandomAI(symbol=ai_symbol)
                            elif mode == "medium":
                                ai_player = GreedyBFS_AI(symbol=ai_symbol)
                            elif mode == "hard":
                                ai_player = AlphaBetaAI(symbol=ai_symbol, depth=1)

                            # Khởi tạo ván mới
                            game_board = Board(size=20)
                            current_player = 'X'
                            game_over = False
                            winner_text = ""
                            game_state = "Playing"
                        
        elif game_state == "Playing":
>>>>>>> faaced254f948e56ed9f9bb5161ce627b09df0db
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
<<<<<<< HEAD
=======
                    # Bấm 'Q' để thoát
>>>>>>> faaced254f948e56ed9f9bb5161ce627b09df0db
                    if event.key == pygame.K_q:
                        running = False
                        pygame.quit()
                        sys.exit()
<<<<<<< HEAD
                    if event.key == pygame.K_r:
                        if bot1_player is not None:
                            reset_bot_series()
                        else:
                            reset_single_game()
                    if event.key == pygame.K_m:
                        game_state = "Menu"

                if event.type == pygame.MOUSEBUTTONDOWN:
                    pos = pygame.mouse.get_pos()
                    if game_over and (bot1_player is None or series_finished):
                        if btn_replay is not None and btn_replay.collidepoint(pos):
                            if bot1_player is not None:
                                reset_bot_series()
                            else:
                                reset_single_game()
                        elif btn_menu is not None and btn_menu.collidepoint(pos):
                            game_state = "Menu"
                    elif not game_over and bot1_player is None and current_player == player_symbol:
                        col = pos[0] // CELL_SIZE
                        row = pos[1] // CELL_SIZE
                        if game_board.make_move(row, col, current_player):
                            last_move = (row, col)
                            
                            if game_board.check_win(row, col, current_player):
                                winner_text = "Player thắng"
                                game_over = True
                            elif len(game_board.get_empty_cell()) == 0:
                                winner_text = "HÒA!"
                                game_over = True
                            else:
                                current_player = ai_symbol

            # Lượt của Bot 1 (RL_AI trong chế độ Bot vs Bot)
            if not game_over and bot1_player is not None and current_player == player_symbol:
                b1_row, b1_col = bot1_player.get_move(game_board, last_move)
                if game_board.make_move(b1_row, b1_col, player_symbol):
                    last_move = (b1_row, b1_col)
                    if game_board.check_win(b1_row, b1_col, player_symbol):
                        bot_stats["rl"] += 1
                        bot_stats["played"] += 1
                        winner_text = f"RL AI ({player_symbol}) THẮNG!"
                        game_over = True
                    elif len(game_board.get_empty_cell()) == 0:
                        bot_stats["draw"] += 1
                        bot_stats["played"] += 1
                        winner_text = "HÒA!"
                        game_over = True
                    else:
                        current_player = ai_symbol
                if num_bot_games < 50:
                    pygame.time.wait(80)

            # Lượt của AI (hoặc Bot 2: AlphaBetaAI)
            elif not game_over and current_player == ai_symbol:
                if isinstance(ai_player, RL_AI):
                    ai_row, ai_col = ai_player.get_move(game_board, last_move)
                else:
                    ai_row, ai_col = ai_player.get_move(game_board)
                if game_board.make_move(ai_row, ai_col, ai_symbol):
                    last_move = (ai_row, ai_col)
                    
                    if game_board.check_win(ai_row, ai_col, ai_symbol):
                        if bot1_player is not None:
                            bot_stats["ab"] += 1
                            bot_stats["played"] += 1
                            winner_text = f"AlphaBeta ({ai_symbol}) THẮNG!"
                        else:
                            winner_text = "AI THẮNG!"
                        game_over = True
                    elif len(game_board.get_empty_cell()) == 0:
                        if bot1_player is not None:
                            bot_stats["draw"] += 1
                            bot_stats["played"] += 1
                        winner_text = "HÒA!"
                        game_over = True
                    else:
                        current_player = player_symbol
                if bot1_player is not None and num_bot_games < 50:
                    pygame.time.wait(80)

            draw_board(screen, game_board)

            if game_over:
                if bot1_player is not None and bot_stats["played"] < num_bot_games:
                    # Tự động chuyển sang ván tiếp theo trong series Bot vs Bot
                    pygame.display.flip()
                    pygame.time.wait(10 if num_bot_games >= 50 else 600)
                    reset_single_game()
                    continue
                elif bot1_player is not None:
                    series_finished = True
                    rl_rate = (bot_stats["rl"] / num_bot_games) * 100
                    ab_rate = (bot_stats["ab"] / num_bot_games) * 100
                    stats_lines = [
                        f"RL AI ({player_symbol}) thắng: {bot_stats['rl']} ({rl_rate:.1f}%)",
                        f"AlphaBeta ({ai_symbol}) thắng: {bot_stats['ab']} ({ab_rate:.1f}%)",
                        f"Hòa: {bot_stats['draw']}",
                    ]
                    btn_replay, btn_menu = draw_winner_overlay(
                        screen,
                        f"TỔNG KẾT {num_bot_games} VÁN",
                        stats_lines=stats_lines,
                        replay_label="Đấu lại loạt mới",
                    )
                else:
                    btn_replay, btn_menu = draw_winner_overlay(screen, winner_text)

            pygame.display.flip()

=======
                    # Bấm 'R' để Reset chơi lại từ đầu
                    if event.key == pygame.K_r:
                        game_board = Board(size=20)
                        current_player = 'X'
                        game_over = False
                        winner_text = ""
                    if event.key == pygame.K_m:
                        game_state = "Menu"
                        
                # Bắt sự kiện Click chuột người chơi
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if not game_over and current_player == player_symbol:
                        pos = pygame.mouse.get_pos()
                        # Chuyển đổi từ Pixel sang tọa độ Hàng - Cột
                        col = pos[0] // CELL_SIZE
                        row = pos[1] // CELL_SIZE
                    
                        # Gọi hàm của class Board
                        if game_board.make_move(row, col, current_player):
                            if game_board.check_win(row, col, current_player):
                                winner_text = "Player thắng"
                                game_over = True
                            else:
                        # Đổi lượt sang AI
                                current_player = ai_symbol

            # Lượt của AI (Tự động đánh khi đến lượt)
            if not game_over and current_player == ai_symbol:
                ai_row, ai_col = ai_player.get_move(game_board)
                    
                if game_board.make_move(ai_row, ai_col, ai_symbol):
                    if game_board.check_win(ai_row, ai_col, ai_symbol):
                        winner_text = "AI THẮNG!"
                        game_over = True
                    else:
                        current_player = player_symbol
            draw_board(screen, game_board)
                    
            if game_over == True:
                draw_winner_overlay(screen, winner_text)
                
            pygame.display.flip()
            
>>>>>>> faaced254f948e56ed9f9bb5161ce627b09df0db
        clock.tick(45)
if __name__ == '__main__':
    main()