import random

class Sudoku:
    def __init__(self, difficulty='medium', board=None, original_board=None):
        if board is None:
            self.board = [[0 for _ in range(9)] for _ in range(9)]
            self.difficulty = difficulty
            self.generate_board()
            self.remove_numbers()
            self.original_board = [row[:] for row in self.board]
        else:
            self.board = board
            self.original_board = original_board
            self.difficulty = difficulty

    def print_board(self):
        for i in range(len(self.board)):
            if i % 3 == 0 and i != 0:
                print('- - - - - - - - - - - -')
            for j in range(len(self.board[0])):
                if j % 3 == 0 and j != 0:
                    print(' | ', end='')
                if j == 8:
                    print(self.board[i][j])
                else:
                    print(str(self.board[i][j]) + ' ', end='')

    def find_empty(self):
        for i in range(len(self.board)):
            for j in range(len(self.board[0])):
                if self.board[i][j] == 0:
                    return (i, j)  # row, col
        return None

    def is_valid(self, num, pos):
        # Check row
        for i in range(len(self.board[0])):
            if self.board[pos[0]][i] == num and pos[1] != i:
                return False

        # Check column
        for i in range(len(self.board)):
            if self.board[i][pos[1]] == num and pos[0] != i:
                return False

        # Check box
        box_x = pos[1] // 3
        box_y = pos[0] // 3

        for i in range(box_y*3, box_y*3 + 3):
            for j in range(box_x*3, box_x*3 + 3):
                if self.board[i][j] == num and (i,j) != pos:
                    return False

        return True

    def solve(self):
        find = self.find_empty()
        if not find:
            return True
        else:
            row, col = find

        for num in range(1,10):
            if self.is_valid(num, (row, col)):
                self.board[row][col] = num

                if self.solve():
                    return True

                self.board[row][col] = 0

        return False

    def generate_board(self):
        # Fill diagonal boxes
        for i in range(0, 9, 3):
            self.fill_box(i, i)

        # Fill the rest of the board
        self.fill_remaining(0, 3)

    def fill_box(self, row, col):
        nums = list(range(1, 10))
        random.shuffle(nums)
        for i in range(3):
            for j in range(3):
                self.board[row+i][col+j] = nums.pop()

    def fill_remaining(self, i, j):
        if j >= 9 and i < 8:
            i += 1
            j = 0
        if i >= 9 and j >= 9:
            return True
        if i < 3:
            if j < 3:
                j = 3
        elif i < 6:
            if j == int(i/3)*3:
                j += 3
        else:
            if j == 6:
                i += 1
                j = 0
                if i >= 9:
                    return True

        for num in range(1, 10):
            if self.is_valid(num, (i, j)):
                self.board[i][j] = num
                if self.fill_remaining(i, j+1):
                    return True
                self.board[i][j] = 0

        return False

    def remove_numbers(self):
        # Determine number of cells to remove based on difficulty
        if self.difficulty == 'easy':
            remove_count = 30
        elif self.difficulty == 'hard':
            remove_count = 50
        else:  # medium
            remove_count = 40

        # Get list of all filled cells and shuffle them
        cells = [(i, j) for i in range(9) for j in range(9) if self.board[i][j] != 0]
        random.shuffle(cells)

        cells_removed = 0
        for i, j in cells:
            if cells_removed >= remove_count:
                break
            if self.board[i][j] == 0:
                continue

            # Save the current value
            temp = self.board[i][j]
            self.board[i][j] = 0

            # Check if the puzzle still has exactly one solution
            if self.count_solutions() == 1:
                cells_removed += 1
            else:
                # Restore the value if not unique solution
                self.board[i][j] = temp

        return cells_removed

    def count_solutions(self):
        # Create a copy of the board to work with
        board_copy = [row[:] for row in self.board]
        return self._count_solutions_helper(board_copy)

    def _count_solutions_helper(self, board):
        empty = self._find_empty_in_board(board)
        if not empty:
            return 1  # Found one solution
        row, col = empty

        solutions = 0
        for num in range(1, 10):
            if self._is_valid_in_board(board, num, (row, col)):
                board[row][col] = num
                solutions += self._count_solutions_helper(board)
                board[row][col] = 0  # Backtrack
                if solutions > 1:
                    return solutions  # No need to check further
        return solutions

    def _find_empty_in_board(self, board):
        for i in range(len(board)):
            for j in range(len(board[0])):
                if board[i][j] == 0:
                    return (i, j)  # row, col
        return None

    def _is_valid_in_board(self, board, num, pos):
        # Check row
        for i in range(len(board[0])):
            if board[pos[0]][i] == num and pos[1] != i:
                return False

        # Check column
        for i in range(len(board)):
            if board[i][pos[1]] == num and pos[0] != i:
                return False

        # Check box
        box_x = pos[1] // 3
        box_y = pos[0] // 3

        for i in range(box_y*3, box_y*3 + 3):
            for j in range(box_x*3, box_x*3 + 3):
                if board[i][j] == num and (i,j) != pos:
                    return False

        return True

    def is_original_cell(self, row, col):
        return self.original_board[row][col] != 0

    def make_move(self, row, col, num):
        if self.is_original_cell(row, col):
            return False, "不能修改初始数字!"
        if not self.is_valid(num, (row, col)):
            return False, "这个数字在这里无效!"
        self.board[row][col] = num
        if self.find_empty() is None:
            return True, "恭喜你赢了!"
        return True, "移动成功"