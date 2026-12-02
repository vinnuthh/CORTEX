
import json
import os
import time
import uuid

from pathlib import Path
from threading import RLock


class ExecutionStore:

    def __init__(
        self,
        storage_dir="data/executions",
        max_save_retries=5,
        retry_delay=0.2
    ):

        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        if (
            not isinstance(max_save_retries, int)
            or isinstance(max_save_retries, bool)
            or max_save_retries < 1
        ):
            raise ValueError(
                "max_save_retries must be a positive integer."
            )

        if (
            not isinstance(retry_delay, (int, float))
            or isinstance(retry_delay, bool)
            or retry_delay < 0
        ):
            raise ValueError(
                "retry_delay must be a non-negative number."
            )

        self.max_save_retries = max_save_retries
        self.retry_delay = retry_delay

        self.lock = RLock()

    def _get_path(self, execution_id):

        if (
            not isinstance(execution_id, str)
            or not execution_id.strip()
            or Path(execution_id).name != execution_id
            or execution_id in {".", ".."}
        ):
            raise ValueError("Invalid execution ID.")

        return self.storage_dir / f"{execution_id}.json"

    def save(self, execution_id, execution_state):

        if not isinstance(execution_state, dict):
            raise ValueError(
                "Execution state must be a dictionary."
            )

        path = self._get_path(execution_id)

        temporary_path = self.storage_dir / (
            f".{execution_id}.{uuid.uuid4().hex}.tmp"
        )

        with self.lock:

            try:

                with temporary_path.open(
                    "x",
                    encoding="utf-8"
                ) as file:

                    json.dump(
                        execution_state,
                        file,
                        indent=4
                    )

                    file.flush()
                    os.fsync(file.fileno())

                last_error = None

                for attempt in range(self.max_save_retries):

                    try:

                        os.replace(
                            str(temporary_path),
                            str(path)
                        )

                        last_error = None
                        break

                    except PermissionError as error:

                        last_error = error

                        if attempt + 1 < self.max_save_retries:
                            time.sleep(self.retry_delay)

                if last_error is not None:
                    raise last_error

            finally:

                try:
                    if temporary_path.exists():
                        temporary_path.unlink()
                except OSError:
                    pass

        return True

    def load(self, execution_id):

        path = self._get_path(execution_id)

        with self.lock:

            if not path.exists():
                return None

            with path.open(
                "r",
                encoding="utf-8"
            ) as file:

                state = json.load(file)

        if not isinstance(state, dict):
            raise ValueError(
                "Stored execution state is invalid."
            )

        return state

    def delete(self, execution_id):

        path = self._get_path(execution_id)

        with self.lock:

            if not path.exists():
                return False

            path.unlink()

        return True

    def exists(self, execution_id):

        path = self._get_path(execution_id)

        with self.lock:
            return path.is_file()
