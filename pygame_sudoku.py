import pygame
import sys
import random
from sudoku_logic import Sudoku

# 初始化Pygame
pygame.init()

# 确保中文显示正常
pygame.font.init()
font_path = pygame.font.match_font('simsun') or pygame.font.get_default_font()

# 游戏常量
WIDTH, HEIGHT = 630, 700
CELL_SIZE = 60
GRID_ORIGIN = (50, 30)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
LIGHT_BLUE = (173, 216, 230)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
DARK_GRAY = (100, 100, 100)
YELLOW = (228, 198, 90)

# 创建屏幕
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('数独游戏')

# 字体设置
def get_font(size):
    return pygame.font.Font(font_path, size)

class PygameSudoku:
    def __init__(self):
        self.difficulty = 'medium'
        self.sudoku = Sudoku(self.difficulty)
        self.selected_cell = None
        self.game_active = True
        self.message = '游戏已开始，请选择难度并点击新游戏'
        self.buttons = self.create_buttons()
        self.highlighted_cells = []
        # 计时器相关属性
        self.timer_started = False
        self.start_time = 0
        self.elapsed_time = 0

    def create_buttons(self):
        buttons = {
            'new_game': pygame.Rect(50, 620, 100, 40),
            'solve': pygame.Rect(170, 620, 100, 40),
            'easy': pygame.Rect(290, 620, 80, 40),
            'medium': pygame.Rect(390, 620, 80, 40),
            'hard': pygame.Rect(490, 620, 80, 40)
        }
        return buttons

    def draw_board(self):
        # 绘制背景
        screen.fill(WHITE)

        # 绘制网格
        for i in range(10):
            line_width = 3 if i % 3 == 0 else 1
            # 水平线
            pygame.draw.line(screen, BLACK, 
                           (GRID_ORIGIN[0], GRID_ORIGIN[1] + i * CELL_SIZE),
                           (GRID_ORIGIN[0] + 9 * CELL_SIZE, GRID_ORIGIN[1] + i * CELL_SIZE),
                           line_width)
            # 垂直线
            pygame.draw.line(screen, BLACK, 
                           (GRID_ORIGIN[0] + i * CELL_SIZE, GRID_ORIGIN[1]),
                           (GRID_ORIGIN[0] + i * CELL_SIZE, GRID_ORIGIN[1] + 9 * CELL_SIZE),
                           line_width)

        # 绘制高亮的相同数字单元格
        for (i, j) in self.highlighted_cells:
            rect = pygame.Rect(
                GRID_ORIGIN[0] + j * CELL_SIZE + 1,
                GRID_ORIGIN[1] + i * CELL_SIZE + 1,
                CELL_SIZE-1,
                CELL_SIZE-1
            )
            pygame.draw.rect(screen, YELLOW, rect)

        # 绘制数字
        for i in range(9):
            for j in range(9):
                value = self.sudoku.board[i][j]
                if value != 0:
                    x = GRID_ORIGIN[0] + j * CELL_SIZE + CELL_SIZE // 2
                    y = GRID_ORIGIN[1] + i * CELL_SIZE + CELL_SIZE // 2
                    font = get_font(24)
                    text_color = BLACK if self.sudoku.original_board[i][j] != 0 else BLUE
                    text = font.render(str(value), True, text_color)
                    text_rect = text.get_rect(center=(x, y))
                    screen.blit(text, text_rect)

        # 绘制选中单元格
        if self.selected_cell:
            row, col = self.selected_cell
            rect = pygame.Rect(
                GRID_ORIGIN[0] + col * CELL_SIZE,
                GRID_ORIGIN[1] + row * CELL_SIZE,
                CELL_SIZE,
                CELL_SIZE
            )
            pygame.draw.rect(screen, LIGHT_BLUE, rect, 3)

        # 绘制按钮
        button_labels = {
            'new_game': '新游戏',
            'solve': '求解',
            'easy': '简单',
            'medium': '中等',
            'hard': '困难'
        }

        for name, rect in self.buttons.items():
            color = GRAY if name != self.difficulty else LIGHT_BLUE
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, BLACK, rect, 2)
            font = get_font(18)
            text = font.render(button_labels[name], True, BLACK)
            text_rect = text.get_rect(center=rect.center)
            screen.blit(text, text_rect)

        # 绘制消息
        font = get_font(20)
        text = font.render(self.message, True, RED)
        screen.blit(text, (50, 585))

        # 绘制耗时
        if self.timer_started or self.elapsed_time > 0:
            minutes = self.elapsed_time // 60
            seconds = self.elapsed_time % 60
            time_text = f'用时: {minutes:02d}:{seconds:02d}'
            time_font = get_font(20)
            # 游戏结束时使用不同颜色显示最终耗时
            color = RED if not self.game_active else BLACK
            time_surface = time_font.render(time_text, True, color)
            screen.blit(time_surface, (WIDTH - 150, 585))

        pygame.display.update()

    def handle_click(self, pos):
        # 检查按钮点击
        for name, rect in self.buttons.items():
            if rect.collidepoint(pos):
                if name == 'new_game':
                    self.sudoku = Sudoku(self.difficulty)
                    self.highlighted_cells = []
                    self.game_active = True
                    # 重置计时器
                    self.timer_started = False
                    self.elapsed_time = 0
                    self.message = f'{self.difficulty}难度游戏已开始，请点击单元格并输入数字'
                elif name == 'solve':
                    # 创建临时数独对象用于求解
                    temp_sudoku = Sudoku(board=[row[:] for row in self.sudoku.board], 
                                         original_board=self.sudoku.original_board)
                    temp_sudoku.solve()
                    self.sudoku.board = temp_sudoku.board
                    self.message = '数独已求解完成'
                elif name in ['easy', 'medium', 'hard']:
                    self.difficulty = name
                    self.highlighted_cells = []
                    self.message = f'已选择{name}难度，请点击新游戏开始'
                return

        # 检查网格点击
        if (GRID_ORIGIN[0] <= pos[0] <= GRID_ORIGIN[0] + 9 * CELL_SIZE and
            GRID_ORIGIN[1] <= pos[1] <= GRID_ORIGIN[1] + 9 * CELL_SIZE):
            col = (pos[0] - GRID_ORIGIN[0]) // CELL_SIZE
            row = (pos[1] - GRID_ORIGIN[1]) // CELL_SIZE
            if 0 <= row < 9 and 0 <= col < 9:
                # 首次点击棋盘，开始计时
                if not self.timer_started and self.game_active:
                    self.timer_started = True
                    self.start_time = pygame.time.get_ticks()
                # 检查是否有数字
                if self.sudoku.board[row][col] == 0:
                    self.selected_cell = (row, col)
                    self.message = f'已选择单元格 ({row+1}, {col+1})，请输入1-9的数字'
                else:
                    # 高亮相同数字
                    self.selected_cell = (row, col)
                    self.highlight_same_numbers(row, col)
            else:
                self.selected_cell = None
        else:
            self.selected_cell = None

    def highlight_same_numbers(self, row, col):
        self.highlighted_cells = []
        target_number = self.sudoku.board[row][col]
        if target_number != 0:
            for i in range(9):
                for j in range(9):
                    if self.sudoku.board[i][j] == target_number:
                        self.highlighted_cells.append((i, j))
        self.message = f'已高亮所有 {target_number} 数字'

    def handle_key(self, key):
        if self.selected_cell and self.game_active:
            row, col = self.selected_cell
            if pygame.K_1 <= key <= pygame.K_9:
                num = key - pygame.K_0
                success, message = self.sudoku.make_move(row, col, num)
                self.message = message
                if success and '恭喜' in message:
                    self.game_active = False
                    # 游戏胜利，停止计时
                    self.timer_started = False
            elif key == pygame.K_BACKSPACE or key == pygame.K_DELETE:
                self.sudoku.board[row][col] = 0
                self.message = '已清除单元格'

    def run(self):
        clock = pygame.time.Clock()
        running = True

        while running:
            # 更新计时器
            if self.timer_started and self.game_active:
                self.elapsed_time = (pygame.time.get_ticks() - self.start_time) // 1000
            self.draw_board()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(event.pos)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    else:
                        self.handle_key(event.key)

            clock.tick(60)

        pygame.quit()
        sys.exit()

if __name__ == '__main__':
    game = PygameSudoku()
    game.run()