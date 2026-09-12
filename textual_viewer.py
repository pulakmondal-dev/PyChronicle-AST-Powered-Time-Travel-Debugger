from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Header, Footer, Static


class PyChronicleTextualApp(App):

    TITLE = "PyChronicle"
    SUB_TITLE = "Time-Travel Debugger"

    # ==========================================
    # KEYBOARD SHORTCUTS
    # ==========================================

    BINDINGS = [
        ("n", "next_snapshot", "Next"),
        ("p", "previous_snapshot", "Previous"),
        ("q", "quit_app", "Quit"),
    ]

    CSS = """
    Screen {
        layout: vertical;
    }

    #main_area {
        height: 1fr;
    }

    #source_panel {
        width: 2fr;
        border: solid blue;
        padding: 1;
    }

    #variables_panel {
        width: 1fr;
        border: solid green;
        padding: 1;
    }

    #snapshot_panel {
        height: 9;
        border: solid yellow;
        padding: 1;
    }
    """

    def __init__(self, history, source_lines):

        super().__init__()

        self.history = history
        self.source_lines = source_lines

    # ==========================================
    # BUILD USER INTERFACE
    # ==========================================

    def compose(self) -> ComposeResult:

        yield Header()

        with Vertical():

            with Horizontal(id="main_area"):

                yield Static(
                    id="source_panel"
                )

                yield Static(
                    id="variables_panel"
                )

            yield Static(
                id="snapshot_panel"
            )

        yield Footer()

    # ==========================================
    # START APPLICATION
    # ==========================================

    def on_mount(self):

        self.update_screen()

    # ==========================================
    # NEXT SNAPSHOT
    # ==========================================

    def action_next_snapshot(self):

        print("NEXT KEY PRESSED")

        if self.history.has_next():

            self.history.next()

            self.update_screen()

    # ==========================================
    # PREVIOUS SNAPSHOT
    # ==========================================

    def action_previous_snapshot(self):

        print("PREVIOUS KEY PRESSED")

        if self.history.has_previous():

            self.history.previous()

            self.update_screen()

    # ==========================================
    # QUIT APPLICATION
    # ==========================================

    def action_quit_app(self):

        print("QUIT KEY PRESSED")

        self.exit()

    # ==========================================
    # TIMELINE
    # ==========================================

    def create_timeline(self):

        total = self.history.total()

        current = self.history.position()

        if total == 0:

            return "[No snapshots]"

        bar_length = 30

        filled_length = int(
            bar_length * current / total
        )

        empty_length = (
            bar_length - filled_length
        )

        bar = (
            "█" * filled_length
            + "░" * empty_length
        )

        return (
            f"[{bar}] "
            f"{current}/{total}"
        )

    # ==========================================
    # UPDATE SCREEN
    # ==========================================

    def update_screen(self):

        source_panel = self.query_one(
            "#source_panel",
            Static
        )

        variables_panel = self.query_one(
            "#variables_panel",
            Static
        )

        snapshot_panel = self.query_one(
            "#snapshot_panel",
            Static
        )

        current = self.history.current()

        if current is None:

            source_panel.update(
                "No source available."
            )

            variables_panel.update(
                "No variables."
            )

            snapshot_panel.update(
                "No snapshots available."
            )

            return

        # ======================================
        # SOURCE CODE
        # ======================================

        source_text = "SOURCE CODE\n\n"

        for line_number, line in enumerate(
            self.source_lines,
            start=1
        ):

            line = line.rstrip("\n")

            if line_number == current.line_number:

                source_text += (
                    f"[reverse][bold]"
                    f"→ {line_number:3} │ {line}"
                    f"[/bold][/reverse]\n"
                )

            else:

                source_text += (
                    f"  {line_number:3} │ {line}\n"
                )

        source_panel.update(
            source_text
        )

        # ======================================
        # VARIABLES
        # ======================================

        state = self.history.current_state()

        variable_text = "VARIABLES\n\n"

        if state:

            for name, value in state.items():

                variable_text += (
                    f"{name} = {value}\n"
                )

        else:

            variable_text += "No variables"

        variables_panel.update(
            variable_text
        )

        # ======================================
        # SNAPSHOT INFORMATION
        # ======================================

        timeline = self.create_timeline()

        snapshot_text = (
            f"SNAPSHOT "
            f"{self.history.position()} "
            f"/ "
            f"{self.history.total()}\n\n"
            f"{timeline}\n\n"
            "N = Next    "
            "P = Previous    "
            "Q = Quit"
        )

        snapshot_panel.update(
            snapshot_text
        )