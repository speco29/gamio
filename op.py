"""Tic Tac Toe - Pygame edition.

Controls:
  Mouse click  place a mark (or start a new round after a game ends)
  1-9          place a mark by number (same layout as the old terminal game)
  R            restart the round
  Q / Esc      quit
"""
import sys
import pygame

# ---------- layout ----------
BOARD = 600
HEADER = 110
WIDTH, HEIGHT = BOARD, BOARD + HEADER
CELL = BOARD // 3
FPS = 60

# ---------- colours ----------
BG = (24, 26, 34)
PANEL = (32, 35, 46)
LINE = (70, 75, 95)
HOVER = (38, 42, 56)
TEXT = (235, 237, 245)
MUTED = (140, 146, 165)
X_COL = (0, 220, 230)
O_COL = (255, 110, 150)
WIN_COL = (255, 214, 90)

WINS = [(0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6)]


def ease_out(t):
    return 1 - (1 - t) ** 3


def cell_center(i):
    r, c = divmod(i, 3)
    return c * CELL + CELL // 2, HEADER + r * CELL + CELL // 2


def thick_line(surf, color, a, b, width):
    """Line with rounded ends."""
    a = (round(a[0]), round(a[1]))
    b = (round(b[0]), round(b[1]))
    pygame.draw.line(surf, color, a, b, width)
    pygame.draw.circle(surf, color, a, width // 2)
    pygame.draw.circle(surf, color, b, width // 2)


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Tic Tac Toe")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font_big = pygame.font.SysFont("arial", 36, bold=True)
        self.font_small = pygame.font.SysFont("arial", 20)
        self.scores = {"X": 0, "O": 0, "Draws": 0}
        self.reset()

    # ---------- game state ----------
    def reset(self):
        self.board = [None] * 9
        self.placed_at = [0] * 9
        self.turn = 0
        self.winner = None
        self.win_line = None
        self.win_at = 0
        self.is_draw = False

    @property
    def current(self):
        return "X" if self.turn % 2 == 0 else "O"

    @property
    def over(self):
        return self.winner is not None or self.is_draw

    def play(self, i):
        if self.over or self.board[i] is not None:
            return
        now = pygame.time.get_ticks()
        self.board[i] = self.current
        self.placed_at[i] = now
        self.turn += 1

        for a, b, c in WINS:
            if self.board[a] and self.board[a] == self.board[b] == self.board[c]:
                self.winner = self.board[a]
                self.win_line = (a, b, c)
                self.win_at = now
                self.scores[self.winner] += 1
                return
        if self.turn == 9:
            self.is_draw = True
            self.scores["Draws"] += 1

    def cell_at(self, pos):
        x, y = pos
        if y < HEADER or y >= HEIGHT or x < 0 or x >= WIDTH:
            return None
        return ((y - HEADER) // CELL) * 3 + x // CELL

    # ---------- drawing ----------
    def draw_header(self):
        pygame.draw.rect(self.screen, PANEL, (0, 0, WIDTH, HEADER))

        if self.winner:
            who = 1 if self.winner == "X" else 2
            msg, col = f"Player {who} wins!", X_COL if self.winner == "X" else O_COL
            hint = "Click or press R to play again"
        elif self.is_draw:
            msg, col = "It's a draw", TEXT
            hint = "Click or press R to play again"
        else:
            who = 1 if self.current == "X" else 2
            msg = f"Player {who}'s turn"
            col = X_COL if self.current == "X" else O_COL
            hint = "R restart  |  Q quit"

        self.screen.blit(self.font_big.render(msg, True, col), (24, 20))
        self.screen.blit(self.font_small.render(hint, True, MUTED), (24, 72))

        # scoreboard (right-aligned)
        parts = [(f"P1 X: {self.scores['X']}", X_COL),
                 (f"P2 O: {self.scores['O']}", O_COL),
                 (f"Draws: {self.scores['Draws']}", MUTED)]
        x = WIDTH - 24
        for text, color in reversed(parts):
            surf = self.font_small.render(text, True, color)
            x -= surf.get_width()
            self.screen.blit(surf, (x, 72))
            x -= 18

    def draw_grid(self):
        for i in range(1, 3):
            thick_line(self.screen, LINE,
                       (i * CELL, HEADER + 30), (i * CELL, HEIGHT - 30), 6)
            thick_line(self.screen, LINE,
                       (30, HEADER + i * CELL), (WIDTH - 30, HEADER + i * CELL), 6)

    def draw_hover(self):
        if self.over:
            return
        i = self.cell_at(pygame.mouse.get_pos())
        if i is not None and self.board[i] is None:
            cx, cy = cell_center(i)
            rect = pygame.Rect(0, 0, CELL - 30, CELL - 30)
            rect.center = (cx, cy)
            pygame.draw.rect(self.screen, HOVER, rect, border_radius=18)

    def draw_marks(self):
        now = pygame.time.get_ticks()
        for i, mark in enumerate(self.board):
            if mark is None:
                continue
            p = ease_out(min(1.0, (now - self.placed_at[i]) / 250))
            cx, cy = cell_center(i)
            if mark == "X":
                d = 52 * p
                thick_line(self.screen, X_COL, (cx - d, cy - d), (cx + d, cy + d), 14)
                thick_line(self.screen, X_COL, (cx + d, cy - d), (cx - d, cy + d), 14)
            else:
                r = max(2, round(58 * p))
                pygame.draw.circle(self.screen, O_COL, (cx, cy), r, min(12, r))

    def draw_win_line(self):
        if not self.win_line:
            return
        p = ease_out(min(1.0, (pygame.time.get_ticks() - self.win_at) / 400))
        ax, ay = cell_center(self.win_line[0])
        bx, by = cell_center(self.win_line[2])
        # stretch slightly past the end cells
        dx, dy = bx - ax, by - ay
        ax, ay = ax - dx * 0.12, ay - dy * 0.12
        bx, by = bx + dx * 0.12, by + dy * 0.12
        end = (ax + (bx - ax) * p, ay + (by - ay) * p)
        thick_line(self.screen, WIN_COL, (ax, ay), end, 10)

    def draw(self):
        self.screen.fill(BG)
        self.draw_header()
        self.draw_hover()
        self.draw_grid()
        self.draw_marks()
        self.draw_win_line()
        pygame.display.flip()

    # ---------- main loop ----------
    def handle(self, event):
        if event.type == pygame.QUIT:
            return False
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_q, pygame.K_ESCAPE):
                return False
            if event.key == pygame.K_r:
                self.reset()
            elif pygame.K_1 <= event.key <= pygame.K_9:
                self.play(event.key - pygame.K_1)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.over:
                self.reset()
            else:
                i = self.cell_at(event.pos)
                if i is not None:
                    self.play(i)
        return True

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if not self.handle(event):
                    running = False
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()


if __name__ == "__main__":
    Game().run()
    sys.exit()