import pygame
import sys

# Initialize Pygame
pygame.init()

# Constants
BOARD_SIZE = 8
CELL_SIZE = 80
MARGIN = 60
BOARD_WIDTH = BOARD_SIZE * CELL_SIZE
BOARD_HEIGHT = BOARD_SIZE * CELL_SIZE
CONTROL_HEIGHT = 120
WINDOW_WIDTH = BOARD_WIDTH + 2 * MARGIN
WINDOW_HEIGHT = BOARD_HEIGHT + 2 * MARGIN + CONTROL_HEIGHT

BOARD_OFFSET_X = MARGIN
BOARD_OFFSET_Y = MARGIN

# Colors
WHITE = (240, 217, 181)
BLACK = (181, 136, 99)
QUEEN_COLOR = (0, 0, 0)
ATTACK_COLOR = (255, 0, 0, 128)
COORD_COLOR = (50, 50, 50)
BOARD_BORDER_COLOR = (0, 0, 0)

BUTTON_COLOR = (173, 216, 230)
BUTTON_HOVER = (135, 206, 235)
BUTTON_DISABLED = (169, 169, 169)
TEXT_COLOR = (0, 0, 0)
ERROR_COLOR = (255, 0, 0)
SUCCESS_COLOR = (0, 150, 0)


class EightQueensGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Eight Queens Problem")
        self.clock = pygame.time.Clock()

        # Game state
        self.queens = []
        self.failed_queens = []
        self.show_hints = False
        self.game_over = False
        self.game_won = False
        self.error_message = ""
        self.auto_solving = False
        self.solve_step = 0

        # Fonts
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        self.coord_font = pygame.font.Font(None, 28)
        self.message_font = pygame.font.Font(None, 32)

        # Create centered buttons
        self._create_buttons()

    def _create_buttons(self):
        """Create and position buttons in the center of the window"""
        button_y = BOARD_OFFSET_Y + BOARD_HEIGHT + 50
        button_width = 100
        button_height = 40
        button_spacing = 10
        total_width = 4 * button_width + 3 * button_spacing
        start_x = (WINDOW_WIDTH - total_width) // 2

        self.reset_button = pygame.Rect(start_x, button_y, button_width, button_height)
        self.hint_button = pygame.Rect(start_x + button_width + button_spacing, button_y, button_width, button_height)
        self.solve_button = pygame.Rect(start_x + 2 * (button_width + button_spacing), button_y, button_width,
                                        button_height)
        self.exit_button = pygame.Rect(start_x + 3 * (button_width + button_spacing), button_y, button_width,
                                       button_height)

    def is_safe_position(self, row, col):
        """Check if a position is safe from all existing queens"""
        for q_row, q_col in self.queens:
            if q_row == row or q_col == col or abs(q_row - row) == abs(q_col - col):
                return False
        return True

    def get_attacking_queens(self, target_row, target_col):
        """Identify queens that attack the given position"""
        return [i for i, (q_row, q_col) in enumerate(self.queens)
                if q_row == target_row or q_col == target_col or abs(q_row - target_row) == abs(q_col - target_col)]

    def get_attack_positions(self):
        """Get all positions under attack by current queens"""
        attacked = set()
        for q_row, q_col in self.queens:
            # Add row and column positions
            for i in range(BOARD_SIZE):
                attacked.add((q_row, i))
                attacked.add((i, q_col))

            # Add diagonal positions
            for i in range(-BOARD_SIZE, BOARD_SIZE + 1):
                # Main diagonal
                r, c = q_row + i, q_col + i
                if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE:
                    attacked.add((r, c))
                # Anti-diagonal
                r, c = q_row + i, q_col - i
                if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE:
                    attacked.add((r, c))
        return attacked

    def find_solution(self):
        """Attempt to find a solution from the current state using backtracking"""
        solution = self.queens[:]
        return solution if self._complete_solution(solution) else None

    def _complete_solution(self, solution):
        """Recursively build a solution with backtracking"""
        if len(solution) >= 8:
            return True
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                if (row, col) not in solution and self._is_safe_for_solution(solution, row, col):
                    solution.append((row, col))
                    if self._complete_solution(solution):
                        return True
                    solution.pop()
        return False

    def _is_safe_for_solution(self, solution, row, col):
        """Check if position is safe given a specific list of queens"""
        for q_row, q_col in solution:
            if q_row == row or q_col == col or abs(q_row - row) == abs(q_col - col):
                return False
        return True

    def auto_solve(self):
        """Initiate automatic solving with animation"""
        if self.auto_solving or self.game_over or self.game_won:
            return
        self.solution = self.find_solution()
        if self.solution and len(self.solution) > len(self.queens):
            self.auto_solving = True
            self.solve_step = len(self.queens)
            pygame.time.set_timer(pygame.USEREVENT + 1, 500)
        else:
            self.error_message = "No solution possible from current state!"

    def place_next_queen(self):
        """Place the next queen during auto-solve animation"""
        if self.solution and self.solve_step < len(self.solution):
            row, col = self.solution[self.solve_step]
            if (row, col) not in self.queens:
                self.queens.append((row, col))
            self.solve_step += 1
            if len(self.queens) >= BOARD_SIZE:
                self.auto_solving = False
                self.game_won = True
                self.error_message = "Auto-solve completed! 8 Queens placed successfully!"
                pygame.time.set_timer(pygame.USEREVENT + 1, 0)
        else:
            self.auto_solving = False
            pygame.time.set_timer(pygame.USEREVENT + 1, 0)

    def place_queen(self, row, col):
        """Place a queen manually and check for conflicts or victory"""
        if self.game_over or self.auto_solving or self.game_won or (row, col) in self.queens:
            return

        # Check if position is safe first, then add the queen
        if not self.is_safe_position(row, col):
            # Add queen to show the conflict
            self.queens.append((row, col))
            new_queen_index = len(self.queens) - 1
            self.failed_queens = self.get_attacking_queens(row, col)
            if new_queen_index not in self.failed_queens:
                self.failed_queens.append(new_queen_index)
            self.game_over = True
            self.error_message = "Queen under attack! Game Over"
        else:
            # Position is safe, add the queen
            self.queens.append((row, col))
            if len(self.queens) == 8:
                self.game_won = True
                self.error_message = "Congratulations! 8 Queens placed successfully!"

    def reset_game(self):
        """Reset the game to initial state"""
        self.queens = []
        self.failed_queens = []
        self.game_over = False
        self.game_won = False
        self.error_message = ""
        self.auto_solving = False
        self.solve_step = 0
        pygame.time.set_timer(pygame.USEREVENT + 1, 0)

    def toggle_hints(self):
        """Toggle display of attack position hints"""
        if not (self.game_over or self.auto_solving or self.game_won):
            self.show_hints = not self.show_hints

    def get_board_position(self, mouse_pos):
        """Convert mouse position to board row and column"""
        x, y = mouse_pos
        if (x < BOARD_OFFSET_X or x >= BOARD_OFFSET_X + BOARD_WIDTH or
                y < BOARD_OFFSET_Y or y >= BOARD_OFFSET_Y + BOARD_HEIGHT):
            return None, None
        col = (x - BOARD_OFFSET_X) // CELL_SIZE
        row = (y - BOARD_OFFSET_Y) // CELL_SIZE
        return (row, col) if (0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE) else (None, None)

    def draw_coordinates(self):
        """Draw chessboard coordinates (A-H for columns, 1-8 for rows)"""
        # Column labels at bottom
        for col in range(BOARD_SIZE):
            x = BOARD_OFFSET_X + col * CELL_SIZE + CELL_SIZE // 2
            letter = chr(65 + col)
            text = self.coord_font.render(letter, True, COORD_COLOR)
            text_rect = text.get_rect(center=(x, BOARD_OFFSET_Y + BOARD_HEIGHT + 25))
            self.screen.blit(text, text_rect)
        # Row labels at left
        for row in range(BOARD_SIZE):
            y = BOARD_OFFSET_Y + row * CELL_SIZE + CELL_SIZE // 2
            number = str(8 - row)
            text = self.coord_font.render(number, True, COORD_COLOR)
            text_rect = text.get_rect(center=(BOARD_OFFSET_X - 25, y))
            self.screen.blit(text, text_rect)

    def draw_board(self):
        """Draw the chessboard with alternating colors and border"""
        border_rect = pygame.Rect(BOARD_OFFSET_X - 3, BOARD_OFFSET_Y - 3, BOARD_WIDTH + 6, BOARD_HEIGHT + 6)
        pygame.draw.rect(self.screen, BOARD_BORDER_COLOR, border_rect, 6)
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                x = BOARD_OFFSET_X + col * CELL_SIZE
                y = BOARD_OFFSET_Y + row * CELL_SIZE
                color = WHITE if (row + col) % 2 == 0 else BLACK
                pygame.draw.rect(self.screen, color, (x, y, CELL_SIZE, CELL_SIZE))
                pygame.draw.rect(self.screen, (0, 0, 0), (x, y, CELL_SIZE, CELL_SIZE), 1)

    def draw_hints(self):
        """Draw semi-transparent red overlay on attacked positions"""
        if not (self.show_hints and self.queens and not self.game_over and
                not self.auto_solving and not self.game_won):
            return
        attacked = self.get_attack_positions()
        hint_surface = pygame.Surface((CELL_SIZE, CELL_SIZE))
        hint_surface.set_alpha(128)
        hint_surface.fill(ATTACK_COLOR[:3])
        for row, col in attacked:
            if (row, col) not in self.queens:
                x = BOARD_OFFSET_X + col * CELL_SIZE
                y = BOARD_OFFSET_Y + row * CELL_SIZE
                self.screen.blit(hint_surface, (x, y))

    def draw_failed_queens_overlay(self):
        """Draw red overlay on queens involved in a conflict"""
        if not self.failed_queens:
            return
        failed_surface = pygame.Surface((CELL_SIZE, CELL_SIZE))
        failed_surface.set_alpha(150)
        failed_surface.fill((255, 0, 0))
        for idx in self.failed_queens:
            if idx < len(self.queens):
                row, col = self.queens[idx]
                x = BOARD_OFFSET_X + col * CELL_SIZE
                y = BOARD_OFFSET_Y + row * CELL_SIZE
                self.screen.blit(failed_surface, (x, y))

    def draw_queens(self):
        """Draw queens as circles with 'Q' text"""
        for row, col in self.queens:
            x = BOARD_OFFSET_X + col * CELL_SIZE + CELL_SIZE // 2
            y = BOARD_OFFSET_Y + row * CELL_SIZE + CELL_SIZE // 2
            pygame.draw.circle(self.screen, (255, 255, 255), (x, y), CELL_SIZE // 3)
            pygame.draw.circle(self.screen, QUEEN_COLOR, (x, y), CELL_SIZE // 3, 3)
            text = self.font.render("Q", True, QUEEN_COLOR)
            text_rect = text.get_rect(center=(x, y))
            self.screen.blit(text, text_rect)

    def draw_button(self, button_rect, text, enabled=True):
        """Draw a button with hover effect and text"""
        mouse_pos = pygame.mouse.get_pos()
        color = (BUTTON_DISABLED if not enabled else
                 BUTTON_HOVER if button_rect.collidepoint(mouse_pos) else BUTTON_COLOR)
        pygame.draw.rect(self.screen, color, button_rect)
        pygame.draw.rect(self.screen, (0, 0, 0), button_rect, 2)
        text_surface = self.small_font.render(text, True, TEXT_COLOR)
        text_rect = text_surface.get_rect(center=button_rect.center)
        self.screen.blit(text_surface, text_rect)

    def draw_controls(self):
        """Draw buttons and status messages"""
        self.draw_button(self.reset_button, "Reset")
        game_active = not (self.game_over or self.auto_solving or self.game_won)
        self.draw_button(self.hint_button, "Hints Off" if self.show_hints else "Hints On", game_active)
        self.draw_button(self.solve_button, "Solving..." if self.auto_solving else "Auto Solve", game_active)
        self.draw_button(self.exit_button, "Exit")

        status_y = BOARD_OFFSET_Y + BOARD_HEIGHT + 100
        count_text = f"Queens placed: {len(self.queens)}/8"
        count_surface = self.small_font.render(count_text, True, (0, 0, 0))
        self.screen.blit(count_surface, (BOARD_OFFSET_X, status_y))

        if self.error_message:
            color = SUCCESS_COLOR if self.game_won else ERROR_COLOR if self.game_over else (0, 0, 0)
            msg_surface = self.message_font.render(self.error_message, True, color)
            msg_rect = msg_surface.get_rect(midtop=(WINDOW_WIDTH // 2, status_y + 25))
            self.screen.blit(msg_surface, msg_rect)

    def handle_click(self, pos):
        """Process mouse clicks on buttons or board"""
        if self.reset_button.collidepoint(pos):
            self.reset_game()
        elif self.hint_button.collidepoint(pos) and not (self.game_over or self.auto_solving or self.game_won):
            self.toggle_hints()
        elif self.solve_button.collidepoint(pos) and not (self.game_over or self.auto_solving or self.game_won):
            self.auto_solve()
        elif self.exit_button.collidepoint(pos):
            pygame.quit()
            sys.exit()
        elif not (self.auto_solving or self.game_won):
            row, col = self.get_board_position(pos)
            if row is not None:
                self.place_queen(row, col)

    def run(self):
        """Run the main game loop"""
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.handle_click(event.pos)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.reset_game()
                    elif event.key == pygame.K_h and not (self.game_over or self.auto_solving or self.game_won):
                        self.toggle_hints()
                    elif event.key == pygame.K_s and not (self.game_over or self.auto_solving or self.game_won):
                        self.auto_solve()
                    elif event.key in (pygame.K_ESCAPE, pygame.K_q):
                        pygame.quit()
                        sys.exit()
                elif event.type == pygame.USEREVENT + 1:
                    self.place_next_queen()

            self.screen.fill((200, 200, 200))
            self.draw_coordinates()
            self.draw_board()
            self.draw_hints()
            self.draw_queens()
            self.draw_failed_queens_overlay()
            self.draw_controls()
            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = EightQueensGame()
    game.run()
