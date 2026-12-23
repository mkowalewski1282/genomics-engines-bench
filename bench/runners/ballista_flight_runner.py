"""Ballista runner with the result received in Python (result mode stream, external receiver).

The runner starts an Arrow Flight server (pyarrow.flight) on 127.0.0.1:0 in its own process and
runs `bench_client --result-mode stream-<mode> --stream-to grpc://127.0.0.1:PORT --stream-token
HEX` with the scenario, in the runner's environment and working directory. Every task of the last
Ballista stage sends its result batches to the server while they are computed
(engines/ballista-genomics: src/result_stream.rs, src/flight_stream.rs, TECHNICAL.md "Result
delivery"); `do_put` takes them in a loop like the polars-bio runner takes its stream
(`for chunk in reader`): `count` adds up the rows and drops each batch, `checksum` also
computes the checksum batch by batch (bench/checksum.py).

Protocol: the descriptor path is `[token as 16 hex digits, stream id]`; a complete stream ends
with a message that carries only STREAM_END_MARKER as its `app_metadata`. A stream with another
token, a second stream with the same id and a stream without its end marker are refused, and
the run fails; so does a difference between the received rows and the rows the tasks report
(bench_client's `rows`).

Time: `t_total_s` is bench_client's own (monotonic) time of the query, from just before it sends
the query to the query's end. A task ends only after this receiver has answered its stream, so
the last batch is received before the query ends: the query's end is the later of the two
events, as with bench_client's built-in receiver. The start of the bench_client process is
excluded, as process start-up and imports are in the polars-bio runner; its connections to the
cluster are not (Ballista connects while the query runs). `phases.first_batch_s`, `phases.last_batch_s`: the first and the last received batch,
placed on the wall clock of the host from `extra.t_submit_unix` (bench_client's wall-clock
instant of sending the query; no batches → t_total_s); `extra.clock_skew` is true when the last
batch lands more than 10 ms after the query's end, i.e. the wall clock stepped during the run. Peak memory: this process (VmHWM, reset before bench_client starts) plus
bench_client's `peak_rss_bytes`. `extra.result_mode` is `stream-count` or `stream-checksum`, as
bench_client names the mode; `extra.receiver` is `python`.
"""

from __future__ import annotations

import json
import secrets
import subprocess
import sys
from pathlib import Path

from bench.metrics import peak_rss, reset_peak_rss
from bench.runners.flight_receiver import FINISH_TIMEOUT_S, STREAM_END_MARKER, FlightReceiver  # noqa: F401
from bench.runners.common import main_guard, parse_scenario, report_line, scenario_parser

PROG = "ballista_flight_runner"
#: A last batch later than the query's end by more than this means the wall clock stepped.
CLOCK_SKEW_S = 0.010


def run(op: str, left: Path, right: Path | None, cols: tuple[str, str, str], result_mode: str,
        bench_client: Path) -> str:
    token = secrets.randbits(64)
    receiver = FlightReceiver(op, result_mode, token)
    try:
        command = [str(bench_client), "--op", op, "--left", str(left)]
        if right is not None:
            command += ["--right", str(right)]
        command += [
            "--cols", ",".join(cols), "--result-mode", f"stream-{result_mode}",
            "--stream-to", receiver.url, "--stream-token", f"{token:x}",
        ]
        reset_peak_rss()
        done = subprocess.run(command, capture_output=True, text=True)
        own_peak = peak_rss()
        if done.returncode != 0:
            stderr = [line for line in done.stderr.splitlines() if line.strip()]
            refused = f"; the receiver refused: {'; '.join(receiver.errors)}" if receiver.errors else ""
            raise RuntimeError(
                f"bench_client exited with code {done.returncode}: "
                f"{stderr[-1] if stderr else '(empty stderr)'}{refused}"
            )
        lines = [line for line in done.stdout.splitlines() if line.strip()]
        report = json.loads(lines[-1])
        if not receiver.wait_idle(FINISH_TIMEOUT_S):
            raise RuntimeError(f"streams still open {FINISH_TIMEOUT_S:.0f} s after bench_client exited")
        if receiver.errors:
            raise RuntimeError("; ".join(receiver.errors))
        if receiver.rows != report["rows"]:
            raise RuntimeError(
                f"received {receiver.rows} rows, the tasks reported {report['rows']} "
                "(a stream is missing, or a retried task sent its rows twice)"
            )
        extra = report["extra"]
        t_submit, t_done = extra["t_submit_unix"], extra["t_done_unix"]
        t_total_s = report["t_total_s"]
        since = lambda t: t_total_s if t is None else t - t_submit  # noqa: E731
        clock_skew = since(receiver.last_batch) > t_total_s + CLOCK_SKEW_S
        return report_line(
            rows=receiver.rows,
            checksum=None if receiver.checksum is None else receiver.checksum.hex(),
            t_total_s=t_total_s,
            peak_rss_bytes=own_peak + report["peak_rss_bytes"],
            phases={"first_batch_s": since(receiver.first_batch), "last_batch_s": since(receiver.last_batch)},
            extra={
                "target_partitions": extra["target_partitions"],
                "checksum_s": 0.0,
                "result_mode": f"stream-{result_mode}",
                "receiver": "python",
                "stream_rows": report["rows"],
                "t_submit_unix": t_submit,
                "t_done_unix": t_done,
                "clock_skew": clock_skew,
            },
        )
    finally:
        receiver.shutdown()


def main(argv: list[str] | None = None) -> int:
    parser = scenario_parser(PROG, "One scenario on a Ballista cluster, the result received in Python.")
    parser.add_argument(
        "--result-mode", choices=("count", "checksum"), required=True,
        help="count: rows only, every batch dropped at once; checksum: also the checksum, batch by batch",
    )
    parser.add_argument("--bench-client", type=Path, required=True, help="the bench_client binary")
    args = parse_scenario(parser, argv)
    return main_guard(
        PROG,
        lambda: run(args.op, args.left, args.right, args.cols, args.result_mode, args.bench_client),
    )


if __name__ == "__main__":
    sys.exit(main())
