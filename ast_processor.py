import ast


class ASTProcessor(ast.NodeTransformer):

    def __init__(self, filename):
        self.filename = filename
        self.source_code = ""
        self.tree = None

    def load_file(self):

        with open(self.filename, "r") as file:
            self.source_code = file.read()

    def parse(self):

        self.tree = ast.parse(
            self.source_code,
            filename=self.filename
        )

    def create_capture_call(self, variable_name, line_number):

        return ast.Expr(
            value=ast.Call(
                func=ast.Name(
                    id="__pychronicle_capture__",
                    ctx=ast.Load()
                ),
                args=[
                    ast.Constant(value=variable_name),
                    ast.Constant(value=line_number)
                ],
                keywords=[]
            )
        )

    # ------------------------------------------
    # Normal assignment
    # ------------------------------------------

    def visit_Assign(self, node):

        node = self.generic_visit(node)

        new_nodes = [node]

        for target in node.targets:

            if isinstance(target, ast.Name):

                capture_call = self.create_capture_call(
                    target.id,
                    node.lineno
                )

                new_nodes.append(capture_call)

        return new_nodes

    # ------------------------------------------
    # For loop variable
    # ------------------------------------------

    def visit_For(self, node):

        node = self.generic_visit(node)

        if isinstance(node.target, ast.Name):

            capture_call = self.create_capture_call(
                node.target.id,
                node.target.lineno
            )

            node.body.insert(0, capture_call)

        return node

    # ------------------------------------------
    # Rewrite AST
    # ------------------------------------------

    def rewrite(self):

        self.tree = self.visit(self.tree)

        ast.fix_missing_locations(self.tree)

        return self.tree

    # ------------------------------------------
    # Process file
    # ------------------------------------------

    def process(self):

        self.load_file()

        self.parse()

        self.rewrite()

        return self.tree


if __name__ == "__main__":

    processor = ASTProcessor("main.py")

    tree = processor.process()

    print("\n===== Original / Rewritten AST =====")

    print(
        ast.unparse(tree)
    )