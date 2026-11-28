#tic tac toe

from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from kivy.clock import Clock
from random import choice

Window.clearcolor = (0.035, 0.045, 0.09, 1)


THEMES = {
    "Dark": {
        "bg": (0.035, 0.045, 0.09, 1),
        "cell": (0.10, 0.13, 0.22, 1),
        "text": (1, 1, 1, 1),
        "accent": (0.25, 0.65, 1, 1),
        "win": (0.10, 0.65, 0.40, 1),
    },
    "Neon": {
        "bg": (0.025, 0.015, 0.08, 1),
        "cell": (0.12, 0.04, 0.20, 1),
        "text": (0.2, 1, 0.9, 1),
        "accent": (0.8, 0.2, 1, 1),
        "win": (0.1, 0.8, 0.7, 1),
    },
    "Light": {
        "bg": (0.92, 0.94, 0.98, 1),
        "cell": (0.80, 0.85, 0.93, 1),
        "text": (0.08, 0.10, 0.18, 1),
        "accent": (0.15, 0.35, 0.8, 1),
        "win": (0.15, 0.65, 0.3, 1),
    }
}


class TicTacToe(App):

    def build(self):
        self.title = "Tic Tac Toe Pro"

        self.board = [""] * 9
        self.player = "X"
        self.game_over = False

        self.mode = "Computer"
        self.difficulty = "Hard"
        self.theme_name = "Dark"

        self.scores = {"X": 0, "O": 0, "Draw": 0}
        self.winning_lines = [
            (0, 1, 2), (3, 4, 5), (6, 7, 8),
            (0, 3, 6), (1, 4, 7), (2, 5, 8),
            (0, 4, 8), (2, 4, 6)
        ]

        self.colors = THEMES[self.theme_name]

        root = BoxLayout(
            orientation="vertical",
            padding=dp(14),
            spacing=dp(9)
        )

        self.root = root

        self.title_label = Label(
            text="[b]TIC TAC TOE[/b]",
            markup=True,
            font_size=sp(29),
            color=self.colors["text"],
            size_hint_y=None,
            height=dp(48)
        )
        root.add_widget(self.title_label)

        self.subtitle = Label(
            text="ULTIMATE EDITION",
            font_size=sp(12),
            color=self.colors["accent"],
            size_hint_y=None,
            height=dp(22)
        )
        root.add_widget(self.subtitle)

        # Scoreboard
        score_box = BoxLayout(
            size_hint_y=None,
            height=dp(65),
            spacing=dp(7)
        )

        self.score_labels = {}

        for key in ["X", "O", "Draw"]:
            box = BoxLayout(orientation="vertical")

            label = Label(
                text=key,
                font_size=sp(13),
                color=self.colors["text"]
            )

            value = Label(
                text="0",
                font_size=sp(22),
                bold=True,
                color=self.colors["accent"]
            )

            self.score_labels[key] = value
            box.add_widget(label)
            box.add_widget(value)
            score_box.add_widget(box)

        root.add_widget(score_box)

        # Game mode
        settings = BoxLayout(
            size_hint_y=None,
            height=dp(43),
            spacing=dp(7)
        )

        self.mode_spinner = Spinner(
            text="Computer",
            values=("Computer", "2 Players"),
            background_color=self.colors["cell"],
            color=self.colors["text"]
        )
        self.mode_spinner.bind(text=self.change_mode)

        self.level_spinner = Spinner(
            text="Hard",
            values=("Easy", "Medium", "Hard"),
            background_color=self.colors["cell"],
            color=self.colors["text"]
        )
        self.level_spinner.bind(text=self.change_level)

        settings.add_widget(self.mode_spinner)
        settings.add_widget(self.level_spinner)
        root.add_widget(settings)

        # Status
        self.status = Label(
            text="Player X's turn",
            font_size=sp(17),
            bold=True,
            color=self.colors["text"],
            size_hint_y=None,
            height=dp(35)
        )
        root.add_widget(self.status)

        # Game board
        self.grid = GridLayout(
            cols=3,
            rows=3,
            spacing=dp(7),
            size_hint=(1, 1)
        )

        self.cells = []

        for i in range(9):
            cell = Button(
                text="",
                font_size=sp(42),
                bold=True,
                background_normal="",
                background_color=self.colors["cell"],
                color=self.colors["text"]
            )

            cell.bind(on_release=lambda btn, index=i:
                      self.make_move(index))

            self.cells.append(cell)
            self.grid.add_widget(cell)

        root.add_widget(self.grid)

        # Theme selection
        self.theme_spinner = Spinner(
            text="Dark",
            values=("Dark", "Neon", "Light"),
            size_hint_y=None,
            height=dp(42),
            background_color=self.colors["cell"],
            color=self.colors["text"]
        )
        self.theme_spinner.bind(text=self.change_theme)
        root.add_widget(self.theme_spinner)

        # Buttons
        controls = BoxLayout(
            size_hint_y=None,
            height=dp(48),
            spacing=dp(8)
        )

        restart = Button(
            text="New Round",
            background_normal="",
            background_color=self.colors["accent"]
        )
        restart.bind(on_release=self.restart_round)

        reset = Button(
            text="Reset Scores",
            background_normal="",
            background_color=(0.65, 0.20, 0.25, 1)
        )
        reset.bind(on_release=self.reset_scores)

        controls.add_widget(restart)
        controls.add_widget(reset)
        root.add_widget(controls)

        self.update_theme()
        return root

    # Player move
    def make_move(self, index):
        if self.game_over:
            return

        if self.board[index] != "":
            return

        self.board[index] = self.player
        self.cells[index].text = self.player

        self.cells[index].color = (
            self.colors["accent"] if self.player == "X"
            else self.colors["text"]
        )

        result = self.check_winner()

        if result:
            return

        self.player = "O" if self.player == "X" else "X"

        self.status.text = f"Player {self.player}'s turn"

        if self.mode == "Computer" and self.player == "O":
            Clock.schedule_once(self.computer_move, 0.4)

    # AI move
    def computer_move(self, dt):
        if self.game_over:
            return

        if self.difficulty == "Easy":
            move = self.random_move()

        elif self.difficulty == "Medium":
            move = self.find_best_move()
            if move is None or choice([True, False]):
                move = self.random_move()

        else:
            move = self.find_best_move()

        if move is not None:
            self.make_move(move)

    def random_move(self):
        empty = [
            i for i in range(9)
            if self.board[i] == ""
        ]

        return choice(empty) if empty else None

    # Minimax AI
    def minimax(self, board, is_max):
        winner = self.get_winner(board)

        if winner == "O":
            return 10

        if winner == "X":
            return -10

        if "" not in board:
            return 0

        if is_max:
            best = -1000

            for i in range(9):
                if board[i] == "":
                    board[i] = "O"
                    score = self.minimax(board, False)
                    board[i] = ""
                    best = max(best, score)

            return best

        else:
            best = 1000

            for i in range(9):
                if board[i] == "":
                    board[i] = "X"
                    score = self.minimax(board, True)
                    board[i] = ""
                    best = min(best, score)

            return best

    def find_best_move(self):
        best_score = -1000
        best_move = None

        for i in range(9):
            if self.board[i] == "":
                self.board[i] = "O"
                score = self.minimax(self.board, False)
                self.board[i] = ""

                if score > best_score:
                    best_score = score
                    best_move = i

        return best_move

    # Winner checking
    def get_winner(self, board):
        for a, b, c in self.winning_lines:
            if board[a] and board[a] == board[b] == board[c]:
                return board[a]

        return None

    def check_winner(self):
        for line in self.winning_lines:
            a, b, c = line

            if (
                self.board[a]
                and self.board[a] == self.board[b]
                == self.board[c]
            ):
                winner = self.board[a]
                self.game_over = True

                self.scores[winner] += 1
                self.update_scores()

                self.status.text = f"Player {winner} Wins!"

                for index in line:
                    self.cells[index].background_color = (
                        self.colors["win"]
                    )

                return True

        if "" not in self.board:
            self.game_over = True
            self.scores["Draw"] += 1
            self.update_scores()
            self.status.text = "It's a Draw!"
            return True

        return False

    # Scoreboard
    def update_scores(self):
        for key in self.score_labels:
            self.score_labels[key].text = str(
                self.scores[key]
            )

    # Restart round
    def restart_round(self, instance):
        self.board = [""] * 9
        self.player = "X"
        self.game_over = False

        for cell in self.cells:
            cell.text = ""
            cell.background_color = self.colors["cell"]
            cell.color = self.colors["text"]

        self.status.text = "Player X's turn"

    def reset_scores(self, instance):
        self.scores = {"X": 0, "O": 0, "Draw": 0}
        self.update_scores()
        self.restart_round(instance)

    # Settings
    def change_mode(self, spinner, value):
        self.mode = value
        self.restart_round(None)

        if value == "2 Players":
            self.level_spinner.disabled = True
        else:
            self.level_spinner.disabled = False

    def change_level(self, spinner, value):
        self.difficulty = value

    # Theme
    def change_theme(self, spinner, value):
        self.theme_name = value
        self.colors = THEMES[value]
        self.update_theme()

    def update_theme(self):
        Window.clearcolor = self.colors["bg"]

        self.title_label.color = self.colors["text"]
        self.status.color = self.colors["text"]
        self.subtitle.color = self.colors["accent"]

        for cell in self.cells:
            cell.background_color = self.colors["cell"]
            cell.color = self.colors["text"]

        for label in self.score_labels.values():
            label.color = self.colors["accent"]

        self.restart_round(None)


if __name__ == "__main__":
    TicTacToe().run()
    
