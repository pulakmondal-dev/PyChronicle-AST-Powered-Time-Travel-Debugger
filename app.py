from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static


class PyChronicleApp(App):

    TITLE = "PyChronicle"
    SUB_TITLE = "Time-Travel Debugger"

    def compose(self) -> ComposeResult:

        yield Header()

        yield Static(
            "PyChronicle is running!",
            id="status"
        )

        yield Footer()


if __name__ == "__main__":

    app = PyChronicleApp()

    app.run()