import ast

from ast_processor import ASTProcessor
from database import Database
from snapshot import Snapshot
from history import SnapshotHistory
from viewer import Viewer
from textual_viewer import PyChronicleTextualApp

TARGET_FILE = "main.py"


# ==========================================
# Create SQLite database
# ==========================================

database = Database()


# ==========================================
# Store snapshots
# ==========================================

snapshots = []


# ==========================================
# Current program state
# ==========================================

current_state = {}


# ==========================================
# Snapshot counter
# ==========================================

snapshot_number = 0


# ==========================================
# Read source code
# ==========================================

with open(TARGET_FILE, "r") as file:
    source_lines = file.readlines()


# ==========================================
# Capture function
# ==========================================

def pychronicle_capture(
    variable_name,
    line_number,
    value
):

    global snapshot_number

    # The next possible snapshot number
    next_snapshot_number = snapshot_number + 1

    print(
        f"[CAPTURE] Snapshot {next_snapshot_number}: "
        f"Line {line_number} | "
        f"{variable_name} = {value}"
    )

    # Try to save the variable
    saved = database.save_variable(
        next_snapshot_number,
        line_number,
        variable_name,
        value
    )

    # If the value did not change,
    # don't create another snapshot
    if not saved:
        return

    # Update snapshot number
    snapshot_number = next_snapshot_number

    # Update current program state
    current_state[variable_name] = value

    # Get source code
    code = source_lines[line_number - 1].strip()

    # Create snapshot with the COMPLETE
    # state of variables at this moment
    snapshot = Snapshot(
        line_number,
        code,
        current_state.copy()
    )

    # Store snapshot
    snapshots.append(snapshot)


# ==========================================
# STEP 1: Process main.py using AST
# ==========================================

processor = ASTProcessor(TARGET_FILE)

tree = processor.process()


# ==========================================
# STEP 2: Add variable value to capture call
# ==========================================

class CaptureValueRewriter(ast.NodeTransformer):

    def visit_Call(self, node):

        node = self.generic_visit(node)

        if (
            isinstance(node.func, ast.Name)
            and node.func.id == "__pychronicle_capture__"
        ):

            variable_name = node.args[0].value

            node.args.append(
                ast.Name(
                    id=variable_name,
                    ctx=ast.Load()
                )
            )

        return node


tree = CaptureValueRewriter().visit(tree)

ast.fix_missing_locations(tree)


# ==========================================
# STEP 3: Compile rewritten program
# ==========================================

compiled_code = compile(
    tree,
    TARGET_FILE,
    "exec"
)


# ==========================================
# STEP 4: Run rewritten program
# ==========================================

print("\n===== Running PyChronicle =====\n")

exec(
    compiled_code,
    {
        "__name__": "__main__",
        "__pychronicle_capture__": pychronicle_capture
    }
)


# ==========================================
# STEP 5: Show SQLite data
# ==========================================

print("\n===== SQLite Timeline =====")

rows = database.get_all()

for row in rows:
    print(row)


# ==========================================
# STEP 6: Create History
# ==========================================

history = SnapshotHistory(
    snapshots,
    database
)


# ==========================================
# STEP 7: Start Textual Viewer
# ==========================================

app = PyChronicleTextualApp(
    history,
    source_lines
)

app.run()


# ==========================================
# STEP 8: Close database
# ==========================================

database.close()