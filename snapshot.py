class Snapshot:
    def __init__(self, line_number, code, variables):
        self.line_number = line_number
        self.code = code
        self.variables = variables

    def show(self):
        print(f"Line: {self.line_number}")
        print(f"Code: {self.code}")

        print("Variables:")

        if self.variables:
            for name, value in self.variables.items():
                print(f"  {name} = {value}")
        else:
            print("  No variables")