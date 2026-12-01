"""Fake `bench_client` for the tests of bench/runners/ballista_flight_runner.py: takes the arguments
of `bench_client --result-mode stream-* --stream-to URL --stream-token HEX`, sends overlap batches
to the receiver as the tasks of the last Ballista stage do (engines/ballista-genomics:
src/flight_stream.rs - descriptor path [token, stream id], end marker) and prints a report like
bench_client with an external receiver.

The batches have the column types DataFusion 55 produces (`string_view` contigs, `int32`
coordinates). Behaviour is controlled by environment variables:

- FAKE_FLIGHT_STREAMS (default 2), FAKE_FLIGHT_ROWS rows per stream (default 1000, batches of
  BATCH_ROWS);
- FAKE_FLIGHT_DUPLICATE=1: the stream of the first task is sent twice under the same id;
- FAKE_FLIGHT_NO_END=1: the first stream ends without the end marker;
- FAKE_FLIGHT_EXTRA_ROWS=N: the report claims N rows more than were sent;
- FAKE_FLIGHT_EMPTY=1: one more stream, with the schema and the end marker only (a task with no
  rows);
- FAKE_FLIGHT_FOREIGN=1: the first stream carries another token;
- FAKE_FLIGHT_T_TOTAL=S: the reported t_total_s (bench_client's monotonic time of the query);
- FAKE_FLIGHT_EXIT=N: exit with code N (after sending) instead of reporting.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time

import pyarrow as pa
import pyarrow.flight as flight

STREAM_END_MARKER = b"ballista-genomics:end-of-stream"
BATCH_ROWS = 300


def overlap_batches(stream: int, rows: int) -> list[pa.RecordBatch]:
    """The batches of stream `stream`: `rows` rows of the normalized overlap schema."""
    batches = []
    for start in range(0, rows, BATCH_ROWS):
        n = min(BATCH_ROWS, rows - start)
        ids = range(start, start + n)
        chrom = lambda k: pa.array([f"chr{(stream + i + k) % 22 + 1}" for i in ids], pa.string_view())  # noqa: E731
        coord = lambda k: pa.array([stream * 100_000 + i * 7 + k for i in ids], pa.int32())  # noqa: E731
        batches.append(pa.record_batch(
            [chrom(0), coord(0), coord(150), chrom(5), coord(20), coord(170)],
            names=["chrom_1", "start_1", "end_1", "chrom_2", "start_2", "end_2"],
        ))
    return batches


def send(client: flight.FlightClient, token: str, stream_id: str, batches, end: bool = True) -> None:
    descriptor = flight.FlightDescriptor.for_path(token, stream_id)
    schema = batches[0].schema if batches else overlap_batches(0, 1)[0].schema
    writer, _ = client.do_put(descriptor, schema)
    for batch in batches:
        writer.write_batch(batch)
    if end:
        writer.write_metadata(pa.py_buffer(STREAM_END_MARKER))
    writer.close()


def main() -> int:
    parser = argparse.ArgumentParser()
    for flag in ("--op", "--left", "--right", "--cols", "--result-mode", "--stream-to", "--stream-token"):
        parser.add_argument(flag)
    args = parser.parse_args()
    streams = int(os.environ.get("FAKE_FLIGHT_STREAMS", "2"))
    rows = int(os.environ.get("FAKE_FLIGHT_ROWS", "1000"))
    token = f"{int(args.stream_token, 16):016x}"
    client = flight.connect(args.stream_to)
    t_submit = time.time()
    try:
        for k in range(streams):
            stream_id = f"TID fake/0.0/{k}.0/0"
            no_end = k == 0 and os.environ.get("FAKE_FLIGHT_NO_END") == "1"
            foreign = k == 0 and os.environ.get("FAKE_FLIGHT_FOREIGN") == "1"
            stream_token = f"{int(token, 16) + 1:016x}" if foreign else token
            send(client, stream_token, stream_id, overlap_batches(k, rows), end=not no_end)
            if k == 0 and os.environ.get("FAKE_FLIGHT_DUPLICATE") == "1":
                send(client, token, stream_id, overlap_batches(k, rows))
        if os.environ.get("FAKE_FLIGHT_EMPTY") == "1":
            send(client, token, f"TID fake/0.0/{streams}.0/0", [])
    except flight.FlightError as e:
        print(f"bench_client: stream refused: {e}", file=sys.stderr)
        return 1
    t_done = time.time()
    if int(os.environ.get("FAKE_FLIGHT_EXIT", "0")):
        print("bench_client: fake failure", file=sys.stderr)
        return int(os.environ["FAKE_FLIGHT_EXIT"])
    reported = streams * rows + int(os.environ.get("FAKE_FLIGHT_EXTRA_ROWS", "0"))
    print(json.dumps({
        "rows": reported, "checksum": None,
        "t_total_s": float(os.environ.get("FAKE_FLIGHT_T_TOTAL", t_done - t_submit)),
        "phases": {"first_batch_s": 0.0},
        "extra": {
            "target_partitions": streams, "checksum_s": 0.0, "result_mode": args.result_mode,
            "receiver": "external", "t_submit_unix": t_submit, "t_done_unix": t_done,
            "stream_rows": reported,
        },
        "peak_rss_bytes": 4096,
    }))
    return 0


if __name__ == "__main__":
    sys.exit(main())
