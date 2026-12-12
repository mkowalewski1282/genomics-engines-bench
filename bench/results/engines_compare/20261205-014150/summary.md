# Series summary

Times are medians of valid measured runs (`t_total_s`, seconds). A trailing `*` in the P column marks a point whose CPUs include SMT siblings (hollow marker in the plots). polars-bio at P = 1 is the single-threaded reference point.

Endpoint - where the clock stops (bench/config.py, VARIANT_ENDPOINT): `compute` - the result is computed and stays in the engine, the client gets only the row counts of the tasks; `deliver to Python` / `deliver to Rust` - every row of the result reaches a client process in that language and is counted there; polars-bio computes in the client's own Python process, its batches pass through Python and are counted (both at once). No variant keeps the result after the run.

## coverage 1-2

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.105 | 0.093 | 0.112 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.091 | 0.086 | 0.093 | 1.15 | 1.15 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.080 | 0.072 | 0.082 | 1.32 | 1.32 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.084 | 0.078 | 0.141 | 1.25 | 1.25 |  |
| ballista | compute | 1 | 5 | 0.096 | 0.095 | 0.243 | 1.00 | 1.09 |  |
| ballista | compute | 2 | 5 | 0.079 | 0.078 | 0.080 | 1.22 | 1.33 |  |
| ballista | compute | 4 | 5 | 0.073 | 0.070 | 0.123 | 1.32 | 1.44 |  |
| ballista | compute | 8* | 5 | 0.074 | 0.072 | 0.095 | 1.30 | 1.41 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.107 | 0.106 | 0.110 | 1.00 | 0.98 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.086 | 0.084 | 0.087 | 1.24 | 1.22 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.077 | 0.075 | 0.078 | 1.39 | 1.37 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.079 | 0.079 | 0.084 | 1.35 | 1.33 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.107 | 0.104 | 0.144 | 1.00 | 0.98 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.086 | 0.082 | 0.087 | 1.25 | 1.23 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.080 | 0.077 | 0.107 | 1.33 | 1.31 |  |
| ballista_flight_rs | deliver to Rust | 8* | 4 | 0.083 | 0.077 | 0.101 | 1.29 | 1.27 |  |
| sail | compute | 1 | 5 | 0.081 | 0.080 | 0.089 | 1.00 | 1.29 |  |
| sail | compute | 2 | 5 | 0.066 | 0.066 | 0.112 | 1.23 | 1.58 |  |
| sail | compute | 4 | 5 | 0.073 | 0.067 | 0.074 | 1.12 | 1.45 |  |
| sail | compute | 8* | 5 | 0.068 | 0.066 | 0.076 | 1.19 | 1.54 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.211 | 0.208 | 0.235 | 1.00 | 0.50 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.177 | 0.170 | 0.182 | 1.20 | 0.60 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.173 | 0.167 | 0.182 | 1.22 | 0.61 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 0.170 | 0.170 | 0.170 | 1.24 | 0.62 |  |

## coverage 2-1

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.130 | 0.115 | 0.162 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.095 | 0.091 | 0.113 | 1.37 | 1.37 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.079 | 0.076 | 0.086 | 1.65 | 1.65 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.080 | 0.071 | 0.082 | 1.64 | 1.64 |  |
| ballista | compute | 1 | 5 | 0.149 | 0.111 | 0.165 | 1.00 | 0.88 |  |
| ballista | compute | 2 | 5 | 0.085 | 0.082 | 0.112 | 1.76 | 1.54 |  |
| ballista | compute | 4 | 5 | 0.071 | 0.068 | 0.135 | 2.10 | 1.85 |  |
| ballista | compute | 8* | 5 | 0.071 | 0.068 | 0.120 | 2.11 | 1.85 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.136 | 0.135 | 0.141 | 1.00 | 0.96 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.096 | 0.087 | 0.099 | 1.43 | 1.36 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.079 | 0.076 | 0.096 | 1.73 | 1.65 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.080 | 0.076 | 0.081 | 1.71 | 1.63 |  |
| ballista_flight_rs | deliver to Rust | 1 | 0 | - | - | - | - | - | validation run invalid: swap: pswpin +4 |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.095 | 0.093 | 0.097 | - | 1.38 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.079 | 0.076 | 0.119 | - | 1.64 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.078 | 0.076 | 0.086 | - | 1.68 |  |
| sail | compute | 1 | 5 | 0.103 | 0.099 | 0.140 | 1.00 | 1.26 |  |
| sail | compute | 2 | 5 | 0.070 | 0.067 | 0.094 | 1.47 | 1.86 |  |
| sail | compute | 4 | 5 | 0.057 | 0.054 | 0.064 | 1.81 | 2.28 |  |
| sail | compute | 8* | 5 | 0.058 | 0.055 | 0.085 | 1.77 | 2.24 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.351 | 0.346 | 0.354 | 1.00 | 0.37 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.268 | 0.265 | 0.273 | 1.31 | 0.49 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.262 | 0.258 | 0.317 | 1.34 | 0.50 |  |
| sail_stream_py | deliver to Python | 8* | 4 | 0.264 | 0.260 | 0.268 | 1.33 | 0.49 |  |

## coverage 3-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.432 | 0.402 | 0.455 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.295 | 0.291 | 0.299 | 1.47 | 1.47 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.245 | 0.234 | 0.262 | 1.77 | 1.77 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.223 | 0.207 | 0.262 | 1.94 | 1.94 |  |
| ballista | compute | 1 | 5 | 0.356 | 0.353 | 0.469 | 1.00 | 1.21 |  |
| ballista | compute | 2 | 5 | 0.249 | 0.226 | 0.277 | 1.43 | 1.74 |  |
| ballista | compute | 4 | 5 | 0.174 | 0.173 | 0.177 | 2.05 | 2.49 |  |
| ballista | compute | 8* | 5 | 0.157 | 0.153 | 0.164 | 2.26 | 2.75 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.450 | 0.444 | 0.518 | 1.00 | 0.96 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.278 | 0.277 | 0.320 | 1.62 | 1.56 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.216 | 0.213 | 0.224 | 2.09 | 2.01 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.199 | 0.197 | 0.204 | 2.26 | 2.17 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.452 | 0.451 | 0.455 | 1.00 | 0.96 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.284 | 0.282 | 0.293 | 1.59 | 1.52 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.216 | 0.215 | 0.237 | 2.09 | 2.00 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.199 | 0.198 | 0.207 | 2.27 | 2.17 |  |
| sail | compute | 1 | 5 | 0.370 | 0.364 | 0.373 | 1.00 | 1.17 |  |
| sail | compute | 2 | 5 | 0.229 | 0.228 | 0.249 | 1.61 | 1.89 |  |
| sail | compute | 4 | 5 | 0.177 | 0.170 | 0.186 | 2.09 | 2.44 |  |
| sail | compute | 8* | 4 | 0.165 | 0.161 | 0.170 | 2.24 | 2.62 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 1.490 | 1.480 | 1.499 | 1.00 | 0.29 |  |
| sail_stream_py | deliver to Python | 2 | 4 | 1.059 | 1.049 | 1.067 | 1.41 | 0.41 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.970 | 0.944 | 0.980 | 1.54 | 0.45 |  |
| sail_stream_py | deliver to Python | 8* | 2 | 0.987 | 0.987 | 0.987 | 1.51 | 0.44 |  |

## coverage 7-3

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.319 | 0.292 | 0.332 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.248 | 0.243 | 0.256 | 1.29 | 1.29 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.209 | 0.199 | 0.215 | 1.53 | 1.53 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.219 | 0.207 | 0.285 | 1.46 | 1.46 |  |
| ballista | compute | 1 | 5 | 0.255 | 0.250 | 0.308 | 1.00 | 1.25 |  |
| ballista | compute | 2 | 5 | 0.194 | 0.190 | 0.244 | 1.32 | 1.65 |  |
| ballista | compute | 4 | 5 | 0.173 | 0.162 | 0.201 | 1.48 | 1.85 |  |
| ballista | compute | 8* | 5 | 0.170 | 0.169 | 0.175 | 1.50 | 1.88 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.298 | 0.296 | 0.302 | 1.00 | 1.07 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.219 | 0.211 | 0.223 | 1.36 | 1.46 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.193 | 0.181 | 0.203 | 1.55 | 1.65 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.195 | 0.190 | 0.511 | 1.53 | 1.64 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.297 | 0.289 | 0.299 | 1.00 | 1.07 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.215 | 0.214 | 0.218 | 1.38 | 1.49 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.191 | 0.180 | 0.195 | 1.56 | 1.67 |  |
| ballista_flight_rs | deliver to Rust | 8* | 4 | 0.194 | 0.191 | 0.218 | 1.54 | 1.65 |  |
| sail | compute | 1 | 5 | 0.261 | 0.253 | 0.276 | 1.00 | 1.22 |  |
| sail | compute | 2 | 5 | 0.205 | 0.196 | 0.214 | 1.28 | 1.56 |  |
| sail | compute | 4 | 5 | 0.177 | 0.167 | 0.183 | 1.47 | 1.80 |  |
| sail | compute | 8* | 5 | 0.184 | 0.177 | 0.188 | 1.42 | 1.74 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 1.034 | 1.018 | 1.057 | 1.00 | 0.31 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.791 | 0.779 | 0.798 | 1.31 | 0.40 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.751 | 0.711 | 0.768 | 1.38 | 0.43 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 0.747 | 0.747 | 0.747 | 1.38 | 0.43 |  |

## coverage 7-8

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.859 | 0.846 | 0.980 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.701 | 0.683 | 0.758 | 1.23 | 1.23 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.667 | 0.651 | 0.707 | 1.29 | 1.29 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.689 | 0.677 | 0.713 | 1.25 | 1.25 |  |
| ballista | compute | 1 | 5 | 0.649 | 0.625 | 0.682 | 1.00 | 1.32 |  |
| ballista | compute | 2 | 5 | 0.584 | 0.568 | 0.641 | 1.11 | 1.47 |  |
| ballista | compute | 4 | 5 | 0.564 | 0.545 | 0.652 | 1.15 | 1.52 |  |
| ballista | compute | 8* | 5 | 0.637 | 0.585 | 0.873 | 1.02 | 1.35 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.669 | 0.660 | 0.708 | 1.00 | 1.28 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.634 | 0.631 | 0.649 | 1.06 | 1.36 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.622 | 0.606 | 0.653 | 1.08 | 1.38 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.643 | 0.625 | 0.681 | 1.04 | 1.34 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.675 | 0.656 | 0.678 | 1.00 | 1.27 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.604 | 0.591 | 0.650 | 1.12 | 1.42 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.630 | 0.571 | 0.674 | 1.07 | 1.36 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.674 | 0.627 | 0.734 | 1.00 | 1.27 |  |
| sail | compute | 1 | 5 | 0.734 | 0.703 | 0.751 | 1.00 | 1.17 |  |
| sail | compute | 2 | 5 | 0.691 | 0.619 | 0.707 | 1.06 | 1.24 |  |
| sail | compute | 4 | 5 | 0.665 | 0.644 | 0.681 | 1.10 | 1.29 |  |
| sail | compute | 8* | 5 | 0.658 | 0.651 | 0.785 | 1.12 | 1.31 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 1.502 | 1.460 | 1.526 | 1.00 | 0.57 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 1.286 | 1.250 | 1.306 | 1.17 | 0.67 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 1.214 | 1.133 | 1.219 | 1.24 | 0.71 |  |
| sail_stream_py | deliver to Python | 8* | 2 | 1.235 | 1.231 | 1.239 | 1.22 | 0.70 |  |

## coverage 8-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 2.327 | 2.313 | 2.475 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 1.276 | 1.262 | 1.365 | 1.82 | 1.82 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.723 | 0.700 | 0.807 | 3.22 | 3.22 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.626 | 0.603 | 0.661 | 3.72 | 3.72 |  |
| ballista | compute | 1 | 5 | 1.924 | 1.850 | 2.058 | 1.00 | 1.21 |  |
| ballista | compute | 2 | 5 | 0.971 | 0.964 | 0.989 | 1.98 | 2.40 |  |
| ballista | compute | 4 | 5 | 0.555 | 0.547 | 0.595 | 3.47 | 4.19 |  |
| ballista | compute | 8* | 5 | 0.427 | 0.421 | 0.444 | 4.50 | 5.44 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 2.447 | 2.431 | 2.464 | 1.00 | 0.95 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 1.345 | 1.327 | 1.355 | 1.82 | 1.73 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.836 | 0.828 | 0.837 | 2.93 | 2.78 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.639 | 0.632 | 0.643 | 3.83 | 3.64 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 2.466 | 2.405 | 2.572 | 1.00 | 0.94 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 1.375 | 1.305 | 1.410 | 1.79 | 1.69 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.850 | 0.833 | 0.867 | 2.90 | 2.74 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.651 | 0.648 | 0.719 | 3.79 | 3.57 |  |
| sail | compute | 1 | 5 | 1.876 | 1.864 | 1.888 | 1.00 | 1.24 |  |
| sail | compute | 2 | 5 | 0.999 | 0.985 | 1.001 | 1.88 | 2.33 |  |
| sail | compute | 4 | 5 | 0.593 | 0.579 | 0.608 | 3.16 | 3.92 |  |
| sail | compute | 8* | 4 | 0.429 | 0.418 | 0.528 | 4.37 | 5.43 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 9.152 | 9.122 | 9.174 | 1.00 | 0.25 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 5.973 | 5.921 | 6.051 | 1.53 | 0.39 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 5.525 | 5.513 | 5.613 | 1.66 | 0.42 |  |
| sail_stream_py | deliver to Python | 8* | 3 | 5.535 | 5.481 | 5.598 | 1.65 | 0.42 |  |

## merge 1

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.030 | 0.028 | 0.072 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.042 | 0.034 | 0.068 | 0.72 | 0.72 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.036 | 0.034 | 0.040 | 0.84 | 0.84 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.043 | 0.042 | 0.047 | 0.69 | 0.69 |  |
| ballista | compute | 1 | 5 | 0.095 | 0.071 | 0.115 | 1.00 | 0.32 |  |
| ballista | compute | 2 | 5 | 0.065 | 0.065 | 0.106 | 1.45 | 0.46 |  |
| ballista | compute | 4 | 5 | 0.069 | 0.065 | 0.113 | 1.37 | 0.44 |  |
| ballista | compute | 8* | 5 | 0.107 | 0.072 | 0.127 | 0.88 | 0.28 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.080 | 0.079 | 0.089 | 1.00 | 0.38 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.071 | 0.069 | 0.102 | 1.13 | 0.43 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.073 | 0.072 | 0.073 | 1.09 | 0.41 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.078 | 0.077 | 0.081 | 1.02 | 0.39 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.080 | 0.079 | 0.097 | 1.00 | 0.38 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.071 | 0.070 | 0.074 | 1.12 | 0.43 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.074 | 0.073 | 0.104 | 1.08 | 0.41 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.079 | 0.077 | 0.124 | 1.01 | 0.38 |  |
| sail | compute | 1 | 5 | 0.061 | 0.059 | 0.069 | 1.00 | 0.49 |  |
| sail | compute | 2 | 5 | 0.068 | 0.068 | 0.072 | 0.90 | 0.44 |  |
| sail | compute | 4 | 5 | 0.068 | 0.065 | 0.073 | 0.91 | 0.45 |  |
| sail | compute | 8* | 5 | 0.067 | 0.064 | 0.099 | 0.91 | 0.45 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.166 | 0.165 | 0.169 | 1.00 | 0.18 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.160 | 0.156 | 0.162 | 1.04 | 0.19 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.158 | 0.154 | 0.167 | 1.05 | 0.19 |  |
| sail_stream_py | deliver to Python | 8* | 2 | 0.161 | 0.158 | 0.163 | 1.03 | 0.19 |  |

## merge 2

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.059 | 0.044 | 0.060 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.054 | 0.051 | 0.057 | 1.09 | 1.09 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.048 | 0.045 | 0.050 | 1.23 | 1.23 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.055 | 0.054 | 0.056 | 1.07 | 1.07 |  |
| ballista | compute | 1 | 5 | 0.125 | 0.102 | 0.147 | 1.00 | 0.47 |  |
| ballista | compute | 2 | 5 | 0.124 | 0.084 | 0.137 | 1.01 | 0.47 |  |
| ballista | compute | 4 | 5 | 0.126 | 0.095 | 0.152 | 1.00 | 0.47 |  |
| ballista | compute | 8* | 5 | 0.119 | 0.117 | 0.164 | 1.05 | 0.49 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.109 | 0.109 | 0.110 | 1.00 | 0.54 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.095 | 0.093 | 0.141 | 1.16 | 0.62 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.106 | 0.102 | 0.111 | 1.03 | 0.55 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.130 | 0.129 | 0.182 | 0.84 | 0.45 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.110 | 0.109 | 0.117 | 1.00 | 0.53 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.094 | 0.093 | 0.100 | 1.17 | 0.62 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.104 | 0.103 | 0.108 | 1.06 | 0.56 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.128 | 0.126 | 0.152 | 0.86 | 0.46 |  |
| sail | compute | 1 | 5 | 0.080 | 0.079 | 0.084 | 1.00 | 0.73 |  |
| sail | compute | 2 | 5 | 0.095 | 0.089 | 0.098 | 0.85 | 0.62 |  |
| sail | compute | 4 | 5 | 0.115 | 0.108 | 0.133 | 0.70 | 0.51 |  |
| sail | compute | 8* | 5 | 0.119 | 0.110 | 0.130 | 0.67 | 0.49 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.204 | 0.202 | 0.208 | 1.00 | 0.29 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.196 | 0.194 | 0.227 | 1.04 | 0.30 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.222 | 0.211 | 0.245 | 0.92 | 0.26 |  |
| sail_stream_py | deliver to Python | 8* | 2 | 0.223 | 0.222 | 0.224 | 0.91 | 0.26 |  |

## merge 3

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.169 | 0.136 | 0.172 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.143 | 0.139 | 0.168 | 1.18 | 1.18 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.122 | 0.113 | 0.134 | 1.38 | 1.38 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.126 | 0.119 | 0.139 | 1.34 | 1.34 |  |
| ballista | compute | 1 | 5 | 0.153 | 0.150 | 0.188 | 1.00 | 1.11 |  |
| ballista | compute | 2 | 5 | 0.100 | 0.099 | 0.142 | 1.53 | 1.70 |  |
| ballista | compute | 4 | 5 | 0.111 | 0.083 | 0.130 | 1.38 | 1.53 |  |
| ballista | compute | 8* | 5 | 0.097 | 0.094 | 0.100 | 1.58 | 1.75 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.154 | 0.152 | 0.171 | 1.00 | 1.10 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.099 | 0.099 | 0.121 | 1.55 | 1.71 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.096 | 0.085 | 0.099 | 1.60 | 1.76 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.099 | 0.096 | 0.100 | 1.55 | 1.70 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.154 | 0.153 | 0.156 | 1.00 | 1.10 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.100 | 0.098 | 0.102 | 1.55 | 1.69 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.087 | 0.084 | 0.098 | 1.78 | 1.95 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.097 | 0.096 | 0.144 | 1.59 | 1.75 |  |
| sail | compute | 1 | 5 | 0.167 | 0.153 | 0.175 | 1.00 | 1.01 |  |
| sail | compute | 2 | 5 | 0.112 | 0.107 | 0.123 | 1.49 | 1.51 |  |
| sail | compute | 4 | 5 | 0.095 | 0.090 | 0.108 | 1.77 | 1.79 |  |
| sail | compute | 8* | 5 | 0.115 | 0.112 | 0.127 | 1.46 | 1.47 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.193 | 0.182 | 0.204 | 1.00 | 0.88 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.146 | 0.139 | 0.165 | 1.32 | 1.16 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.139 | 0.132 | 0.145 | 1.39 | 1.22 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 0.136 | 0.136 | 0.136 | 1.42 | 1.24 |  |

## merge 5

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 4.481 | 4.347 | 4.597 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 3.612 | 3.338 | 4.147 | 1.24 | 1.24 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 2.987 | 2.959 | 3.252 | 1.50 | 1.50 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 3.121 | 3.024 | 3.660 | 1.44 | 1.44 |  |
| ballista | compute | 1 | 5 | 4.520 | 4.199 | 4.695 | 1.00 | 0.99 |  |
| ballista | compute | 2 | 5 | 2.485 | 2.411 | 2.633 | 1.82 | 1.80 |  |
| ballista | compute | 4 | 5 | 1.884 | 1.837 | 1.988 | 2.40 | 2.38 |  |
| ballista | compute | 8* | 4 | 1.904 | 1.887 | 1.928 | 2.37 | 2.35 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 4.089 | 4.083 | 4.231 | 1.00 | 1.10 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 2.531 | 2.473 | 2.598 | 1.62 | 1.77 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 1.909 | 1.877 | 2.017 | 2.14 | 2.35 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 1.981 | 1.936 | 2.006 | 2.06 | 2.26 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 4.204 | 4.200 | 4.226 | 1.00 | 1.07 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 2.516 | 2.461 | 2.541 | 1.67 | 1.78 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 1.934 | 1.901 | 1.936 | 2.17 | 2.32 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 2.028 | 1.956 | 2.124 | 2.07 | 2.21 |  |
| sail | compute | 1 | 5 | 4.634 | 4.553 | 4.659 | 1.00 | 0.97 |  |
| sail | compute | 2 | 5 | 2.833 | 2.815 | 2.869 | 1.64 | 1.58 |  |
| sail | compute | 4 | 5 | 2.275 | 2.207 | 2.316 | 2.04 | 1.97 |  |
| sail | compute | 8* | 3 | 2.426 | 2.360 | 2.576 | 1.91 | 1.85 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 0 | - | - | - | - | - | validation run invalid: swap: pswpin +1 |
| sail_stream_py | deliver to Python | 2 | 5 | 3.440 | 3.370 | 3.580 | - | 1.30 |  |
| sail_stream_py | deliver to Python | 4 | 4 | 2.872 | 2.810 | 2.991 | - | 1.56 |  |
| sail_stream_py | deliver to Python | 8* | 0 | - | - | - | - | - | swap: pswpin +24804 |

## merge 7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.121 | 0.117 | 0.131 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.102 | 0.098 | 0.104 | 1.18 | 1.18 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.090 | 0.085 | 0.094 | 1.34 | 1.34 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.091 | 0.089 | 0.102 | 1.32 | 1.32 |  |
| ballista | compute | 1 | 5 | 0.201 | 0.174 | 0.206 | 1.00 | 0.60 |  |
| ballista | compute | 2 | 5 | 0.141 | 0.139 | 0.192 | 1.42 | 0.85 |  |
| ballista | compute | 4 | 5 | 0.204 | 0.169 | 0.223 | 0.99 | 0.59 |  |
| ballista | compute | 8* | 4 | 0.250 | 0.236 | 0.269 | 0.80 | 0.48 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.190 | 0.189 | 0.192 | 1.00 | 0.63 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.152 | 0.150 | 0.156 | 1.25 | 0.80 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.179 | 0.178 | 0.182 | 1.06 | 0.67 |  |
| ballista_flight_py | deliver to Python | 8* | 4 | 0.256 | 0.254 | 0.257 | 0.74 | 0.47 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.190 | 0.188 | 0.193 | 1.00 | 0.64 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.152 | 0.151 | 0.152 | 1.26 | 0.80 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.193 | 0.182 | 0.193 | 0.99 | 0.63 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.255 | 0.253 | 0.277 | 0.75 | 0.47 |  |
| sail | compute | 1 | 5 | 0.146 | 0.143 | 0.153 | 1.00 | 0.83 |  |
| sail | compute | 2 | 5 | 0.157 | 0.149 | 0.197 | 0.93 | 0.77 |  |
| sail | compute | 4 | 5 | 0.199 | 0.197 | 0.225 | 0.73 | 0.61 |  |
| sail | compute | 8* | 4 | 0.356 | 0.326 | 0.371 | 0.41 | 0.34 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 4 | 0.351 | 0.347 | 0.356 | 1.00 | 0.34 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.334 | 0.324 | 0.349 | 1.05 | 0.36 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.403 | 0.372 | 0.428 | 0.87 | 0.30 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 0.523 | 0.523 | 0.523 | 0.67 | 0.23 |  |

## merge 8

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.767 | 0.757 | 0.922 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.565 | 0.553 | 0.702 | 1.36 | 1.36 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.481 | 0.446 | 0.543 | 1.60 | 1.60 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.493 | 0.487 | 0.539 | 1.55 | 1.55 |  |
| ballista | compute | 1 | 5 | 0.631 | 0.600 | 0.667 | 1.00 | 1.22 |  |
| ballista | compute | 2 | 5 | 0.335 | 0.333 | 0.387 | 1.89 | 2.29 |  |
| ballista | compute | 4 | 5 | 0.279 | 0.246 | 0.287 | 2.26 | 2.75 |  |
| ballista | compute | 8* | 5 | 0.256 | 0.245 | 0.258 | 2.47 | 3.00 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.599 | 0.591 | 0.634 | 1.00 | 1.28 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.347 | 0.337 | 0.359 | 1.73 | 2.21 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.243 | 0.237 | 0.306 | 2.47 | 3.16 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.256 | 0.247 | 0.269 | 2.34 | 2.99 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.593 | 0.592 | 0.616 | 1.00 | 1.29 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.340 | 0.337 | 0.345 | 1.75 | 2.26 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.239 | 0.238 | 0.242 | 2.48 | 3.21 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.254 | 0.251 | 0.287 | 2.34 | 3.02 |  |
| sail | compute | 1 | 5 | 0.777 | 0.758 | 0.818 | 1.00 | 0.99 |  |
| sail | compute | 2 | 5 | 0.442 | 0.429 | 0.475 | 1.76 | 1.73 |  |
| sail | compute | 4 | 5 | 0.318 | 0.308 | 0.324 | 2.44 | 2.41 |  |
| sail | compute | 8* | 5 | 0.320 | 0.294 | 0.324 | 2.43 | 2.40 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.795 | 0.717 | 0.817 | 1.00 | 0.96 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.459 | 0.431 | 0.491 | 1.73 | 1.67 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.338 | 0.330 | 0.355 | 2.35 | 2.27 |  |
| sail_stream_py | deliver to Python | 8* | 2 | 0.324 | 0.322 | 0.325 | 2.46 | 2.37 |  |

## nearest 1-2

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.256 | 0.222 | 0.263 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.199 | 0.190 | 0.205 | 1.29 | 1.29 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.156 | 0.126 | 0.161 | 1.65 | 1.65 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.154 | 0.152 | 0.221 | 1.66 | 1.66 |  |
| ballista | compute | 1 | 5 | 0.280 | 0.247 | 0.331 | 1.00 | 0.91 |  |
| ballista | compute | 2 | 5 | 0.180 | 0.177 | 0.189 | 1.55 | 1.42 |  |
| ballista | compute | 4 | 5 | 0.152 | 0.150 | 0.178 | 1.85 | 1.69 |  |
| ballista | compute | 8* | 5 | 0.149 | 0.142 | 0.179 | 1.87 | 1.71 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.264 | 0.264 | 0.281 | 1.00 | 0.97 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.191 | 0.191 | 0.224 | 1.38 | 1.34 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.161 | 0.160 | 0.162 | 1.64 | 1.59 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.162 | 0.158 | 0.163 | 1.64 | 1.58 |  |
| ballista_flight_rs | deliver to Rust | 1 | 4 | 0.264 | 0.262 | 0.266 | 1.00 | 0.97 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.190 | 0.187 | 0.206 | 1.39 | 1.34 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.161 | 0.158 | 0.165 | 1.64 | 1.59 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.158 | 0.153 | 0.167 | 1.67 | 1.62 |  |
| sail | compute | 1 | 5 | 0.207 | 0.203 | 0.212 | 1.00 | 1.24 |  |
| sail | compute | 2 | 5 | 0.150 | 0.141 | 0.165 | 1.38 | 1.71 |  |
| sail | compute | 4 | 5 | 0.154 | 0.141 | 0.189 | 1.34 | 1.66 |  |
| sail | compute | 8* | 5 | 0.154 | 0.145 | 0.170 | 1.34 | 1.66 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.476 | 0.464 | 0.524 | 1.00 | 0.54 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.360 | 0.352 | 0.366 | 1.32 | 0.71 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.348 | 0.346 | 0.364 | 1.37 | 0.74 |  |
| sail_stream_py | deliver to Python | 8* | 2 | 0.337 | 0.332 | 0.343 | 1.41 | 0.76 |  |

## nearest 2-1

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.221 | 0.205 | 0.240 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.161 | 0.156 | 0.174 | 1.37 | 1.37 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.125 | 0.118 | 0.136 | 1.77 | 1.77 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.133 | 0.123 | 0.165 | 1.66 | 1.66 |  |
| ballista | compute | 1 | 5 | 0.258 | 0.206 | 0.269 | 1.00 | 0.86 |  |
| ballista | compute | 2 | 5 | 0.140 | 0.133 | 0.188 | 1.84 | 1.58 |  |
| ballista | compute | 4 | 5 | 0.143 | 0.103 | 0.165 | 1.80 | 1.54 |  |
| ballista | compute | 8* | 5 | 0.108 | 0.104 | 0.116 | 2.40 | 2.06 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.257 | 0.244 | 0.279 | 1.00 | 0.86 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.165 | 0.159 | 0.185 | 1.56 | 1.34 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.131 | 0.128 | 0.137 | 1.97 | 1.69 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.124 | 0.121 | 0.150 | 2.07 | 1.78 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.247 | 0.243 | 0.282 | 1.00 | 0.90 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.160 | 0.158 | 0.170 | 1.55 | 1.38 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.128 | 0.128 | 0.134 | 1.93 | 1.73 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.124 | 0.121 | 0.130 | 2.00 | 1.79 |  |
| sail | compute | 1 | 5 | 0.189 | 0.184 | 0.221 | 1.00 | 1.17 |  |
| sail | compute | 2 | 5 | 0.114 | 0.113 | 0.122 | 1.66 | 1.94 |  |
| sail | compute | 4 | 5 | 0.086 | 0.083 | 0.132 | 2.20 | 2.57 |  |
| sail | compute | 8* | 4 | 0.093 | 0.088 | 0.095 | 2.03 | 2.37 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.726 | 0.717 | 0.784 | 1.00 | 0.30 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.539 | 0.534 | 0.577 | 1.35 | 0.41 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.516 | 0.513 | 0.528 | 1.41 | 0.43 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 0.518 | 0.518 | 0.518 | 1.40 | 0.43 |  |

## nearest 3-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 1.069 | 1.061 | 1.261 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.678 | 0.666 | 0.844 | 1.58 | 1.58 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.558 | 0.507 | 0.635 | 1.92 | 1.92 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.482 | 0.470 | 0.571 | 2.22 | 2.22 |  |
| ballista | compute | 1 | 5 | 1.034 | 0.978 | 1.074 | 1.00 | 1.03 |  |
| ballista | compute | 2 | 5 | 0.630 | 0.611 | 0.670 | 1.64 | 1.70 |  |
| ballista | compute | 4 | 5 | 0.455 | 0.449 | 0.489 | 2.27 | 2.35 |  |
| ballista | compute | 8* | 5 | 0.475 | 0.445 | 0.485 | 2.17 | 2.25 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 1.132 | 1.124 | 1.143 | 1.00 | 0.94 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.731 | 0.719 | 0.738 | 1.55 | 1.46 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.538 | 0.526 | 0.641 | 2.10 | 1.99 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.534 | 0.506 | 0.560 | 2.12 | 2.00 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 1.144 | 1.131 | 1.149 | 1.00 | 0.94 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.732 | 0.711 | 0.746 | 1.56 | 1.46 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.544 | 0.524 | 0.581 | 2.10 | 1.96 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.552 | 0.518 | 0.564 | 2.07 | 1.94 |  |
| sail | compute | 1 | 5 | 0.936 | 0.915 | 0.963 | 1.00 | 1.14 |  |
| sail | compute | 2 | 5 | 0.566 | 0.555 | 0.583 | 1.65 | 1.89 |  |
| sail | compute | 4 | 5 | 0.413 | 0.399 | 0.444 | 2.27 | 2.59 |  |
| sail | compute | 8* | 5 | 0.386 | 0.379 | 0.411 | 2.42 | 2.77 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 3.262 | 3.244 | 3.426 | 1.00 | 0.33 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 2.261 | 2.203 | 2.308 | 1.44 | 0.47 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 2.083 | 2.040 | 2.123 | 1.57 | 0.51 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 2.071 | 2.071 | 2.071 | 1.58 | 0.52 |  |

## nearest 7-3

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 1.124 | 1.099 | 1.142 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.810 | 0.802 | 0.891 | 1.39 | 1.39 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.684 | 0.589 | 0.706 | 1.64 | 1.64 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.618 | 0.574 | 0.649 | 1.82 | 1.82 |  |
| ballista | compute | 1 | 5 | 1.116 | 1.082 | 1.195 | 1.00 | 1.01 |  |
| ballista | compute | 2 | 5 | 0.806 | 0.790 | 0.829 | 1.39 | 1.39 |  |
| ballista | compute | 4 | 5 | 0.661 | 0.638 | 0.682 | 1.69 | 1.70 |  |
| ballista | compute | 8* | 4 | 0.685 | 0.666 | 0.719 | 1.63 | 1.64 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 1.204 | 1.186 | 1.225 | 1.00 | 0.93 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.891 | 0.838 | 0.937 | 1.35 | 1.26 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.719 | 0.702 | 0.786 | 1.67 | 1.56 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.708 | 0.680 | 0.727 | 1.70 | 1.59 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 1.219 | 1.209 | 1.258 | 1.00 | 0.92 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.884 | 0.877 | 0.885 | 1.38 | 1.27 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.731 | 0.726 | 0.761 | 1.67 | 1.54 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.722 | 0.704 | 0.781 | 1.69 | 1.56 |  |
| sail | compute | 1 | 5 | 0.940 | 0.905 | 0.971 | 1.00 | 1.19 |  |
| sail | compute | 2 | 5 | 0.663 | 0.627 | 0.681 | 1.42 | 1.70 |  |
| sail | compute | 4 | 5 | 0.559 | 0.533 | 0.623 | 1.68 | 2.01 |  |
| sail | compute | 8* | 5 | 0.542 | 0.501 | 0.730 | 1.74 | 2.07 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 2.334 | 2.271 | 2.359 | 1.00 | 0.48 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 1.623 | 1.586 | 1.690 | 1.44 | 0.69 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 1.487 | 1.405 | 1.517 | 1.57 | 0.76 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 1.407 | 1.407 | 1.407 | 1.66 | 0.80 |  |

## nearest 7-8

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 4.507 | 4.400 | 4.537 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 3.491 | 3.243 | 3.712 | 1.29 | 1.29 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 2.722 | 2.529 | 2.905 | 1.66 | 1.66 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 2.523 | 2.517 | 2.567 | 1.79 | 1.79 |  |
| ballista | compute | 1 | 5 | 7.106 | 6.116 | 7.514 | 1.00 | 0.63 |  |
| ballista | compute | 2 | 5 | 7.492 | 6.607 | 9.950 | 0.95 | 0.60 |  |
| ballista | compute | 4 | 1 | 11.664 | 11.664 | 11.664 | 0.61 | 0.39 |  |
| ballista | compute | 8* | 3 | 13.255 | 11.800 | 15.334 | 0.54 | 0.34 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 7.313 | 5.923 | 9.225 | 1.00 | 0.62 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 6.090 | 4.656 | 8.333 | 1.20 | 0.74 |  |
| ballista_flight_py | deliver to Python | 4 | 3 | 7.535 | 6.134 | 7.696 | 0.97 | 0.60 |  |
| ballista_flight_py | deliver to Python | 8* | 4 | 11.547 | 10.215 | 12.166 | 0.63 | 0.39 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 7.501 | 6.343 | 9.419 | 1.00 | 0.60 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 5.492 | 4.183 | 6.463 | 1.37 | 0.82 |  |
| ballista_flight_rs | deliver to Rust | 4 | 4 | 6.671 | 6.028 | 8.708 | 1.12 | 0.68 |  |
| ballista_flight_rs | deliver to Rust | 8* | 2 | 11.746 | 10.898 | 12.594 | 0.64 | 0.38 |  |
| sail | compute | 1 | 5 | 3.986 | 3.946 | 3.995 | 1.00 | 1.13 |  |
| sail | compute | 2 | 5 | 3.042 | 3.028 | 3.074 | 1.31 | 1.48 |  |
| sail | compute | 4 | 5 | 2.621 | 2.584 | 2.680 | 1.52 | 1.72 |  |
| sail | compute | 8* | 1 | 2.554 | 2.554 | 2.554 | 1.56 | 1.76 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 5.391 | 5.372 | 5.460 | 1.00 | 0.84 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 3.818 | 3.803 | 3.868 | 1.41 | 1.18 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 3.371 | 3.303 | 3.868 | 1.60 | 1.34 |  |
| sail_stream_py | deliver to Python | 8* | 0 | - | - | - | - | - | swap: pswpout +10422; swap: pswpin +662 |

## nearest 8-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 8.027 | 7.940 | 8.196 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 4.311 | 4.186 | 4.467 | 1.86 | 1.86 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 2.624 | 2.503 | 2.760 | 3.06 | 3.06 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 1.824 | 1.775 | 1.960 | 4.40 | 4.40 |  |
| ballista | compute | 1 | 5 | 8.212 | 8.118 | 8.241 | 1.00 | 0.98 |  |
| ballista | compute | 2 | 5 | 4.263 | 4.196 | 4.393 | 1.93 | 1.88 |  |
| ballista | compute | 4 | 5 | 2.371 | 2.356 | 2.405 | 3.46 | 3.39 |  |
| ballista | compute | 8* | 5 | 1.655 | 1.622 | 1.769 | 4.96 | 4.85 |  |
| ballista_flight_py | deliver to Python | 1 | 0 | - | - | - | - | - | validation run invalid: swap: pswpin +2 |
| ballista_flight_py | deliver to Python | 2 | 5 | 4.815 | 4.746 | 4.845 | - | 1.67 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 2.824 | 2.805 | 2.836 | - | 2.84 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 2.006 | 1.995 | 2.060 | - | 4.00 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 8.930 | 8.687 | 8.972 | 1.00 | 0.90 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 4.873 | 4.833 | 5.033 | 1.83 | 1.65 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 2.867 | 2.823 | 2.890 | 3.12 | 2.80 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 2.075 | 2.056 | 2.084 | 4.30 | 3.87 |  |
| sail | compute | 1 | 5 | 7.914 | 7.825 | 8.072 | 1.00 | 1.01 |  |
| sail | compute | 2 | 5 | 4.057 | 4.039 | 4.491 | 1.95 | 1.98 |  |
| sail | compute | 4 | 5 | 2.359 | 2.287 | 2.506 | 3.36 | 3.40 |  |
| sail | compute | 8* | 5 | 1.607 | 1.537 | 1.682 | 4.92 | 4.99 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 18.726 | 18.445 | 19.400 | 1.00 | 0.43 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 10.283 | 10.059 | 10.405 | 1.82 | 0.78 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 8.506 | 8.331 | 8.627 | 2.20 | 0.94 |  |
| sail_stream_py | deliver to Python | 8* | 2 | 8.042 | 8.031 | 8.053 | 2.33 | 1.00 |  |

## overlap 1-2

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.156 | 0.131 | 0.181 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.132 | 0.125 | 0.139 | 1.18 | 1.18 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.113 | 0.098 | 0.136 | 1.38 | 1.38 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.106 | 0.100 | 0.114 | 1.47 | 1.47 |  |
| ballista | compute | 1 | 5 | 0.135 | 0.133 | 0.184 | 1.00 | 1.16 |  |
| ballista | compute | 2 | 5 | 0.102 | 0.094 | 0.133 | 1.32 | 1.53 |  |
| ballista | compute | 4 | 5 | 0.082 | 0.078 | 0.088 | 1.65 | 1.91 |  |
| ballista | compute | 8* | 4 | 0.085 | 0.079 | 0.090 | 1.58 | 1.83 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.149 | 0.148 | 0.150 | 1.00 | 1.04 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.111 | 0.100 | 0.112 | 1.34 | 1.40 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.087 | 0.085 | 0.094 | 1.71 | 1.78 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.095 | 0.082 | 0.129 | 1.57 | 1.64 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.150 | 0.146 | 0.151 | 1.00 | 1.04 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.105 | 0.102 | 0.134 | 1.44 | 1.49 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.093 | 0.092 | 0.094 | 1.62 | 1.68 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.093 | 0.093 | 0.141 | 1.61 | 1.67 |  |
| sail | compute | 1 | 5 | 0.126 | 0.123 | 0.126 | 1.00 | 1.24 |  |
| sail | compute | 2 | 5 | 0.091 | 0.086 | 0.140 | 1.38 | 1.71 |  |
| sail | compute | 4 | 5 | 0.080 | 0.077 | 0.081 | 1.58 | 1.96 |  |
| sail | compute | 8* | 5 | 0.081 | 0.078 | 0.127 | 1.55 | 1.92 |  |
| sail_right | compute | 1 | 5 | 0.115 | 0.110 | 0.156 | 1.00 | 1.35 |  |
| sail_right | compute | 2 | 5 | 0.094 | 0.093 | 0.103 | 1.22 | 1.65 |  |
| sail_right | compute | 4 | 5 | 0.090 | 0.084 | 0.099 | 1.28 | 1.74 |  |
| sail_right | compute | 8* | 5 | 0.101 | 0.093 | 0.103 | 1.14 | 1.55 |  |
| sail_stream_py | deliver to Python | 1 | 5 | 0.192 | 0.187 | 0.201 | 1.00 | 0.81 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.145 | 0.142 | 0.153 | 1.32 | 1.07 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.119 | 0.119 | 0.131 | 1.61 | 1.31 |  |
| sail_stream_py | deliver to Python | 8* | 3 | 0.127 | 0.125 | 0.138 | 1.51 | 1.22 |  |

## overlap 2-1

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.148 | 0.134 | 0.183 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.115 | 0.112 | 0.133 | 1.29 | 1.29 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.087 | 0.085 | 0.092 | 1.71 | 1.71 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.095 | 0.082 | 0.144 | 1.55 | 1.55 |  |
| ballista | compute | 1 | 5 | 0.137 | 0.135 | 0.169 | 1.00 | 1.08 |  |
| ballista | compute | 2 | 5 | 0.096 | 0.094 | 0.123 | 1.43 | 1.55 |  |
| ballista | compute | 4 | 5 | 0.089 | 0.079 | 0.123 | 1.55 | 1.68 |  |
| ballista | compute | 8* | 5 | 0.085 | 0.078 | 0.120 | 1.61 | 1.74 |  |
| ballista_flight_py | deliver to Python | 1 | 4 | 0.149 | 0.146 | 0.151 | 1.00 | 1.00 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.110 | 0.100 | 0.111 | 1.36 | 1.36 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.090 | 0.083 | 0.137 | 1.65 | 1.64 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.090 | 0.083 | 0.114 | 1.64 | 1.64 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.152 | 0.149 | 0.153 | 1.00 | 0.98 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.100 | 0.099 | 0.105 | 1.52 | 1.49 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.093 | 0.083 | 0.100 | 1.64 | 1.60 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.090 | 0.088 | 0.101 | 1.69 | 1.65 |  |
| sail | compute | 1 | 5 | 0.123 | 0.122 | 0.134 | 1.00 | 1.20 |  |
| sail | compute | 2 | 5 | 0.091 | 0.085 | 0.102 | 1.36 | 1.64 |  |
| sail | compute | 4 | 5 | 0.077 | 0.074 | 0.083 | 1.61 | 1.93 |  |
| sail | compute | 8* | 5 | 0.080 | 0.076 | 0.117 | 1.55 | 1.86 |  |
| sail_right | compute | 1 | 5 | 0.115 | 0.114 | 0.117 | 1.00 | 1.29 |  |
| sail_right | compute | 2 | 5 | 0.103 | 0.077 | 0.117 | 1.11 | 1.44 |  |
| sail_right | compute | 4 | 5 | 0.065 | 0.061 | 0.085 | 1.76 | 2.27 |  |
| sail_right | compute | 8* | 5 | 0.071 | 0.065 | 0.076 | 1.62 | 2.09 |  |
| sail_stream_py | deliver to Python | 1 | 5 | 0.193 | 0.192 | 0.218 | 1.00 | 0.77 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.150 | 0.145 | 0.159 | 1.29 | 0.99 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.131 | 0.119 | 0.142 | 1.47 | 1.13 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 0.125 | 0.125 | 0.125 | 1.55 | 1.19 |  |

## overlap 3-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.802 | 0.796 | 0.867 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.525 | 0.491 | 0.551 | 1.53 | 1.53 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.399 | 0.379 | 0.426 | 2.01 | 2.01 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.374 | 0.350 | 0.414 | 2.14 | 2.14 |  |
| ballista | compute | 1 | 5 | 0.685 | 0.676 | 0.716 | 1.00 | 1.17 |  |
| ballista | compute | 2 | 5 | 0.439 | 0.432 | 0.476 | 1.56 | 1.83 |  |
| ballista | compute | 4 | 5 | 0.346 | 0.338 | 0.379 | 1.98 | 2.32 |  |
| ballista | compute | 8* | 5 | 0.344 | 0.320 | 0.514 | 1.99 | 2.33 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.941 | 0.936 | 0.946 | 1.00 | 0.85 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.624 | 0.617 | 0.654 | 1.51 | 1.28 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.506 | 0.502 | 0.507 | 1.86 | 1.58 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.534 | 0.509 | 0.586 | 1.76 | 1.50 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.958 | 0.949 | 0.972 | 1.00 | 0.84 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.640 | 0.640 | 0.659 | 1.50 | 1.25 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.553 | 0.522 | 0.576 | 1.73 | 1.45 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.570 | 0.556 | 0.668 | 1.68 | 1.41 |  |
| sail | compute | 1 | 5 | 0.720 | 0.698 | 0.727 | 1.00 | 1.11 |  |
| sail | compute | 2 | 5 | 0.444 | 0.431 | 0.474 | 1.62 | 1.81 |  |
| sail | compute | 4 | 5 | 0.329 | 0.311 | 0.363 | 2.19 | 2.44 |  |
| sail | compute | 8* | 5 | 0.316 | 0.292 | 0.362 | 2.27 | 2.53 |  |
| sail_right | compute | 1 | 5 | 0.703 | 0.693 | 0.750 | 1.00 | 1.14 |  |
| sail_right | compute | 2 | 5 | 0.446 | 0.432 | 0.484 | 1.58 | 1.80 |  |
| sail_right | compute | 4 | 5 | 0.310 | 0.291 | 0.333 | 2.27 | 2.58 |  |
| sail_right | compute | 8* | 5 | 0.284 | 0.270 | 0.304 | 2.48 | 2.82 |  |
| sail_stream_py | deliver to Python | 1 | 4 | 2.709 | 2.666 | 2.712 | 1.00 | 0.30 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 1.756 | 1.737 | 1.772 | 1.54 | 0.46 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 1.600 | 1.550 | 1.640 | 1.69 | 0.50 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 1.714 | 1.714 | 1.714 | 1.58 | 0.47 |  |

## overlap 7-3

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.936 | 0.917 | 1.033 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.665 | 0.626 | 0.722 | 1.41 | 1.41 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.521 | 0.501 | 0.532 | 1.80 | 1.80 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.516 | 0.455 | 0.531 | 1.81 | 1.81 |  |
| ballista | compute | 1 | 5 | 0.709 | 0.678 | 0.762 | 1.00 | 1.32 |  |
| ballista | compute | 2 | 5 | 0.441 | 0.436 | 0.448 | 1.61 | 2.12 |  |
| ballista | compute | 4 | 5 | 0.363 | 0.331 | 0.377 | 1.95 | 2.58 |  |
| ballista | compute | 8* | 5 | 0.355 | 0.352 | 0.378 | 2.00 | 2.64 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.938 | 0.930 | 0.944 | 1.00 | 1.00 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.628 | 0.617 | 0.662 | 1.49 | 1.49 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.516 | 0.504 | 0.643 | 1.82 | 1.82 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.529 | 0.515 | 0.569 | 1.77 | 1.77 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.978 | 0.960 | 1.015 | 1.00 | 0.96 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.643 | 0.641 | 0.655 | 1.52 | 1.46 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.541 | 0.525 | 0.621 | 1.81 | 1.73 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.568 | 0.559 | 0.588 | 1.72 | 1.65 |  |
| sail | compute | 1 | 5 | 0.716 | 0.702 | 0.748 | 1.00 | 1.31 |  |
| sail | compute | 2 | 5 | 0.436 | 0.435 | 0.455 | 1.64 | 2.15 |  |
| sail | compute | 4 | 5 | 0.356 | 0.318 | 0.369 | 2.01 | 2.63 |  |
| sail | compute | 8* | 5 | 0.342 | 0.322 | 0.343 | 2.09 | 2.74 |  |
| sail_right | compute | 1 | 5 | 0.826 | 0.814 | 0.853 | 1.00 | 1.13 |  |
| sail_right | compute | 2 | 0 | - | - | - | - | - | validation run invalid: swap: pswpin +1 |
| sail_right | compute | 4 | 5 | 0.410 | 0.373 | 0.435 | 2.01 | 2.28 |  |
| sail_right | compute | 8* | 5 | 0.398 | 0.388 | 0.410 | 2.08 | 2.35 |  |
| sail_stream_py | deliver to Python | 1 | 5 | 2.734 | 2.660 | 2.745 | 1.00 | 0.34 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 1.742 | 1.738 | 1.751 | 1.57 | 0.54 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 1.633 | 1.561 | 1.703 | 1.67 | 0.57 |  |
| sail_stream_py | deliver to Python | 8* | 2 | 1.660 | 1.630 | 1.690 | 1.65 | 0.56 |  |

## overlap 7-8

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 15.255 | 14.872 | 15.574 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 11.321 | 11.146 | 11.577 | 1.35 | 1.35 |  |
| polars_bio | compute, in-process Python | 4 | 0 | - | - | - | - | - | validation run invalid: swap: pswpout +95 |
| polars_bio | compute, in-process Python | 8 | 0 | - | - | - | - | - | skipped by configuration: memory trial of index_once: swapped out 7.3·10^2 MB and hit the memory guard at P = 8 on 5 GB |
| ballista | compute | 1 | 5 | 10.970 | 10.891 | 11.064 | 1.00 | 1.39 |  |
| ballista | compute | 2 | 5 | 7.192 | 7.128 | 8.507 | 1.53 | 2.12 |  |
| ballista | compute | 4 | 5 | 5.666 | 5.519 | 6.068 | 1.94 | 2.69 |  |
| ballista | compute | 8* | 5 | 5.899 | 5.825 | 5.973 | 1.86 | 2.59 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 26.711 | 26.598 | 26.773 | 1.00 | 0.57 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 19.896 | 19.854 | 19.981 | 1.34 | 0.77 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 18.343 | 18.099 | 18.725 | 1.46 | 0.83 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 19.236 | 19.080 | 19.421 | 1.39 | 0.79 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 28.508 | 28.000 | 28.637 | 1.00 | 0.54 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 22.068 | 21.855 | 22.386 | 1.29 | 0.69 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 20.651 | 20.517 | 21.350 | 1.38 | 0.74 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 21.374 | 21.251 | 21.622 | 1.33 | 0.71 |  |
| sail | compute | 1 | 5 | 15.404 | 15.321 | 15.656 | 1.00 | 0.99 |  |
| sail | compute | 2 | 5 | 8.983 | 8.759 | 9.015 | 1.71 | 1.70 |  |
| sail | compute | 4 | 5 | 6.371 | 6.234 | 6.756 | 2.42 | 2.39 |  |
| sail | compute | 8* | 4 | 6.350 | 6.204 | 6.553 | 2.43 | 2.40 |  |
| sail_right | compute | 1 | 5 | 21.461 | 21.273 | 21.977 | 1.00 | 0.71 |  |
| sail_right | compute | 2 | 5 | 13.977 | 13.411 | 14.328 | 1.54 | 1.09 |  |
| sail_right | compute | 4 | 4 | 11.232 | 11.112 | 11.415 | 1.91 | 1.36 |  |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: memory trial: 8 tasks probing an index of ex-rna (about 257 result rows per probe row) add 3.2 GB to the server in the checksum warm-up at P = 8 on 5 GB, as ballista_right in index_once |
| sail_stream_py | deliver to Python | 1 | 0 | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB, the same growth at P = 1 (memory trial) |
| sail_stream_py | deliver to Python | 2 | 0 | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB, the same growth at P = 1 (memory trial) |
| sail_stream_py | deliver to Python | 4 | 0 | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB, the same growth at P = 1 (memory trial) |
| sail_stream_py | deliver to Python | 8 | 0 | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB, the same growth at P = 1 (memory trial) |

## overlap 8-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 11.540 | 11.316 | 11.562 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 7.659 | 7.575 | 8.037 | 1.51 | 1.51 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 7.006 | 6.527 | 7.076 | 1.65 | 1.65 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 7.378 | 7.120 | 7.693 | 1.56 | 1.56 |  |
| ballista | compute | 1 | 5 | 11.013 | 10.917 | 11.298 | 1.00 | 1.05 |  |
| ballista | compute | 2 | 5 | 7.134 | 7.112 | 7.199 | 1.54 | 1.62 |  |
| ballista | compute | 4 | 5 | 5.710 | 5.402 | 6.370 | 1.93 | 2.02 |  |
| ballista | compute | 8* | 5 | 5.964 | 5.830 | 6.024 | 1.85 | 1.93 |  |
| ballista_flight_py | deliver to Python | 1 | 4 | 26.693 | 26.646 | 27.045 | 1.00 | 0.43 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 19.902 | 19.880 | 20.431 | 1.34 | 0.58 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 18.437 | 18.241 | 18.680 | 1.45 | 0.63 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 19.136 | 19.079 | 19.224 | 1.39 | 0.60 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 28.666 | 27.967 | 28.783 | 1.00 | 0.40 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 22.073 | 21.991 | 22.510 | 1.30 | 0.52 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 20.682 | 20.641 | 20.877 | 1.39 | 0.56 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 21.327 | 21.280 | 21.661 | 1.34 | 0.54 |  |
| sail | compute | 1 | 5 | 15.398 | 15.318 | 15.579 | 1.00 | 0.75 |  |
| sail | compute | 2 | 5 | 9.004 | 8.872 | 9.248 | 1.71 | 1.28 |  |
| sail | compute | 4 | 0 | - | - | - | - | - | validation run invalid: swap: pswpin +1 |
| sail | compute | 8* | 2 | 6.391 | 6.330 | 6.451 | 2.41 | 1.81 |  |
| sail_right | compute | 1 | 5 | 15.442 | 15.253 | 15.485 | 1.00 | 0.75 |  |
| sail_right | compute | 2 | 5 | 8.962 | 8.736 | 9.111 | 1.72 | 1.29 |  |
| sail_right | compute | 4 | 5 | 6.567 | 6.301 | 7.034 | 2.35 | 1.76 |  |
| sail_right | compute | 8* | 5 | 6.350 | 6.218 | 6.374 | 2.43 | 1.82 |  |
| sail_stream_py | deliver to Python | 1 | 0 | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB (memory trial) |
| sail_stream_py | deliver to Python | 2 | 0 | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB (memory trial) |
| sail_stream_py | deliver to Python | 4 | 0 | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB (memory trial) |
| sail_stream_py | deliver to Python | 8 | 0 | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB (memory trial) |

## subtract 1-2

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.082 | 0.070 | 0.121 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.083 | 0.080 | 0.100 | 0.98 | 0.98 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.066 | 0.065 | 0.069 | 1.24 | 1.24 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.074 | 0.069 | 0.080 | 1.10 | 1.10 |  |
| ballista | compute | 1 | 5 | 0.086 | 0.084 | 0.130 | 1.00 | 0.95 |  |
| ballista | compute | 2 | 5 | 0.074 | 0.073 | 0.115 | 1.17 | 1.11 |  |
| ballista | compute | 4 | 5 | 0.070 | 0.068 | 0.089 | 1.24 | 1.17 |  |
| ballista | compute | 8* | 5 | 0.096 | 0.072 | 0.162 | 0.89 | 0.85 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.099 | 0.098 | 0.101 | 1.00 | 0.83 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.084 | 0.079 | 0.087 | 1.18 | 0.98 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.076 | 0.076 | 0.077 | 1.30 | 1.07 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.081 | 0.078 | 0.094 | 1.21 | 1.01 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.101 | 0.097 | 0.105 | 1.00 | 0.81 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.080 | 0.076 | 0.085 | 1.27 | 1.02 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.076 | 0.075 | 0.078 | 1.34 | 1.08 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.080 | 0.077 | 0.107 | 1.27 | 1.02 |  |
| sail | compute | 1 | 5 | 0.073 | 0.072 | 0.073 | 1.00 | 1.12 |  |
| sail | compute | 2 | 5 | 0.073 | 0.061 | 0.110 | 0.99 | 1.12 |  |
| sail | compute | 4 | 5 | 0.066 | 0.062 | 0.075 | 1.11 | 1.24 |  |
| sail | compute | 8* | 5 | 0.067 | 0.062 | 0.107 | 1.09 | 1.23 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.252 | 0.247 | 0.300 | 1.00 | 0.32 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.204 | 0.202 | 0.235 | 1.24 | 0.40 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.206 | 0.204 | 0.239 | 1.23 | 0.40 |  |
| sail_stream_py | deliver to Python | 8* | 2 | 0.211 | 0.206 | 0.215 | 1.20 | 0.39 |  |

## subtract 2-1

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.091 | 0.076 | 0.104 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.092 | 0.084 | 0.122 | 0.99 | 0.99 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.075 | 0.064 | 0.079 | 1.20 | 1.20 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.090 | 0.086 | 0.105 | 1.01 | 1.01 |  |
| ballista | compute | 1 | 5 | 0.119 | 0.092 | 0.140 | 1.00 | 0.76 |  |
| ballista | compute | 2 | 5 | 0.089 | 0.066 | 0.120 | 1.34 | 1.03 |  |
| ballista | compute | 4 | 5 | 0.064 | 0.062 | 0.091 | 1.85 | 1.41 |  |
| ballista | compute | 8* | 4 | 0.068 | 0.066 | 0.071 | 1.74 | 1.33 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.120 | 0.111 | 0.150 | 1.00 | 0.75 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.082 | 0.077 | 0.087 | 1.47 | 1.11 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.075 | 0.072 | 0.078 | 1.61 | 1.21 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.077 | 0.073 | 0.078 | 1.56 | 1.18 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.115 | 0.112 | 0.120 | 1.00 | 0.79 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.085 | 0.083 | 0.131 | 1.34 | 1.07 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.072 | 0.069 | 0.075 | 1.60 | 1.26 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.075 | 0.074 | 0.079 | 1.53 | 1.21 |  |
| sail | compute | 1 | 5 | 0.080 | 0.080 | 0.091 | 1.00 | 1.13 |  |
| sail | compute | 2 | 5 | 0.058 | 0.057 | 0.065 | 1.40 | 1.58 |  |
| sail | compute | 4 | 5 | 0.052 | 0.049 | 0.058 | 1.55 | 1.75 |  |
| sail | compute | 8* | 5 | 0.051 | 0.051 | 0.055 | 1.57 | 1.78 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.386 | 0.384 | 0.394 | 1.00 | 0.24 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.299 | 0.290 | 0.333 | 1.29 | 0.30 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.293 | 0.277 | 0.296 | 1.32 | 0.31 |  |
| sail_stream_py | deliver to Python | 8* | 4 | 0.293 | 0.290 | 0.295 | 1.32 | 0.31 |  |

## subtract 3-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.358 | 0.325 | 0.368 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.268 | 0.252 | 0.276 | 1.34 | 1.34 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.234 | 0.216 | 0.245 | 1.53 | 1.53 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.246 | 0.213 | 0.258 | 1.45 | 1.45 |  |
| ballista | compute | 1 | 5 | 0.350 | 0.321 | 0.366 | 1.00 | 1.02 |  |
| ballista | compute | 2 | 5 | 0.207 | 0.200 | 0.257 | 1.69 | 1.73 |  |
| ballista | compute | 4 | 5 | 0.168 | 0.157 | 0.168 | 2.09 | 2.13 |  |
| ballista | compute | 8* | 4 | 0.169 | 0.166 | 0.221 | 2.07 | 2.12 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.437 | 0.430 | 0.439 | 1.00 | 0.82 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.282 | 0.278 | 0.288 | 1.55 | 1.27 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.234 | 0.225 | 0.240 | 1.87 | 1.53 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.247 | 0.240 | 0.249 | 1.77 | 1.45 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.434 | 0.427 | 0.444 | 1.00 | 0.82 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.286 | 0.283 | 0.290 | 1.52 | 1.25 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.240 | 0.230 | 0.245 | 1.81 | 1.49 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.245 | 0.243 | 0.252 | 1.77 | 1.46 |  |
| sail | compute | 1 | 5 | 0.318 | 0.313 | 0.333 | 1.00 | 1.13 |  |
| sail | compute | 2 | 5 | 0.213 | 0.204 | 0.268 | 1.49 | 1.68 |  |
| sail | compute | 4 | 5 | 0.167 | 0.162 | 0.170 | 1.90 | 2.14 |  |
| sail | compute | 8* | 5 | 0.161 | 0.148 | 0.173 | 1.97 | 2.22 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 1.918 | 1.904 | 1.943 | 1.00 | 0.19 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 1.351 | 1.309 | 1.355 | 1.42 | 0.26 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 1.288 | 1.275 | 1.294 | 1.49 | 0.28 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 1.298 | 1.298 | 1.298 | 1.48 | 0.28 |  |

## subtract 5-1

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 6.341 | 6.289 | 7.701 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 5.251 | 4.885 | 5.402 | 1.21 | 1.21 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 4.157 | 3.601 | 4.176 | 1.53 | 1.53 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 3.954 | 3.841 | 4.537 | 1.60 | 1.60 |  |
| ballista | compute | 1 | 5 | 3.967 | 3.914 | 4.038 | 1.00 | 1.60 |  |
| ballista | compute | 2 | 5 | 2.039 | 2.032 | 2.082 | 1.95 | 3.11 |  |
| ballista | compute | 4 | 5 | 1.096 | 1.084 | 1.139 | 3.62 | 5.79 |  |
| ballista | compute | 8* | 5 | 1.101 | 1.036 | 1.167 | 3.60 | 5.76 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 5.680 | 5.628 | 5.691 | 1.00 | 1.12 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 3.150 | 3.123 | 3.179 | 1.80 | 2.01 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 2.103 | 2.088 | 2.739 | 2.70 | 3.01 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 2.242 | 2.195 | 2.267 | 2.53 | 2.83 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 5.704 | 5.592 | 5.851 | 1.00 | 1.11 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 3.199 | 3.175 | 3.221 | 1.78 | 1.98 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 2.159 | 2.135 | 2.397 | 2.64 | 2.94 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 2.278 | 2.264 | 2.320 | 2.50 | 2.78 |  |
| sail | compute | 1 | 4 | 4.277 | 4.240 | 4.322 | 1.00 | 1.48 |  |
| sail | compute | 2 | 5 | 2.215 | 2.173 | 2.228 | 1.93 | 2.86 |  |
| sail | compute | 4 | 5 | 1.290 | 1.270 | 1.322 | 3.32 | 4.92 |  |
| sail | compute | 8* | 5 | 1.059 | 1.010 | 1.166 | 4.04 | 5.99 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 4 | 31.387 | 30.997 | 31.541 | 1.00 | 0.20 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 19.845 | 19.563 | 19.928 | 1.58 | 0.32 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 18.495 | 18.439 | 18.614 | 1.70 | 0.34 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 18.664 | 18.664 | 18.664 | 1.68 | 0.34 |  |

## subtract 7-3

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.802 | 0.793 | 0.814 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.508 | 0.502 | 0.521 | 1.58 | 1.58 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.436 | 0.417 | 0.445 | 1.84 | 1.84 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.351 | 0.338 | 0.433 | 2.29 | 2.29 |  |
| ballista | compute | 1 | 5 | 0.246 | 0.220 | 0.286 | 1.00 | 3.26 |  |
| ballista | compute | 2 | 5 | 0.182 | 0.176 | 0.240 | 1.36 | 4.42 |  |
| ballista | compute | 4 | 5 | 0.166 | 0.163 | 0.179 | 1.49 | 4.84 |  |
| ballista | compute | 8* | 5 | 0.166 | 0.163 | 0.204 | 1.48 | 4.84 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.238 | 0.236 | 0.243 | 1.00 | 3.37 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.191 | 0.187 | 0.195 | 1.24 | 4.19 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.171 | 0.170 | 0.182 | 1.39 | 4.68 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.176 | 0.173 | 0.181 | 1.35 | 4.55 |  |
| ballista_flight_rs | deliver to Rust | 1 | 4 | 0.242 | 0.241 | 0.245 | 1.00 | 3.31 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.191 | 0.184 | 0.191 | 1.27 | 4.21 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.176 | 0.172 | 0.195 | 1.38 | 4.56 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.175 | 0.171 | 0.182 | 1.38 | 4.57 |  |
| sail | compute | 1 | 5 | 0.228 | 0.221 | 0.243 | 1.00 | 3.52 |  |
| sail | compute | 2 | 5 | 0.179 | 0.176 | 0.215 | 1.27 | 4.48 |  |
| sail | compute | 4 | 5 | 0.168 | 0.162 | 0.175 | 1.36 | 4.78 |  |
| sail | compute | 8* | 5 | 0.178 | 0.167 | 0.193 | 1.28 | 4.50 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.451 | 0.450 | 0.485 | 1.00 | 1.78 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.359 | 0.352 | 0.392 | 1.26 | 2.24 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.347 | 0.335 | 0.354 | 1.30 | 2.31 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 0.336 | 0.336 | 0.336 | 1.34 | 2.39 |  |

## subtract 7-8

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 1.927 | 1.896 | 1.939 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 1.232 | 1.229 | 1.441 | 1.56 | 1.56 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 1.025 | 0.988 | 1.066 | 1.88 | 1.88 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.928 | 0.886 | 0.983 | 2.08 | 2.08 |  |
| ballista | compute | 1 | 5 | 0.704 | 0.666 | 0.727 | 1.00 | 2.74 |  |
| ballista | compute | 2 | 5 | 0.608 | 0.594 | 0.633 | 1.16 | 3.17 |  |
| ballista | compute | 4 | 5 | 0.661 | 0.577 | 0.707 | 1.07 | 2.92 |  |
| ballista | compute | 8* | 5 | 0.696 | 0.626 | 0.745 | 1.01 | 2.77 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.667 | 0.652 | 0.680 | 1.00 | 2.89 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.637 | 0.609 | 0.670 | 1.05 | 3.02 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.675 | 0.642 | 0.730 | 0.99 | 2.85 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.684 | 0.661 | 0.711 | 0.98 | 2.82 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.673 | 0.655 | 0.677 | 1.00 | 2.86 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.627 | 0.603 | 0.696 | 1.07 | 3.07 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.652 | 0.607 | 0.700 | 1.03 | 2.96 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.680 | 0.621 | 0.746 | 0.99 | 2.84 |  |
| sail | compute | 1 | 5 | 0.740 | 0.723 | 0.755 | 1.00 | 2.60 |  |
| sail | compute | 2 | 5 | 0.718 | 0.693 | 0.728 | 1.03 | 2.69 |  |
| sail | compute | 4 | 5 | 0.693 | 0.663 | 0.711 | 1.07 | 2.78 |  |
| sail | compute | 8* | 4 | 0.696 | 0.676 | 0.701 | 1.06 | 2.77 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.943 | 0.878 | 0.972 | 1.00 | 2.04 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.868 | 0.809 | 0.893 | 1.09 | 2.22 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.872 | 0.842 | 0.898 | 1.08 | 2.21 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 0.864 | 0.864 | 0.864 | 1.09 | 2.23 |  |

## subtract 8-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 1.993 | 1.950 | 2.072 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 1.270 | 1.252 | 1.315 | 1.57 | 1.57 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 1.054 | 1.041 | 1.085 | 1.89 | 1.89 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 1.013 | 0.963 | 1.054 | 1.97 | 1.97 |  |
| ballista | compute | 1 | 5 | 2.248 | 2.171 | 3.588 | 1.00 | 0.89 |  |
| ballista | compute | 2 | 5 | 1.199 | 1.194 | 1.245 | 1.87 | 1.66 |  |
| ballista | compute | 4 | 5 | 0.822 | 0.815 | 0.859 | 2.74 | 2.43 |  |
| ballista | compute | 8* | 5 | 0.818 | 0.798 | 0.841 | 2.75 | 2.43 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 3.674 | 3.645 | 3.695 | 1.00 | 0.54 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 2.318 | 2.306 | 2.352 | 1.59 | 0.86 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 1.858 | 1.837 | 2.032 | 1.98 | 1.07 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 1.891 | 1.863 | 1.905 | 1.94 | 1.05 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 3.718 | 3.704 | 3.769 | 1.00 | 0.54 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 2.420 | 2.381 | 2.440 | 1.54 | 0.82 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 1.993 | 1.963 | 2.017 | 1.87 | 1.00 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 2.085 | 2.047 | 2.135 | 1.78 | 0.96 |  |
| sail | compute | 1 | 5 | 1.916 | 1.891 | 1.970 | 1.00 | 1.04 |  |
| sail | compute | 2 | 5 | 1.024 | 1.009 | 1.056 | 1.87 | 1.95 |  |
| sail | compute | 4 | 5 | 0.678 | 0.662 | 0.691 | 2.82 | 2.94 |  |
| sail | compute | 8* | 3 | 0.603 | 0.599 | 0.629 | 3.18 | 3.31 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 0 | - | - | - | - | - | validation run invalid: swap: pswpin +2 |
| sail_stream_py | deliver to Python | 2 | 5 | 12.758 | 12.593 | 12.832 | - | 0.16 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 12.234 | 12.181 | 12.295 | - | 0.16 |  |
| sail_stream_py | deliver to Python | 8* | 2 | 12.303 | 12.264 | 12.341 | - | 0.16 |  |
