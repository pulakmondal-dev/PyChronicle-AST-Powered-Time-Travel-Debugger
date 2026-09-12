class SnapshotHistory:

    def __init__(self, snapshots, database):

        self.snapshots = snapshots
        self.database = database
        self.current_index = 0

    def current(self):

        if not self.snapshots:
            return None

        return self.snapshots[self.current_index]

    def current_state(self):

        if not self.snapshots:
            return {}

        snapshot_number = self.current_index + 1

        return self.database.get_state_at_snapshot(
            snapshot_number
        )

    def next(self):

        if self.current_index < len(self.snapshots) - 1:
            self.current_index += 1

        return self.current()

    def previous(self):

        if self.current_index > 0:
            self.current_index -= 1

        return self.current()

    def total(self):

        return len(self.snapshots)

    def position(self):

        if not self.snapshots:
            return 0

        return self.current_index + 1

    def has_next(self):

        return self.current_index < len(self.snapshots) - 1

    def has_previous(self):

        return self.current_index > 0