"""The Python receiver of a delivered result: an Arrow Flight server (pyarrow.flight) on
127.0.0.1:0 in the runner's own process, shared by ballista_flight_runner (ballista_flight_py) and
sail_runner --flight (sail_flight_py). The senders are the tasks of the engine with the transport of
genomics-interval-kernels (`flight_stream.rs`, feature `flight`): one `do_put` per partition of a
task, while the task computes.

`do_put` takes the batches of a stream in a loop as the polars-bio runner takes its stream
(`for chunk in reader`): `count` adds up the rows and drops each batch, `checksum` also computes
the checksum batch by batch (bench/checksum.py).

Protocol: the descriptor path is `[token as 16 hex digits, stream id]`; a complete stream ends
with a message that carries only STREAM_END_MARKER as its `app_metadata` (the marker keeps its
historical value, the same for both engines). A stream with another token, a second stream with
the same id and a stream without its end marker are refused (`errors`), and the run fails; the
runner also compares the received rows with the rows the tasks report."""

from __future__ import annotations

import threading
import time

import pyarrow.flight as flight

from bench.checksum import Checksum

#: The app_metadata of the last message of a complete stream (flight_stream.rs of the kernels).
STREAM_END_MARKER = b"ballista-genomics:end-of-stream"
#: The longest a runner waits, after the query has ended, for streams still being read.
FINISH_TIMEOUT_S = 30.0


class FlightReceiver(flight.FlightServerBase):
    """Receives the streams of one run (token) and counts their rows, or checksums them."""

    def __init__(self, op: str, result_mode: str, token: int):
        super().__init__("grpc://127.0.0.1:0")
        self.op, self.token = op, token
        self.checksum = Checksum(op) if result_mode == "checksum" else None
        self.rows = 0
        self.first_batch: float | None = None
        self.last_batch: float | None = None
        self.errors: list[str] = []
        self._streams: set[str] = set()
        self._open = 0
        self._lock = threading.Condition()

    @property
    def url(self) -> str:
        return f"grpc://127.0.0.1:{self.port}"

    def _refuse(self, message: str) -> None:
        with self._lock:
            self.errors.append(message)
        raise flight.FlightServerError(message)

    def do_put(self, context, descriptor, reader, writer):
        path = [part.decode(errors="replace") for part in descriptor.path or []]
        if len(path) != 2:
            self._refuse(f"a stream without the descriptor [token, stream id]: {path}")
        token, stream = path
        try:
            foreign = int(token, 16) != self.token
        except ValueError:
            foreign = True
        if foreign:
            self._refuse(f"foreign token {token}")
        with self._lock:
            duplicate = stream in self._streams
            self._streams.add(stream)
            if not duplicate:
                self._open += 1
        if duplicate:
            self._refuse(f"duplicate stream {stream} (a stream id is sent once)")
        try:
            self._consume(stream, reader)
        finally:
            with self._lock:
                self._open -= 1
                self._lock.notify_all()

    def _consume(self, stream: str, reader) -> None:
        checksum = Checksum(self.op) if self.checksum is not None else None
        rows, ended, first, last = 0, False, None, None
        try:
            for chunk in reader:
                data = chunk.data
                if data is None:
                    metadata = chunk.app_metadata
                    if metadata is not None and metadata.to_pybytes() == STREAM_END_MARKER:
                        ended = True
                    continue
                if ended:
                    self._refuse(f"stream {stream}: a batch after the end marker")
                now = time.time()
                if first is None:
                    first = now
                last = now
                rows += data.num_rows
                if checksum is not None:
                    checksum.update(data)
                del data
        except flight.FlightServerError:
            raise
        except Exception as e:  # noqa: BLE001 - a broken stream is a failed run, with its reason
            self._refuse(f"stream {stream} failed: {type(e).__name__}: {e}")
        if not ended:
            self._refuse(f"stream {stream} ended without its end marker (the sender failed)")
        with self._lock:
            self.rows += rows
            if checksum is not None:
                self.checksum.merge(checksum)
            if first is not None:
                self.first_batch = first if self.first_batch is None else min(self.first_batch, first)
                self.last_batch = last if self.last_batch is None else max(self.last_batch, last)

    def wait_idle(self, timeout_s: float) -> bool:
        """Wait until no stream is being read; False after `timeout_s`."""
        with self._lock:
            return self._lock.wait_for(lambda: self._open == 0, timeout=timeout_s)

    @property
    def streams(self) -> int:
        """The streams admitted so far (one per partition of a task)."""
        with self._lock:
            return len(self._streams)
