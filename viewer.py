class Viewer:

    def __init__(self, history):

        self.history = history

    def show(self):

        print("\n" + "=" * 45)
        print("              PyChronicle")
        print("=" * 45)

        print(
            f"Snapshot {self.history.position()} "
            f"/ {self.history.total()}"
        )

        print()

        current = self.history.current()

        if current:

            print(f"Line: {current.line_number}")
            print(f"Code: {current.code}")

            print("\nHistorical Variables:")

            state = self.history.current_state()

            if state:

                for name, value in state.items():
                    print(f"  {name} = {value}")

            else:

                print("  No variables")

        else:

            print("No snapshots available.")

        print("=" * 45)

    def run(self):

        while True:

            self.show()

            print("\nCommands:")
            print("  n = Next")
            print("  p = Previous")
            print("  q = Quit")

            command = input("\nEnter command: ").lower().strip()

            if command == "n":

                if self.history.has_next():
                    self.history.next()

                else:
                    print("\nAlready at the last snapshot.")

            elif command == "p":

                if self.history.has_previous():
                    self.history.previous()

                else:
                    print("\nAlready at the first snapshot.")

            elif command == "q":

                print("\nExiting PyChronicle...")
                break