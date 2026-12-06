"""The shared Python receiver of a delivered result (bench/runners/flight_receiver.py).

ballista_flight_runner (ballista_flight_py) and sail_runner --flight (sail_flight_py) both use it;
their own tests drive it end to end, these drive it directly with a Flight client that sends as
the tasks do (tests/bench/fake_flight_client.py: descriptor path [token, stream id], end marker)."""

from __future__ import annotations

import pyarrow.flight as flight
import pytest

from bench.checksum import Checksum
from bench.runners.flight_receiver import FINISH_TIMEOUT_S, STREAM_END_MARKER, FlightReceiver
from tests.bench import fake_flight_client
from tests.bench.fake_flight_client import overlap_batches, send

TOKEN = 0x0123_4567_89AB_CDEF
TOKEN_HEX = f"{TOKEN:016x}"


@pytest.fixture
def receiver_of():
    made = []

    def make(result_mode: str = "count") -> tuple[FlightReceiver, flight.FlightClient]:
        receiver = FlightReceiver("overlap", result_mode, TOKEN)
        made.append(receiver)
        return receiver, flight.FlightClient(receiver.url)

    yield make
    for receiver in made:
        receiver.shutdown()


def test_receiver_counts_and_checksums_every_stream(receiver_of):
    receiver, client = receiver_of("checksum")
    expected, total = Checksum("overlap"), 0
    for stream, rows in enumerate([700, 0, 301]):
        batches = overlap_batches(stream, rows)
        send(client, TOKEN_HEX, f"task-{stream}/0", batches)
        for batch in batches:
            expected.update(batch)
        total += rows
    assert receiver.wait_idle(FINISH_TIMEOUT_S)
    assert receiver.errors == []
    assert receiver.rows == total
    assert receiver.streams == 3
    assert receiver.checksum.hex() == expected.hex()
    assert receiver.first_batch is not None and receiver.first_batch <= receiver.last_batch


def test_receiver_in_count_mode_has_no_checksum(receiver_of):
    receiver, client = receiver_of("count")
    send(client, TOKEN_HEX, "task-0/0", overlap_batches(0, 50))
    assert receiver.wait_idle(FINISH_TIMEOUT_S)
    assert (receiver.rows, receiver.checksum, receiver.errors) == (50, None, [])


@pytest.mark.parametrize("case", ["foreign token", "repeated stream id", "no end marker"])
def test_receiver_refuses_a_bad_stream(receiver_of, case):
    receiver, client = receiver_of()
    batches = overlap_batches(0, 10)
    if case == "foreign token":
        with pytest.raises(flight.FlightError):
            send(client, f"{TOKEN ^ 1:016x}", "task-0/0", batches)
    elif case == "repeated stream id":
        send(client, TOKEN_HEX, "task-0/0", batches)
        with pytest.raises(flight.FlightError):
            send(client, TOKEN_HEX, "task-0/0", batches)
    else:
        with pytest.raises(flight.FlightError):
            send(client, TOKEN_HEX, "task-0/0", batches, end=False)
    assert receiver.wait_idle(FINISH_TIMEOUT_S)
    assert len(receiver.errors) == 1, receiver.errors


def test_end_marker_is_the_senders():
    """The historical value: the kernels' sender (flight_stream.rs) and the fake sender agree."""
    assert STREAM_END_MARKER == fake_flight_client.STREAM_END_MARKER == b"ballista-genomics:end-of-stream"
