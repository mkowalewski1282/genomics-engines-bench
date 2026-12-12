# Series summary

Times are medians of valid measured runs (`t_total_s`, seconds). A trailing `*` in the P column marks a point whose CPUs include SMT siblings (hollow marker in the plots). polars-bio at P = 1 is the single-threaded reference point.

Endpoint - where the clock stops (bench/config.py, VARIANT_ENDPOINT): `compute` - the result is computed and stays in the engine, the client gets only the row counts of the tasks; `deliver to Python` / `deliver to Rust` - every row of the result reaches a client process in that language and is counted there; polars-bio computes in the client's own Python process, its batches pass through Python and are counted (both at once). No variant keeps the result after the run.

## coverage 1-2

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.110 | 0.098 | 0.115 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.085 | 0.072 | 0.087 | 1.30 | 1.30 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.080 | 0.078 | 0.085 | 1.37 | 1.37 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.085 | 0.081 | 0.089 | 1.29 | 1.29 |  |
| ballista | compute | 1 | 5 | 0.099 | 0.097 | 0.134 | 1.00 | 1.11 |  |
| ballista | compute | 2 | 5 | 0.079 | 0.075 | 0.081 | 1.25 | 1.39 |  |
| ballista | compute | 4 | 5 | 0.072 | 0.071 | 0.165 | 1.36 | 1.52 |  |
| ballista | compute | 8* | 5 | 0.071 | 0.070 | 0.074 | 1.39 | 1.55 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.105 | 0.102 | 0.160 | 1.00 | 1.05 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.084 | 0.083 | 0.086 | 1.25 | 1.31 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.076 | 0.075 | 0.118 | 1.37 | 1.44 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.081 | 0.079 | 0.106 | 1.30 | 1.36 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.105 | 0.104 | 0.145 | 1.00 | 1.04 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.084 | 0.081 | 0.089 | 1.26 | 1.31 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.078 | 0.075 | 0.080 | 1.36 | 1.42 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.081 | 0.077 | 0.131 | 1.31 | 1.36 |  |
| sail | compute | 1 | 5 | 0.080 | 0.078 | 0.088 | 1.00 | 1.38 |  |
| sail | compute | 2 | 5 | 0.066 | 0.065 | 0.102 | 1.20 | 1.66 |  |
| sail | compute | 4 | 5 | 0.070 | 0.069 | 0.074 | 1.14 | 1.58 |  |
| sail | compute | 8* | 4 | 0.070 | 0.068 | 0.074 | 1.14 | 1.58 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.210 | 0.203 | 0.250 | 1.00 | 0.52 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.177 | 0.170 | 0.183 | 1.18 | 0.62 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.169 | 0.166 | 0.184 | 1.24 | 0.65 |  |
| sail_stream_py | deliver to Python | 8* | 2 | 0.173 | 0.172 | 0.175 | 1.21 | 0.63 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.096 | 0.091 | 0.106 | 1.00 | 1.14 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.078 | 0.075 | 0.089 | 1.24 | 1.41 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.074 | 0.073 | 0.077 | 1.30 | 1.49 |  |
| sail_flight_py | deliver to Python | 8* | 4 | 0.079 | 0.072 | 0.126 | 1.21 | 1.38 |  |

## coverage 2-1

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.131 | 0.124 | 0.135 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.094 | 0.082 | 0.096 | 1.39 | 1.39 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.081 | 0.078 | 0.086 | 1.62 | 1.62 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.080 | 0.078 | 0.085 | 1.64 | 1.64 |  |
| ballista | compute | 1 | 5 | 0.112 | 0.110 | 0.118 | 1.00 | 1.18 |  |
| ballista | compute | 2 | 5 | 0.082 | 0.072 | 0.122 | 1.35 | 1.59 |  |
| ballista | compute | 4 | 5 | 0.085 | 0.067 | 0.109 | 1.31 | 1.54 |  |
| ballista | compute | 8* | 5 | 0.096 | 0.069 | 0.100 | 1.16 | 1.37 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.131 | 0.130 | 0.135 | 1.00 | 1.00 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.093 | 0.088 | 0.096 | 1.40 | 1.41 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.077 | 0.076 | 0.094 | 1.69 | 1.70 |  |
| ballista_flight_py | deliver to Python | 8* | 4 | 0.081 | 0.077 | 0.110 | 1.61 | 1.62 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.131 | 0.128 | 0.133 | 1.00 | 1.00 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.094 | 0.092 | 0.096 | 1.39 | 1.39 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.079 | 0.078 | 0.102 | 1.65 | 1.65 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.079 | 0.075 | 0.134 | 1.65 | 1.66 |  |
| sail | compute | 1 | 5 | 0.102 | 0.096 | 0.118 | 1.00 | 1.29 |  |
| sail | compute | 2 | 5 | 0.067 | 0.067 | 0.071 | 1.52 | 1.95 |  |
| sail | compute | 4 | 5 | 0.061 | 0.054 | 0.069 | 1.67 | 2.14 |  |
| sail | compute | 8* | 4 | 0.067 | 0.056 | 0.126 | 1.52 | 1.95 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.344 | 0.342 | 0.349 | 1.00 | 0.38 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.270 | 0.265 | 0.311 | 1.28 | 0.49 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.258 | 0.252 | 0.303 | 1.33 | 0.51 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 0.261 | 0.261 | 0.261 | 1.32 | 0.50 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.116 | 0.113 | 0.120 | 1.00 | 1.13 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.084 | 0.079 | 0.096 | 1.39 | 1.56 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.074 | 0.067 | 0.080 | 1.58 | 1.78 |  |
| sail_flight_py | deliver to Python | 8* | 3 | 0.083 | 0.079 | 0.083 | 1.40 | 1.58 |  |

## coverage 3-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.433 | 0.426 | 0.461 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.282 | 0.276 | 0.348 | 1.54 | 1.54 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.247 | 0.239 | 0.249 | 1.75 | 1.75 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.226 | 0.214 | 0.255 | 1.91 | 1.91 |  |
| ballista | compute | 1 | 5 | 0.355 | 0.353 | 0.413 | 1.00 | 1.22 |  |
| ballista | compute | 2 | 5 | 0.227 | 0.226 | 0.274 | 1.57 | 1.91 |  |
| ballista | compute | 4 | 5 | 0.175 | 0.173 | 0.175 | 2.04 | 2.48 |  |
| ballista | compute | 8* | 5 | 0.158 | 0.150 | 0.162 | 2.25 | 2.74 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.471 | 0.431 | 0.494 | 1.00 | 0.92 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.273 | 0.270 | 0.275 | 1.73 | 1.59 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.210 | 0.207 | 0.212 | 2.24 | 2.06 |  |
| ballista_flight_py | deliver to Python | 8* | 4 | 0.200 | 0.197 | 0.202 | 2.36 | 2.17 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.433 | 0.423 | 0.437 | 1.00 | 1.00 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.282 | 0.278 | 0.284 | 1.53 | 1.53 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.215 | 0.204 | 0.216 | 2.01 | 2.02 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.202 | 0.199 | 0.249 | 2.14 | 2.14 |  |
| sail | compute | 1 | 5 | 0.361 | 0.358 | 0.367 | 1.00 | 1.20 |  |
| sail | compute | 2 | 5 | 0.235 | 0.231 | 0.243 | 1.53 | 1.84 |  |
| sail | compute | 4 | 5 | 0.178 | 0.174 | 0.184 | 2.03 | 2.44 |  |
| sail | compute | 8* | 4 | 0.164 | 0.160 | 0.168 | 2.20 | 2.65 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 1.488 | 1.480 | 1.528 | 1.00 | 0.29 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 1.082 | 1.045 | 1.087 | 1.37 | 0.40 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.977 | 0.907 | 0.999 | 1.52 | 0.44 |  |
| sail_stream_py | deliver to Python | 8* | 0 | - | - | - | - | - | swap: pswpin +10 |
| sail_flight_py | deliver to Python | 1 | 5 | 0.426 | 0.421 | 0.454 | 1.00 | 1.02 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.284 | 0.280 | 0.293 | 1.50 | 1.53 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.224 | 0.208 | 0.257 | 1.90 | 1.94 |  |
| sail_flight_py | deliver to Python | 8* | 4 | 0.217 | 0.199 | 0.260 | 1.96 | 1.99 |  |

## coverage 7-3

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.317 | 0.314 | 0.333 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.240 | 0.219 | 0.244 | 1.32 | 1.32 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.215 | 0.213 | 0.219 | 1.47 | 1.47 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.216 | 0.194 | 0.225 | 1.47 | 1.47 |  |
| ballista | compute | 1 | 5 | 0.258 | 0.249 | 0.303 | 1.00 | 1.23 |  |
| ballista | compute | 2 | 5 | 0.189 | 0.186 | 0.197 | 1.36 | 1.67 |  |
| ballista | compute | 4 | 5 | 0.163 | 0.161 | 0.173 | 1.58 | 1.94 |  |
| ballista | compute | 8* | 5 | 0.169 | 0.164 | 0.194 | 1.53 | 1.87 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.291 | 0.286 | 0.342 | 1.00 | 1.09 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.214 | 0.210 | 0.217 | 1.36 | 1.48 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.192 | 0.179 | 0.199 | 1.52 | 1.65 |  |
| ballista_flight_py | deliver to Python | 8* | 4 | 0.199 | 0.190 | 0.231 | 1.46 | 1.59 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.292 | 0.289 | 0.293 | 1.00 | 1.08 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.212 | 0.209 | 0.220 | 1.38 | 1.49 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.186 | 0.181 | 0.210 | 1.57 | 1.70 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.195 | 0.192 | 0.242 | 1.50 | 1.62 |  |
| sail | compute | 1 | 5 | 0.259 | 0.252 | 0.267 | 1.00 | 1.22 |  |
| sail | compute | 2 | 5 | 0.199 | 0.196 | 0.224 | 1.30 | 1.59 |  |
| sail | compute | 4 | 5 | 0.181 | 0.170 | 0.196 | 1.43 | 1.75 |  |
| sail | compute | 8* | 3 | 0.174 | 0.172 | 0.187 | 1.49 | 1.82 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 1.025 | 1.017 | 1.043 | 1.00 | 0.31 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.818 | 0.772 | 0.884 | 1.25 | 0.39 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.760 | 0.736 | 0.769 | 1.35 | 0.42 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 0.737 | 0.737 | 0.737 | 1.39 | 0.43 |  |
| sail_flight_py | deliver to Python | 1 | 0 | - | - | - | - | - | validation run invalid: swap: pswpin +1 |
| sail_flight_py | deliver to Python | 2 | 5 | 0.242 | 0.241 | 0.244 | - | 1.31 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.205 | 0.201 | 0.224 | - | 1.55 |  |
| sail_flight_py | deliver to Python | 8* | 2 | 0.216 | 0.212 | 0.220 | - | 1.47 |  |

## coverage 7-8

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.837 | 0.794 | 0.842 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.734 | 0.695 | 0.766 | 1.14 | 1.14 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.676 | 0.669 | 0.744 | 1.24 | 1.24 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.685 | 0.659 | 0.696 | 1.22 | 1.22 |  |
| ballista | compute | 1 | 5 | 0.616 | 0.604 | 0.629 | 1.00 | 1.36 |  |
| ballista | compute | 2 | 5 | 0.609 | 0.590 | 0.637 | 1.01 | 1.37 |  |
| ballista | compute | 4 | 5 | 0.598 | 0.562 | 0.603 | 1.03 | 1.40 |  |
| ballista | compute | 8* | 5 | 0.630 | 0.559 | 0.659 | 0.98 | 1.33 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.651 | 0.637 | 0.711 | 1.00 | 1.29 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.616 | 0.590 | 0.626 | 1.06 | 1.36 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.669 | 0.599 | 0.674 | 0.97 | 1.25 |  |
| ballista_flight_py | deliver to Python | 8* | 4 | 0.681 | 0.611 | 0.689 | 0.96 | 1.23 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.659 | 0.642 | 0.701 | 1.00 | 1.27 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.591 | 0.579 | 0.669 | 1.11 | 1.42 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.594 | 0.583 | 0.868 | 1.11 | 1.41 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.680 | 0.590 | 0.947 | 0.97 | 1.23 |  |
| sail | compute | 1 | 5 | 0.721 | 0.671 | 0.738 | 1.00 | 1.16 |  |
| sail | compute | 2 | 5 | 0.673 | 0.665 | 0.692 | 1.07 | 1.24 |  |
| sail | compute | 4 | 5 | 0.670 | 0.654 | 0.746 | 1.08 | 1.25 |  |
| sail | compute | 8* | 3 | 0.663 | 0.634 | 0.684 | 1.09 | 1.26 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 1.509 | 1.499 | 1.517 | 1.00 | 0.55 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 1.263 | 1.248 | 1.279 | 1.19 | 0.66 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 1.231 | 1.152 | 1.241 | 1.23 | 0.68 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 1.236 | 1.236 | 1.236 | 1.22 | 0.68 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.755 | 0.739 | 0.778 | 1.00 | 1.11 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.717 | 0.711 | 0.719 | 1.05 | 1.17 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.674 | 0.660 | 0.702 | 1.12 | 1.24 |  |
| sail_flight_py | deliver to Python | 8* | 2 | 0.706 | 0.698 | 0.715 | 1.07 | 1.18 |  |

## coverage 8-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 2.311 | 2.260 | 2.318 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 1.285 | 1.248 | 1.343 | 1.80 | 1.80 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.743 | 0.726 | 0.788 | 3.11 | 3.11 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.593 | 0.548 | 0.604 | 3.90 | 3.90 |  |
| ballista | compute | 1 | 5 | 1.876 | 1.847 | 2.090 | 1.00 | 1.23 |  |
| ballista | compute | 2 | 5 | 0.959 | 0.953 | 0.977 | 1.96 | 2.41 |  |
| ballista | compute | 4 | 5 | 0.548 | 0.547 | 0.602 | 3.43 | 4.22 |  |
| ballista | compute | 8* | 5 | 0.432 | 0.429 | 0.473 | 4.34 | 5.35 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 2.387 | 2.374 | 2.417 | 1.00 | 0.97 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 1.332 | 1.308 | 1.335 | 1.79 | 1.74 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.833 | 0.798 | 0.874 | 2.87 | 2.78 |  |
| ballista_flight_py | deliver to Python | 8* | 4 | 0.636 | 0.623 | 0.643 | 3.75 | 3.64 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 2.379 | 2.340 | 2.499 | 1.00 | 0.97 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 1.296 | 1.285 | 1.381 | 1.84 | 1.78 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.881 | 0.834 | 0.957 | 2.70 | 2.62 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.655 | 0.645 | 0.660 | 3.63 | 3.53 |  |
| sail | compute | 1 | 5 | 1.835 | 1.830 | 1.856 | 1.00 | 1.26 |  |
| sail | compute | 2 | 4 | 1.019 | 1.012 | 1.024 | 1.80 | 2.27 |  |
| sail | compute | 4 | 5 | 0.576 | 0.567 | 0.590 | 3.18 | 4.01 |  |
| sail | compute | 8* | 4 | 0.437 | 0.424 | 0.495 | 4.20 | 5.29 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 9.073 | 8.945 | 9.161 | 1.00 | 0.25 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 6.127 | 5.975 | 6.165 | 1.48 | 0.38 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 5.597 | 5.464 | 5.631 | 1.62 | 0.41 |  |
| sail_stream_py | deliver to Python | 8* | 0 | - | - | - | - | - | swap: pswpin +26 |
| sail_flight_py | deliver to Python | 1 | 5 | 2.428 | 2.408 | 2.528 | 1.00 | 0.95 |  |
| sail_flight_py | deliver to Python | 2 | 4 | 1.354 | 1.337 | 1.409 | 1.79 | 1.71 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.838 | 0.835 | 0.875 | 2.90 | 2.76 |  |
| sail_flight_py | deliver to Python | 8* | 2 | 0.658 | 0.633 | 0.683 | 3.69 | 3.51 |  |

## merge 1

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.038 | 0.031 | 0.056 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.030 | 0.028 | 0.031 | 1.28 | 1.28 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.037 | 0.036 | 0.041 | 1.04 | 1.04 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.044 | 0.042 | 0.048 | 0.87 | 0.87 |  |
| ballista | compute | 1 | 5 | 0.071 | 0.070 | 0.094 | 1.00 | 0.54 |  |
| ballista | compute | 2 | 5 | 0.065 | 0.063 | 0.065 | 1.09 | 0.59 |  |
| ballista | compute | 4 | 5 | 0.068 | 0.065 | 0.095 | 1.04 | 0.56 |  |
| ballista | compute | 8* | 5 | 0.072 | 0.069 | 0.076 | 0.98 | 0.53 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.079 | 0.078 | 0.080 | 1.00 | 0.48 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.071 | 0.070 | 0.101 | 1.11 | 0.54 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.072 | 0.072 | 0.075 | 1.10 | 0.53 |  |
| ballista_flight_py | deliver to Python | 8* | 4 | 0.079 | 0.078 | 0.115 | 1.00 | 0.49 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.080 | 0.078 | 0.081 | 1.00 | 0.48 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.070 | 0.070 | 0.072 | 1.14 | 0.55 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.073 | 0.072 | 0.077 | 1.10 | 0.53 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.080 | 0.079 | 0.098 | 1.00 | 0.48 |  |
| sail | compute | 1 | 5 | 0.059 | 0.059 | 0.063 | 1.00 | 0.65 |  |
| sail | compute | 2 | 5 | 0.067 | 0.067 | 0.068 | 0.88 | 0.57 |  |
| sail | compute | 4 | 5 | 0.069 | 0.065 | 0.071 | 0.85 | 0.55 |  |
| sail | compute | 8* | 3 | 0.067 | 0.063 | 0.068 | 0.88 | 0.57 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.168 | 0.164 | 0.172 | 1.00 | 0.23 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.160 | 0.158 | 0.173 | 1.05 | 0.24 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.158 | 0.155 | 0.161 | 1.07 | 0.24 |  |
| sail_stream_py | deliver to Python | 8* | 2 | 0.163 | 0.161 | 0.166 | 1.03 | 0.23 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.072 | 0.069 | 0.108 | 1.00 | 0.54 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.074 | 0.071 | 0.081 | 0.97 | 0.52 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.072 | 0.065 | 0.079 | 1.00 | 0.54 |  |
| sail_flight_py | deliver to Python | 8* | 1 | 0.071 | 0.071 | 0.071 | 1.00 | 0.54 |  |

## merge 2

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.063 | 0.053 | 0.066 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.049 | 0.043 | 0.056 | 1.27 | 1.27 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.049 | 0.047 | 0.055 | 1.28 | 1.28 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.057 | 0.055 | 0.058 | 1.11 | 1.11 |  |
| ballista | compute | 1 | 5 | 0.100 | 0.098 | 0.144 | 1.00 | 0.63 |  |
| ballista | compute | 2 | 5 | 0.084 | 0.083 | 0.085 | 1.20 | 0.75 |  |
| ballista | compute | 4 | 5 | 0.094 | 0.092 | 0.120 | 1.06 | 0.66 |  |
| ballista | compute | 8* | 5 | 0.119 | 0.114 | 0.137 | 0.84 | 0.52 |  |
| ballista_flight_py | deliver to Python | 1 | 0 | - | - | - | - | - | validation run invalid: swap: pswpin +174 |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.094 | 0.092 | 0.105 | - | 0.67 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.106 | 0.105 | 0.109 | - | 0.59 |  |
| ballista_flight_py | deliver to Python | 8* | 4 | 0.130 | 0.128 | 0.146 | - | 0.48 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.108 | 0.107 | 0.109 | 1.00 | 0.58 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.095 | 0.092 | 0.098 | 1.13 | 0.66 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.104 | 0.103 | 0.105 | 1.03 | 0.60 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.132 | 0.128 | 0.133 | 0.81 | 0.47 |  |
| sail | compute | 1 | 5 | 0.080 | 0.077 | 0.086 | 1.00 | 0.79 |  |
| sail | compute | 2 | 5 | 0.092 | 0.088 | 0.103 | 0.87 | 0.68 |  |
| sail | compute | 4 | 5 | 0.108 | 0.107 | 0.116 | 0.74 | 0.58 |  |
| sail | compute | 8* | 2 | 0.109 | 0.107 | 0.112 | 0.73 | 0.57 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.202 | 0.199 | 0.207 | 1.00 | 0.31 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.204 | 0.200 | 0.232 | 0.99 | 0.31 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.215 | 0.211 | 0.218 | 0.94 | 0.29 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 0.214 | 0.214 | 0.214 | 0.94 | 0.29 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.091 | 0.088 | 0.092 | 1.00 | 0.69 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.095 | 0.092 | 0.099 | 0.96 | 0.66 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.114 | 0.109 | 0.128 | 0.80 | 0.55 |  |
| sail_flight_py | deliver to Python | 8* | 3 | 0.115 | 0.111 | 0.116 | 0.79 | 0.55 |  |

## merge 3

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.167 | 0.164 | 0.178 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.127 | 0.114 | 0.145 | 1.31 | 1.31 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.125 | 0.122 | 0.130 | 1.34 | 1.34 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.130 | 0.122 | 0.135 | 1.28 | 1.28 |  |
| ballista | compute | 1 | 5 | 0.152 | 0.150 | 0.184 | 1.00 | 1.09 |  |
| ballista | compute | 2 | 5 | 0.099 | 0.098 | 0.101 | 1.54 | 1.68 |  |
| ballista | compute | 4 | 5 | 0.085 | 0.083 | 0.093 | 1.80 | 1.96 |  |
| ballista | compute | 8* | 5 | 0.094 | 0.093 | 0.095 | 1.62 | 1.77 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.154 | 0.151 | 0.158 | 1.00 | 1.08 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.103 | 0.099 | 0.104 | 1.50 | 1.62 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.091 | 0.085 | 0.112 | 1.68 | 1.82 |  |
| ballista_flight_py | deliver to Python | 8* | 4 | 0.106 | 0.097 | 0.132 | 1.45 | 1.58 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.155 | 0.152 | 0.157 | 1.00 | 1.07 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.099 | 0.098 | 0.101 | 1.56 | 1.68 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.087 | 0.083 | 0.097 | 1.79 | 1.92 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.097 | 0.096 | 0.100 | 1.60 | 1.72 |  |
| sail | compute | 1 | 5 | 0.155 | 0.151 | 0.160 | 1.00 | 1.07 |  |
| sail | compute | 2 | 5 | 0.115 | 0.108 | 0.127 | 1.35 | 1.45 |  |
| sail | compute | 4 | 5 | 0.094 | 0.091 | 0.104 | 1.66 | 1.78 |  |
| sail | compute | 8* | 3 | 0.104 | 0.102 | 0.113 | 1.49 | 1.60 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.195 | 0.185 | 0.201 | 1.00 | 0.86 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.140 | 0.137 | 0.154 | 1.39 | 1.19 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.124 | 0.121 | 0.131 | 1.57 | 1.34 |  |
| sail_stream_py | deliver to Python | 8* | 2 | 0.128 | 0.125 | 0.132 | 1.52 | 1.30 |  |
| sail_flight_py | deliver to Python | 1 | 4 | 0.173 | 0.158 | 0.178 | 1.00 | 0.96 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.116 | 0.113 | 0.146 | 1.50 | 1.44 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.101 | 0.095 | 0.108 | 1.71 | 1.64 |  |
| sail_flight_py | deliver to Python | 8* | 2 | 0.118 | 0.115 | 0.122 | 1.46 | 1.41 |  |

## merge 5

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 4.389 | 4.359 | 4.895 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 3.693 | 3.512 | 4.210 | 1.19 | 1.19 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 2.981 | 2.862 | 3.197 | 1.47 | 1.47 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 3.221 | 2.979 | 3.937 | 1.36 | 1.36 |  |
| ballista | compute | 1 | 5 | 4.280 | 4.116 | 4.358 | 1.00 | 1.03 |  |
| ballista | compute | 2 | 5 | 2.711 | 2.629 | 2.750 | 1.58 | 1.62 |  |
| ballista | compute | 4 | 5 | 1.898 | 1.781 | 2.028 | 2.26 | 2.31 |  |
| ballista | compute | 8* | 4 | 1.928 | 1.919 | 1.948 | 2.22 | 2.28 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 4.058 | 4.038 | 4.152 | 1.00 | 1.08 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 2.485 | 2.463 | 2.657 | 1.63 | 1.77 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 1.942 | 1.891 | 2.124 | 2.09 | 2.26 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 1.961 | 1.956 | 2.017 | 2.07 | 2.24 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 4.084 | 4.052 | 4.203 | 1.00 | 1.07 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 2.466 | 2.426 | 2.623 | 1.66 | 1.78 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 1.874 | 1.863 | 1.907 | 2.18 | 2.34 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 2.009 | 1.945 | 2.066 | 2.03 | 2.18 |  |
| sail | compute | 1 | 5 | 4.607 | 4.565 | 4.779 | 1.00 | 0.95 |  |
| sail | compute | 2 | 5 | 3.019 | 2.963 | 3.064 | 1.53 | 1.45 |  |
| sail | compute | 4 | 5 | 2.241 | 2.181 | 2.401 | 2.06 | 1.96 |  |
| sail | compute | 8* | 3 | 2.286 | 2.236 | 2.336 | 2.02 | 1.92 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 5.373 | 5.360 | 5.473 | 1.00 | 0.82 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 3.563 | 3.483 | 3.620 | 1.51 | 1.23 |  |
| sail_stream_py | deliver to Python | 4 | 4 | 2.843 | 2.808 | 2.942 | 1.89 | 1.54 |  |
| sail_stream_py | deliver to Python | 8* | 0 | - | - | - | - | - | swap: pswpin +967 |
| sail_flight_py | deliver to Python | 1 | 5 | 4.715 | 4.668 | 4.797 | 1.00 | 0.93 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 2.976 | 2.960 | 3.057 | 1.58 | 1.47 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 2.297 | 2.263 | 2.402 | 2.05 | 1.91 |  |
| sail_flight_py | deliver to Python | 8* | 0 | - | - | - | - | - | swap: pswpin +22851 |

## merge 7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.119 | 0.113 | 0.131 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.097 | 0.080 | 0.109 | 1.22 | 1.22 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.091 | 0.088 | 0.117 | 1.31 | 1.31 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.094 | 0.091 | 0.098 | 1.27 | 1.27 |  |
| ballista | compute | 1 | 5 | 0.173 | 0.171 | 0.221 | 1.00 | 0.69 |  |
| ballista | compute | 2 | 5 | 0.138 | 0.137 | 0.148 | 1.25 | 0.86 |  |
| ballista | compute | 4 | 5 | 0.164 | 0.162 | 0.201 | 1.05 | 0.72 |  |
| ballista | compute | 8* | 5 | 0.239 | 0.235 | 0.291 | 0.73 | 0.50 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.188 | 0.186 | 0.189 | 1.00 | 0.63 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.154 | 0.152 | 0.176 | 1.22 | 0.77 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.187 | 0.180 | 0.191 | 1.01 | 0.64 |  |
| ballista_flight_py | deliver to Python | 8* | 4 | 0.253 | 0.252 | 0.290 | 0.74 | 0.47 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.189 | 0.187 | 0.226 | 1.00 | 0.63 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.154 | 0.152 | 0.156 | 1.23 | 0.77 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.195 | 0.188 | 0.241 | 0.97 | 0.61 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.262 | 0.257 | 0.273 | 0.72 | 0.45 |  |
| sail | compute | 1 | 5 | 0.150 | 0.146 | 0.155 | 1.00 | 0.79 |  |
| sail | compute | 2 | 5 | 0.163 | 0.154 | 0.166 | 0.92 | 0.73 |  |
| sail | compute | 4 | 5 | 0.196 | 0.192 | 0.211 | 0.77 | 0.61 |  |
| sail | compute | 8* | 4 | 0.296 | 0.270 | 0.306 | 0.51 | 0.40 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.353 | 0.345 | 0.357 | 1.00 | 0.34 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.336 | 0.331 | 0.342 | 1.05 | 0.35 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.370 | 0.364 | 0.375 | 0.95 | 0.32 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 0.494 | 0.494 | 0.494 | 0.71 | 0.24 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.160 | 0.159 | 0.201 | 1.00 | 0.74 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.164 | 0.162 | 0.181 | 0.98 | 0.73 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.207 | 0.195 | 0.209 | 0.77 | 0.58 |  |
| sail_flight_py | deliver to Python | 8* | 1 | 0.309 | 0.309 | 0.309 | 0.52 | 0.39 |  |

## merge 8

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.751 | 0.740 | 0.755 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.592 | 0.568 | 0.681 | 1.27 | 1.27 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.490 | 0.480 | 0.514 | 1.53 | 1.53 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.514 | 0.476 | 0.532 | 1.46 | 1.46 |  |
| ballista | compute | 1 | 5 | 0.633 | 0.586 | 0.661 | 1.00 | 1.19 |  |
| ballista | compute | 2 | 5 | 0.366 | 0.333 | 0.399 | 1.73 | 2.05 |  |
| ballista | compute | 4 | 5 | 0.282 | 0.232 | 0.297 | 2.24 | 2.66 |  |
| ballista | compute | 8* | 4 | 0.249 | 0.245 | 0.302 | 2.54 | 3.02 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.594 | 0.586 | 0.603 | 1.00 | 1.26 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.337 | 0.334 | 0.378 | 1.76 | 2.23 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.285 | 0.232 | 0.290 | 2.08 | 2.63 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.249 | 0.241 | 0.254 | 2.39 | 3.02 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.600 | 0.588 | 0.622 | 1.00 | 1.25 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.338 | 0.332 | 0.366 | 1.77 | 2.22 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.240 | 0.231 | 0.291 | 2.50 | 3.13 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.254 | 0.248 | 0.285 | 2.36 | 2.96 |  |
| sail | compute | 1 | 5 | 0.785 | 0.743 | 0.791 | 1.00 | 0.96 |  |
| sail | compute | 2 | 5 | 0.456 | 0.449 | 0.467 | 1.72 | 1.65 |  |
| sail | compute | 4 | 5 | 0.313 | 0.311 | 0.318 | 2.51 | 2.40 |  |
| sail | compute | 8* | 5 | 0.313 | 0.300 | 0.324 | 2.50 | 2.40 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.772 | 0.743 | 0.809 | 1.00 | 0.97 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.472 | 0.459 | 0.482 | 1.64 | 1.59 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.332 | 0.330 | 0.367 | 2.32 | 2.26 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 0.330 | 0.330 | 0.330 | 2.34 | 2.28 |  |
| sail_flight_py | deliver to Python | 1 | 4 | 0.787 | 0.751 | 0.795 | 1.00 | 0.95 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.468 | 0.460 | 0.469 | 1.68 | 1.61 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.321 | 0.312 | 0.332 | 2.45 | 2.34 |  |
| sail_flight_py | deliver to Python | 8* | 1 | 0.392 | 0.392 | 0.392 | 2.01 | 1.91 |  |

## nearest 1-2

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.258 | 0.247 | 0.301 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.181 | 0.166 | 0.191 | 1.42 | 1.42 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.165 | 0.157 | 0.173 | 1.56 | 1.56 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.157 | 0.153 | 0.158 | 1.64 | 1.64 |  |
| ballista | compute | 1 | 5 | 0.249 | 0.241 | 0.294 | 1.00 | 1.03 |  |
| ballista | compute | 2 | 5 | 0.181 | 0.171 | 0.183 | 1.37 | 1.42 |  |
| ballista | compute | 4 | 5 | 0.149 | 0.147 | 0.191 | 1.67 | 1.72 |  |
| ballista | compute | 8* | 5 | 0.152 | 0.138 | 0.185 | 1.64 | 1.69 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.268 | 0.253 | 0.312 | 1.00 | 0.96 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.190 | 0.183 | 0.192 | 1.41 | 1.36 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.160 | 0.159 | 0.161 | 1.68 | 1.61 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.160 | 0.157 | 0.209 | 1.68 | 1.61 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.260 | 0.255 | 0.265 | 1.00 | 0.99 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.194 | 0.185 | 0.210 | 1.34 | 1.33 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.160 | 0.159 | 0.163 | 1.62 | 1.61 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.157 | 0.155 | 0.171 | 1.65 | 1.64 |  |
| sail | compute | 1 | 5 | 0.202 | 0.201 | 0.205 | 1.00 | 1.28 |  |
| sail | compute | 2 | 5 | 0.146 | 0.140 | 0.163 | 1.39 | 1.77 |  |
| sail | compute | 4 | 5 | 0.148 | 0.141 | 0.187 | 1.36 | 1.74 |  |
| sail | compute | 8* | 4 | 0.156 | 0.146 | 0.163 | 1.30 | 1.66 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.466 | 0.464 | 0.509 | 1.00 | 0.55 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.368 | 0.362 | 0.400 | 1.27 | 0.70 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.336 | 0.335 | 0.341 | 1.39 | 0.77 |  |
| sail_stream_py | deliver to Python | 8* | 0 | - | - | - | - | - | swap: pswpin +1005 |
| sail_flight_py | deliver to Python | 1 | 5 | 0.233 | 0.225 | 0.248 | 1.00 | 1.10 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.164 | 0.156 | 0.173 | 1.42 | 1.57 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.163 | 0.153 | 0.166 | 1.43 | 1.58 |  |
| sail_flight_py | deliver to Python | 8* | 3 | 0.161 | 0.159 | 0.167 | 1.44 | 1.60 |  |

## nearest 2-1

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.226 | 0.222 | 0.240 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.156 | 0.132 | 0.215 | 1.45 | 1.45 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.124 | 0.122 | 0.132 | 1.83 | 1.83 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.131 | 0.118 | 0.133 | 1.73 | 1.73 |  |
| ballista | compute | 1 | 5 | 0.217 | 0.201 | 0.236 | 1.00 | 1.05 |  |
| ballista | compute | 2 | 5 | 0.143 | 0.141 | 0.164 | 1.51 | 1.58 |  |
| ballista | compute | 4 | 5 | 0.107 | 0.102 | 0.151 | 2.03 | 2.12 |  |
| ballista | compute | 8* | 5 | 0.105 | 0.103 | 0.108 | 2.05 | 2.15 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.240 | 0.235 | 0.285 | 1.00 | 0.94 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.168 | 0.158 | 0.732 | 1.43 | 1.35 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.127 | 0.124 | 0.141 | 1.90 | 1.78 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.125 | 0.122 | 0.168 | 1.92 | 1.81 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.243 | 0.236 | 0.290 | 1.00 | 0.93 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.161 | 0.155 | 0.166 | 1.51 | 1.40 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.130 | 0.126 | 0.131 | 1.86 | 1.74 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.126 | 0.123 | 0.129 | 1.93 | 1.80 |  |
| sail | compute | 1 | 5 | 0.176 | 0.175 | 0.232 | 1.00 | 1.29 |  |
| sail | compute | 2 | 5 | 0.116 | 0.113 | 0.129 | 1.52 | 1.95 |  |
| sail | compute | 4 | 5 | 0.097 | 0.086 | 0.136 | 1.81 | 2.33 |  |
| sail | compute | 8* | 4 | 0.093 | 0.087 | 0.105 | 1.90 | 2.45 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.713 | 0.710 | 0.718 | 1.00 | 0.32 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.547 | 0.532 | 0.564 | 1.30 | 0.41 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.510 | 0.501 | 0.518 | 1.40 | 0.44 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 0.561 | 0.561 | 0.561 | 1.27 | 0.40 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.228 | 0.222 | 0.230 | 1.00 | 0.99 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.142 | 0.137 | 0.159 | 1.61 | 1.60 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.118 | 0.110 | 0.137 | 1.93 | 1.92 |  |
| sail_flight_py | deliver to Python | 8* | 3 | 0.111 | 0.106 | 0.123 | 2.05 | 2.03 |  |

## nearest 3-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 1.056 | 1.044 | 1.201 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.695 | 0.670 | 0.712 | 1.52 | 1.52 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.559 | 0.556 | 0.643 | 1.89 | 1.89 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.488 | 0.463 | 0.512 | 2.16 | 2.16 |  |
| ballista | compute | 1 | 5 | 0.955 | 0.949 | 1.085 | 1.00 | 1.11 |  |
| ballista | compute | 2 | 5 | 0.641 | 0.626 | 0.674 | 1.49 | 1.65 |  |
| ballista | compute | 4 | 5 | 0.464 | 0.460 | 0.521 | 2.06 | 2.27 |  |
| ballista | compute | 8* | 5 | 0.454 | 0.435 | 0.503 | 2.10 | 2.33 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 1.109 | 1.083 | 1.115 | 1.00 | 0.95 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.732 | 0.696 | 0.756 | 1.51 | 1.44 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.537 | 0.520 | 0.548 | 2.07 | 1.97 |  |
| ballista_flight_py | deliver to Python | 8* | 4 | 0.524 | 0.499 | 0.549 | 2.12 | 2.01 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 1.107 | 1.102 | 1.127 | 1.00 | 0.95 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.719 | 0.703 | 0.730 | 1.54 | 1.47 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.555 | 0.540 | 0.600 | 1.99 | 1.90 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.541 | 0.525 | 0.577 | 2.05 | 1.95 |  |
| sail | compute | 1 | 5 | 0.913 | 0.891 | 0.925 | 1.00 | 1.16 |  |
| sail | compute | 2 | 5 | 0.580 | 0.554 | 0.582 | 1.57 | 1.82 |  |
| sail | compute | 4 | 5 | 0.430 | 0.420 | 0.455 | 2.12 | 2.45 |  |
| sail | compute | 8* | 4 | 0.383 | 0.369 | 0.427 | 2.38 | 2.75 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 3.270 | 3.246 | 3.297 | 1.00 | 0.32 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 2.291 | 2.266 | 2.324 | 1.43 | 0.46 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 2.109 | 2.089 | 2.151 | 1.55 | 0.50 |  |
| sail_stream_py | deliver to Python | 8* | 2 | 2.086 | 2.070 | 2.103 | 1.57 | 0.51 |  |
| sail_flight_py | deliver to Python | 1 | 3 | 1.128 | 1.122 | 1.141 | 1.00 | 0.94 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.737 | 0.725 | 0.767 | 1.53 | 1.43 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.517 | 0.506 | 0.537 | 2.18 | 2.04 |  |
| sail_flight_py | deliver to Python | 8* | 3 | 0.502 | 0.464 | 0.525 | 2.25 | 2.10 |  |

## nearest 7-3

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 1.123 | 1.111 | 1.138 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.820 | 0.734 | 0.853 | 1.37 | 1.37 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.669 | 0.648 | 0.709 | 1.68 | 1.68 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.600 | 0.581 | 0.611 | 1.87 | 1.87 |  |
| ballista | compute | 1 | 5 | 1.058 | 1.045 | 1.602 | 1.00 | 1.06 |  |
| ballista | compute | 2 | 5 | 0.779 | 0.727 | 0.855 | 1.36 | 1.44 |  |
| ballista | compute | 4 | 5 | 0.703 | 0.650 | 0.756 | 1.51 | 1.60 |  |
| ballista | compute | 8* | 5 | 0.669 | 0.641 | 0.764 | 1.58 | 1.68 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 1.173 | 1.155 | 1.182 | 1.00 | 0.96 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.870 | 0.820 | 0.878 | 1.35 | 1.29 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.728 | 0.722 | 0.771 | 1.61 | 1.54 |  |
| ballista_flight_py | deliver to Python | 8* | 4 | 0.683 | 0.674 | 0.716 | 1.72 | 1.64 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 1.169 | 1.148 | 1.178 | 1.00 | 0.96 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.847 | 0.836 | 0.899 | 1.38 | 1.33 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.742 | 0.695 | 0.760 | 1.58 | 1.51 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.711 | 0.656 | 0.744 | 1.64 | 1.58 |  |
| sail | compute | 1 | 5 | 0.932 | 0.912 | 0.947 | 1.00 | 1.21 |  |
| sail | compute | 2 | 5 | 0.655 | 0.651 | 0.665 | 1.42 | 1.72 |  |
| sail | compute | 4 | 5 | 0.571 | 0.518 | 0.608 | 1.63 | 1.97 |  |
| sail | compute | 8* | 3 | 0.523 | 0.512 | 0.533 | 1.78 | 2.15 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 2.304 | 2.254 | 2.336 | 1.00 | 0.49 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 1.668 | 1.617 | 1.674 | 1.38 | 0.67 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 1.450 | 1.427 | 1.488 | 1.59 | 0.77 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 1.475 | 1.475 | 1.475 | 1.56 | 0.76 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 1.109 | 1.097 | 1.127 | 1.00 | 1.01 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.799 | 0.763 | 0.819 | 1.39 | 1.41 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.644 | 0.623 | 0.661 | 1.72 | 1.74 |  |
| sail_flight_py | deliver to Python | 8* | 3 | 0.600 | 0.569 | 0.607 | 1.85 | 1.87 |  |

## nearest 7-8

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 4.439 | 4.298 | 4.553 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 3.232 | 3.191 | 3.453 | 1.37 | 1.37 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 2.712 | 2.534 | 2.738 | 1.64 | 1.64 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 2.553 | 2.545 | 2.639 | 1.74 | 1.74 |  |
| ballista | compute | 1 | 5 | 6.667 | 5.681 | 7.117 | 1.00 | 0.67 |  |
| ballista | compute | 2 | 5 | 6.958 | 5.418 | 8.017 | 0.96 | 0.64 |  |
| ballista | compute | 4 | 4 | 7.394 | 4.394 | 10.813 | 0.90 | 0.60 |  |
| ballista | compute | 8* | 2 | 12.721 | 10.890 | 14.553 | 0.52 | 0.35 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 5.923 | 5.493 | 6.478 | 1.00 | 0.75 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 5.524 | 5.368 | 6.801 | 1.07 | 0.80 |  |
| ballista_flight_py | deliver to Python | 4 | 4 | 5.678 | 5.406 | 6.954 | 1.04 | 0.78 |  |
| ballista_flight_py | deliver to Python | 8* | 2 | 10.286 | 9.677 | 10.895 | 0.58 | 0.43 |  |
| ballista_flight_rs | deliver to Rust | 1 | 0 | - | - | - | - | - | validation run invalid: swap: pswpout +58 |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 4.846 | 4.404 | 7.420 | - | 0.92 |  |
| ballista_flight_rs | deliver to Rust | 4 | 4 | 4.901 | 4.548 | 5.557 | - | 0.91 |  |
| ballista_flight_rs | deliver to Rust | 8* | 2 | 8.876 | 5.077 | 12.675 | - | 0.50 |  |
| sail | compute | 1 | 5 | 3.942 | 3.905 | 3.993 | 1.00 | 1.13 |  |
| sail | compute | 2 | 5 | 3.005 | 2.992 | 3.094 | 1.31 | 1.48 |  |
| sail | compute | 4 | 5 | 2.717 | 2.654 | 3.066 | 1.45 | 1.63 |  |
| sail | compute | 8* | 1 | 2.548 | 2.548 | 2.548 | 1.55 | 1.74 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 5.306 | 5.294 | 5.332 | 1.00 | 0.84 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 3.796 | 3.735 | 4.008 | 1.40 | 1.17 |  |
| sail_stream_py | deliver to Python | 4 | 3 | 3.262 | 3.210 | 3.324 | 1.63 | 1.36 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 3.441 | 3.441 | 3.441 | 1.54 | 1.29 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 4.176 | 4.118 | 4.214 | 1.00 | 1.06 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 3.107 | 3.076 | 3.122 | 1.34 | 1.43 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 2.713 | 2.673 | 2.751 | 1.54 | 1.64 |  |
| sail_flight_py | deliver to Python | 8* | 0 | - | - | - | - | - | swap: pswpout +23182; swap: pswpin +5 |

## nearest 8-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 7.833 | 7.801 | 8.538 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 4.277 | 4.187 | 4.489 | 1.83 | 1.83 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 2.466 | 2.416 | 2.495 | 3.18 | 3.18 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 1.868 | 1.713 | 1.937 | 4.19 | 4.19 |  |
| ballista | compute | 1 | 5 | 7.819 | 7.548 | 8.568 | 1.00 | 1.00 |  |
| ballista | compute | 2 | 5 | 4.176 | 4.076 | 4.359 | 1.87 | 1.88 |  |
| ballista | compute | 4 | 5 | 2.402 | 2.338 | 2.654 | 3.25 | 3.26 |  |
| ballista | compute | 8* | 4 | 1.648 | 1.619 | 1.771 | 4.74 | 4.75 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 8.591 | 8.515 | 8.669 | 1.00 | 0.91 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 4.593 | 4.562 | 4.929 | 1.87 | 1.71 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 2.793 | 2.780 | 2.975 | 3.08 | 2.80 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 1.995 | 1.981 | 2.019 | 4.31 | 3.93 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 8.762 | 8.534 | 8.800 | 1.00 | 0.89 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 4.677 | 4.581 | 4.966 | 1.87 | 1.67 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 2.892 | 2.872 | 3.194 | 3.03 | 2.71 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 2.038 | 2.000 | 2.116 | 4.30 | 3.84 |  |
| sail | compute | 1 | 5 | 7.889 | 7.724 | 7.932 | 1.00 | 0.99 |  |
| sail | compute | 2 | 5 | 4.079 | 4.059 | 4.103 | 1.93 | 1.92 |  |
| sail | compute | 4 | 5 | 2.419 | 2.282 | 2.442 | 3.26 | 3.24 |  |
| sail | compute | 8* | 4 | 1.602 | 1.570 | 1.688 | 4.93 | 4.89 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 18.462 | 18.161 | 18.536 | 1.00 | 0.42 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 10.461 | 10.250 | 10.492 | 1.76 | 0.75 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 8.636 | 8.558 | 8.787 | 2.14 | 0.91 |  |
| sail_stream_py | deliver to Python | 8* | 0 | - | - | - | - | - | swap: pswpin +13910 |
| sail_flight_py | deliver to Python | 1 | 5 | 9.433 | 9.247 | 9.607 | 1.00 | 0.83 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 4.902 | 4.804 | 4.964 | 1.92 | 1.60 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 3.064 | 2.956 | 3.142 | 3.08 | 2.56 |  |
| sail_flight_py | deliver to Python | 8* | 1 | 2.132 | 2.132 | 2.132 | 4.42 | 3.67 |  |

## overlap 1-2

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.160 | 0.151 | 0.168 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.109 | 0.100 | 0.122 | 1.46 | 1.46 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.115 | 0.111 | 0.119 | 1.40 | 1.40 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.115 | 0.112 | 0.122 | 1.39 | 1.39 |  |
| ballista | compute | 1 | 5 | 0.135 | 0.133 | 0.143 | 1.00 | 1.19 |  |
| ballista | compute | 2 | 5 | 0.094 | 0.093 | 0.114 | 1.44 | 1.71 |  |
| ballista | compute | 4 | 5 | 0.085 | 0.076 | 0.137 | 1.58 | 1.88 |  |
| ballista | compute | 8* | 4 | 0.080 | 0.078 | 0.086 | 1.69 | 2.00 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.146 | 0.143 | 0.153 | 1.00 | 1.10 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.112 | 0.107 | 0.116 | 1.30 | 1.43 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.091 | 0.085 | 0.093 | 1.60 | 1.76 |  |
| ballista_flight_py | deliver to Python | 8* | 3 | 0.090 | 0.084 | 0.093 | 1.61 | 1.77 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.146 | 0.144 | 0.182 | 1.00 | 1.10 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.107 | 0.103 | 0.109 | 1.37 | 1.50 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.093 | 0.089 | 0.096 | 1.58 | 1.73 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.091 | 0.087 | 0.118 | 1.61 | 1.76 |  |
| sail | compute | 1 | 5 | 0.124 | 0.120 | 0.130 | 1.00 | 1.29 |  |
| sail | compute | 2 | 5 | 0.093 | 0.087 | 0.096 | 1.34 | 1.73 |  |
| sail | compute | 4 | 5 | 0.082 | 0.077 | 0.094 | 1.52 | 1.96 |  |
| sail | compute | 8* | 4 | 0.080 | 0.078 | 0.123 | 1.55 | 2.00 |  |
| sail_right | compute | 1 | 5 | 0.124 | 0.110 | 0.126 | 1.00 | 1.30 |  |
| sail_right | compute | 2 | 5 | 0.095 | 0.088 | 0.102 | 1.30 | 1.69 |  |
| sail_right | compute | 4 | 5 | 0.087 | 0.086 | 0.093 | 1.41 | 1.83 |  |
| sail_right | compute | 8* | 5 | 0.092 | 0.085 | 0.101 | 1.35 | 1.74 |  |
| sail_stream_py | deliver to Python | 1 | 5 | 0.193 | 0.185 | 0.197 | 1.00 | 0.83 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.144 | 0.142 | 0.148 | 1.34 | 1.11 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.125 | 0.119 | 0.135 | 1.54 | 1.28 |  |
| sail_stream_py | deliver to Python | 8* | 0 | - | - | - | - | - | swap: pswpin +11 |
| sail_flight_py | deliver to Python | 1 | 5 | 0.140 | 0.138 | 0.144 | 1.00 | 1.14 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.105 | 0.098 | 0.107 | 1.34 | 1.53 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.086 | 0.085 | 0.091 | 1.63 | 1.86 |  |
| sail_flight_py | deliver to Python | 8* | 2 | 0.087 | 0.086 | 0.088 | 1.61 | 1.84 |  |

## overlap 2-1

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.151 | 0.151 | 0.169 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.100 | 0.095 | 0.113 | 1.51 | 1.51 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.099 | 0.095 | 0.103 | 1.52 | 1.52 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.095 | 0.081 | 0.105 | 1.59 | 1.59 |  |
| ballista | compute | 1 | 5 | 0.136 | 0.134 | 0.186 | 1.00 | 1.11 |  |
| ballista | compute | 2 | 5 | 0.097 | 0.092 | 0.125 | 1.41 | 1.56 |  |
| ballista | compute | 4 | 5 | 0.088 | 0.076 | 0.123 | 1.54 | 1.71 |  |
| ballista | compute | 8* | 5 | 0.082 | 0.076 | 0.089 | 1.67 | 1.85 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.148 | 0.142 | 0.454 | 1.00 | 1.02 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.100 | 0.098 | 0.114 | 1.49 | 1.52 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.086 | 0.080 | 0.090 | 1.72 | 1.76 |  |
| ballista_flight_py | deliver to Python | 8* | 4 | 0.090 | 0.083 | 0.134 | 1.64 | 1.68 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.152 | 0.146 | 0.200 | 1.00 | 0.99 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.102 | 0.098 | 0.119 | 1.50 | 1.48 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.093 | 0.082 | 0.103 | 1.65 | 1.63 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.087 | 0.080 | 0.101 | 1.75 | 1.73 |  |
| sail | compute | 1 | 5 | 0.121 | 0.120 | 0.122 | 1.00 | 1.25 |  |
| sail | compute | 2 | 5 | 0.090 | 0.087 | 0.091 | 1.34 | 1.68 |  |
| sail | compute | 4 | 5 | 0.077 | 0.074 | 0.089 | 1.56 | 1.95 |  |
| sail | compute | 8* | 4 | 0.077 | 0.076 | 0.082 | 1.56 | 1.96 |  |
| sail_right | compute | 1 | 5 | 0.115 | 0.109 | 0.122 | 1.00 | 1.32 |  |
| sail_right | compute | 2 | 5 | 0.082 | 0.076 | 0.120 | 1.40 | 1.85 |  |
| sail_right | compute | 4 | 5 | 0.071 | 0.068 | 0.084 | 1.62 | 2.13 |  |
| sail_right | compute | 8* | 5 | 0.066 | 0.061 | 0.074 | 1.73 | 2.29 |  |
| sail_stream_py | deliver to Python | 1 | 5 | 0.197 | 0.187 | 0.253 | 1.00 | 0.77 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.150 | 0.144 | 0.159 | 1.32 | 1.01 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.124 | 0.121 | 0.141 | 1.59 | 1.22 |  |
| sail_stream_py | deliver to Python | 8* | 2 | 0.131 | 0.122 | 0.141 | 1.50 | 1.15 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.144 | 0.138 | 0.157 | 1.00 | 1.05 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.104 | 0.096 | 0.106 | 1.38 | 1.45 |  |
| sail_flight_py | deliver to Python | 4 | 4 | 0.087 | 0.082 | 0.094 | 1.65 | 1.73 |  |
| sail_flight_py | deliver to Python | 8* | 1 | 0.088 | 0.088 | 0.088 | 1.64 | 1.72 |  |

## overlap 3-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.791 | 0.774 | 0.912 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.512 | 0.462 | 0.519 | 1.54 | 1.54 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.422 | 0.417 | 0.479 | 1.87 | 1.87 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.404 | 0.387 | 0.421 | 1.96 | 1.96 |  |
| ballista | compute | 1 | 5 | 0.680 | 0.666 | 0.776 | 1.00 | 1.16 |  |
| ballista | compute | 2 | 5 | 0.443 | 0.426 | 0.464 | 1.53 | 1.78 |  |
| ballista | compute | 4 | 5 | 0.369 | 0.328 | 0.373 | 1.84 | 2.14 |  |
| ballista | compute | 8* | 5 | 0.354 | 0.319 | 0.390 | 1.92 | 2.23 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.932 | 0.917 | 0.958 | 1.00 | 0.85 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.625 | 0.618 | 0.634 | 1.49 | 1.27 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.535 | 0.504 | 0.544 | 1.74 | 1.48 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.530 | 0.510 | 0.546 | 1.76 | 1.49 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.947 | 0.933 | 0.972 | 1.00 | 0.84 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.634 | 0.619 | 0.664 | 1.49 | 1.25 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.525 | 0.515 | 0.532 | 1.80 | 1.51 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.573 | 0.538 | 0.608 | 1.65 | 1.38 |  |
| sail | compute | 1 | 5 | 0.712 | 0.687 | 0.719 | 1.00 | 1.11 |  |
| sail | compute | 2 | 5 | 0.452 | 0.429 | 0.467 | 1.57 | 1.75 |  |
| sail | compute | 4 | 5 | 0.324 | 0.307 | 0.336 | 2.20 | 2.44 |  |
| sail | compute | 8* | 5 | 0.308 | 0.296 | 0.329 | 2.31 | 2.56 |  |
| sail_right | compute | 1 | 5 | 0.709 | 0.701 | 0.766 | 1.00 | 1.12 |  |
| sail_right | compute | 2 | 5 | 0.440 | 0.418 | 0.486 | 1.61 | 1.80 |  |
| sail_right | compute | 4 | 5 | 0.315 | 0.296 | 0.334 | 2.25 | 2.51 |  |
| sail_right | compute | 8* | 5 | 0.290 | 0.279 | 0.295 | 2.44 | 2.73 |  |
| sail_stream_py | deliver to Python | 1 | 4 | 2.685 | 2.628 | 2.694 | 1.00 | 0.29 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 1.787 | 1.758 | 1.793 | 1.50 | 0.44 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 1.591 | 1.556 | 1.646 | 1.69 | 0.50 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 1.634 | 1.634 | 1.634 | 1.64 | 0.48 |  |
| sail_flight_py | deliver to Python | 1 | 3 | 0.949 | 0.948 | 0.957 | 1.00 | 0.83 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.623 | 0.606 | 0.637 | 1.52 | 1.27 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.492 | 0.468 | 0.493 | 1.93 | 1.61 |  |
| sail_flight_py | deliver to Python | 8* | 3 | 0.511 | 0.484 | 0.514 | 1.86 | 1.55 |  |

## overlap 7-3

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.908 | 0.903 | 0.996 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.646 | 0.626 | 0.679 | 1.41 | 1.41 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.506 | 0.504 | 0.522 | 1.79 | 1.79 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.485 | 0.464 | 0.497 | 1.87 | 1.87 |  |
| ballista | compute | 1 | 5 | 0.678 | 0.669 | 0.729 | 1.00 | 1.34 |  |
| ballista | compute | 2 | 5 | 0.446 | 0.437 | 0.459 | 1.52 | 2.03 |  |
| ballista | compute | 4 | 5 | 0.376 | 0.343 | 0.393 | 1.80 | 2.41 |  |
| ballista | compute | 8* | 5 | 0.359 | 0.325 | 0.411 | 1.89 | 2.53 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.929 | 0.922 | 0.932 | 1.00 | 0.98 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.632 | 0.623 | 0.642 | 1.47 | 1.44 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.530 | 0.520 | 0.537 | 1.75 | 1.71 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.536 | 0.515 | 0.565 | 1.73 | 1.69 |  |
| ballista_flight_rs | deliver to Rust | 1 | 4 | 0.958 | 0.943 | 1.012 | 1.00 | 0.95 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.643 | 0.629 | 0.678 | 1.49 | 1.41 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.532 | 0.517 | 0.556 | 1.80 | 1.71 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.557 | 0.545 | 0.621 | 1.72 | 1.63 |  |
| sail | compute | 1 | 5 | 0.717 | 0.691 | 0.765 | 1.00 | 1.27 |  |
| sail | compute | 2 | 5 | 0.447 | 0.434 | 0.458 | 1.60 | 2.03 |  |
| sail | compute | 4 | 5 | 0.323 | 0.316 | 0.403 | 2.22 | 2.81 |  |
| sail | compute | 8* | 4 | 0.328 | 0.302 | 0.354 | 2.19 | 2.77 |  |
| sail_right | compute | 1 | 5 | 0.840 | 0.833 | 0.882 | 1.00 | 1.08 |  |
| sail_right | compute | 2 | 5 | 0.543 | 0.541 | 0.573 | 1.55 | 1.67 |  |
| sail_right | compute | 4 | 5 | 0.427 | 0.381 | 0.443 | 1.97 | 2.13 |  |
| sail_right | compute | 8* | 5 | 0.386 | 0.363 | 0.391 | 2.17 | 2.35 |  |
| sail_stream_py | deliver to Python | 1 | 5 | 2.685 | 2.676 | 2.701 | 1.00 | 0.34 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 1.789 | 1.782 | 1.814 | 1.50 | 0.51 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 1.636 | 1.626 | 1.652 | 1.64 | 0.56 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 1.649 | 1.649 | 1.649 | 1.63 | 0.55 |  |
| sail_flight_py | deliver to Python | 1 | 4 | 0.946 | 0.940 | 0.960 | 1.00 | 0.96 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.635 | 0.597 | 0.659 | 1.49 | 1.43 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.478 | 0.471 | 0.498 | 1.98 | 1.90 |  |
| sail_flight_py | deliver to Python | 8* | 2 | 0.514 | 0.502 | 0.525 | 1.84 | 1.77 |  |

## overlap 7-8

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 14.938 | 14.652 | 14.983 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 11.439 | 11.400 | 12.996 | 1.31 | 1.31 |  |
| polars_bio | compute, in-process Python | 4 | 0 | - | - | - | - | - | validation run invalid: swap: pswpout +260 |
| polars_bio | compute, in-process Python | 8 | 0 | - | - | - | - | - | skipped by configuration: memory trial of index_once: swapped out 7.3·10^2 MB and hit the memory guard at P = 8 on 5 GB |
| ballista | compute | 1 | 5 | 10.764 | 10.697 | 11.733 | 1.00 | 1.39 |  |
| ballista | compute | 2 | 5 | 6.989 | 6.894 | 7.323 | 1.54 | 2.14 |  |
| ballista | compute | 4 | 5 | 5.544 | 5.487 | 6.058 | 1.94 | 2.69 |  |
| ballista | compute | 8* | 5 | 5.934 | 5.891 | 5.951 | 1.81 | 2.52 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 26.409 | 26.336 | 26.558 | 1.00 | 0.57 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 19.790 | 19.547 | 21.303 | 1.33 | 0.75 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 18.418 | 17.930 | 18.885 | 1.43 | 0.81 |  |
| ballista_flight_py | deliver to Python | 8* | 4 | 19.046 | 18.954 | 19.128 | 1.39 | 0.78 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 28.262 | 27.988 | 28.413 | 1.00 | 0.53 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 22.026 | 21.677 | 23.094 | 1.28 | 0.68 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 20.572 | 20.536 | 20.873 | 1.37 | 0.73 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 21.258 | 21.204 | 21.276 | 1.33 | 0.70 |  |
| sail | compute | 1 | 5 | 15.312 | 15.166 | 15.330 | 1.00 | 0.98 |  |
| sail | compute | 2 | 5 | 8.671 | 8.493 | 9.518 | 1.77 | 1.72 |  |
| sail | compute | 4 | 5 | 6.544 | 6.430 | 6.611 | 2.34 | 2.28 |  |
| sail | compute | 8* | 4 | 6.333 | 6.255 | 6.436 | 2.42 | 2.36 |  |
| sail_right | compute | 1 | 5 | 21.462 | 21.370 | 21.626 | 1.00 | 0.70 |  |
| sail_right | compute | 2 | 5 | 14.437 | 14.355 | 14.782 | 1.49 | 1.03 |  |
| sail_right | compute | 4 | 5 | 10.915 | 10.827 | 11.772 | 1.97 | 1.37 |  |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: memory trial: 8 tasks probing an index of ex-rna (about 257 result rows per probe row) add 3.2 GB to the server in the checksum warm-up at P = 8 on 5 GB, as ballista_right in index_once |
| sail_stream_py | deliver to Python | 1 | 0 | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB, the same growth at P = 1 (memory trial) |
| sail_stream_py | deliver to Python | 2 | 0 | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB, the same growth at P = 1 (memory trial) |
| sail_stream_py | deliver to Python | 4 | 0 | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB, the same growth at P = 1 (memory trial) |
| sail_stream_py | deliver to Python | 8 | 0 | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB, the same growth at P = 1 (memory trial) |
| sail_flight_py | deliver to Python | 1 | 5 | 27.861 | 27.640 | 28.019 | 1.00 | 0.54 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 19.792 | 19.535 | 20.237 | 1.41 | 0.75 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 17.277 | 16.950 | 17.700 | 1.61 | 0.86 |  |
| sail_flight_py | deliver to Python | 8* | 1 | 18.005 | 18.005 | 18.005 | 1.55 | 0.83 |  |

## overlap 8-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 11.438 | 11.226 | 11.642 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 8.022 | 7.913 | 8.117 | 1.43 | 1.43 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 6.679 | 6.410 | 7.074 | 1.71 | 1.71 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 7.615 | 7.113 | 7.750 | 1.50 | 1.50 |  |
| ballista | compute | 1 | 5 | 10.796 | 10.712 | 12.313 | 1.00 | 1.06 |  |
| ballista | compute | 2 | 5 | 6.981 | 6.872 | 7.615 | 1.55 | 1.64 |  |
| ballista | compute | 4 | 5 | 5.508 | 5.361 | 6.941 | 1.96 | 2.08 |  |
| ballista | compute | 8* | 4 | 5.900 | 5.850 | 5.965 | 1.83 | 1.94 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 26.469 | 26.248 | 26.518 | 1.00 | 0.43 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 19.764 | 19.695 | 20.141 | 1.34 | 0.58 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 18.290 | 18.046 | 18.473 | 1.45 | 0.63 |  |
| ballista_flight_py | deliver to Python | 8* | 4 | 19.092 | 19.010 | 19.242 | 1.39 | 0.60 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 28.314 | 28.117 | 28.780 | 1.00 | 0.40 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 21.718 | 21.677 | 21.834 | 1.30 | 0.53 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 20.582 | 20.496 | 20.780 | 1.38 | 0.56 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 21.283 | 21.127 | 21.793 | 1.33 | 0.54 |  |
| sail | compute | 1 | 0 | - | - | - | - | - | validation run invalid: swap: pswpin +1 |
| sail | compute | 2 | 5 | 8.909 | 8.484 | 9.447 | - | 1.28 |  |
| sail | compute | 4 | 5 | 6.408 | 6.225 | 7.215 | - | 1.79 |  |
| sail | compute | 8* | 4 | 6.370 | 6.238 | 6.390 | - | 1.80 |  |
| sail_right | compute | 1 | 5 | 15.450 | 15.308 | 15.609 | 1.00 | 0.74 |  |
| sail_right | compute | 2 | 5 | 8.920 | 8.554 | 9.481 | 1.73 | 1.28 |  |
| sail_right | compute | 4 | 5 | 6.426 | 6.299 | 6.557 | 2.40 | 1.78 |  |
| sail_right | compute | 8* | 5 | 6.200 | 6.137 | 6.374 | 2.49 | 1.84 |  |
| sail_stream_py | deliver to Python | 1 | 0 | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB (memory trial) |
| sail_stream_py | deliver to Python | 2 | 0 | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB (memory trial) |
| sail_stream_py | deliver to Python | 4 | 0 | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB (memory trial) |
| sail_stream_py | deliver to Python | 8 | 0 | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB (memory trial) |
| sail_flight_py | deliver to Python | 1 | 5 | 27.727 | 27.218 | 27.862 | 1.00 | 0.41 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 19.921 | 19.759 | 20.253 | 1.39 | 0.57 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 17.133 | 16.846 | 17.578 | 1.62 | 0.67 |  |
| sail_flight_py | deliver to Python | 8* | 1 | 17.772 | 17.772 | 17.772 | 1.56 | 0.64 |  |

## subtract 1-2

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.095 | 0.087 | 0.123 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.070 | 0.064 | 0.076 | 1.36 | 1.36 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.076 | 0.066 | 0.076 | 1.25 | 1.25 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.077 | 0.068 | 0.083 | 1.24 | 1.24 |  |
| ballista | compute | 1 | 5 | 0.087 | 0.082 | 0.148 | 1.00 | 1.10 |  |
| ballista | compute | 2 | 5 | 0.075 | 0.071 | 0.076 | 1.16 | 1.28 |  |
| ballista | compute | 4 | 5 | 0.069 | 0.068 | 0.072 | 1.26 | 1.39 |  |
| ballista | compute | 8* | 5 | 0.074 | 0.073 | 0.164 | 1.17 | 1.29 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.097 | 0.096 | 0.131 | 1.00 | 0.98 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.082 | 0.079 | 0.119 | 1.20 | 1.17 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.078 | 0.074 | 0.088 | 1.25 | 1.22 |  |
| ballista_flight_py | deliver to Python | 8* | 4 | 0.080 | 0.077 | 0.081 | 1.22 | 1.19 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.100 | 0.096 | 0.102 | 1.00 | 0.95 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.079 | 0.077 | 0.082 | 1.27 | 1.20 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.076 | 0.075 | 0.078 | 1.31 | 1.25 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.080 | 0.078 | 0.128 | 1.25 | 1.19 |  |
| sail | compute | 1 | 5 | 0.072 | 0.070 | 0.074 | 1.00 | 1.33 |  |
| sail | compute | 2 | 5 | 0.071 | 0.064 | 0.115 | 1.01 | 1.34 |  |
| sail | compute | 4 | 5 | 0.073 | 0.062 | 0.075 | 0.98 | 1.30 |  |
| sail | compute | 8* | 5 | 0.066 | 0.062 | 0.104 | 1.09 | 1.45 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.247 | 0.241 | 0.293 | 1.00 | 0.39 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.222 | 0.211 | 0.238 | 1.11 | 0.43 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.213 | 0.204 | 0.261 | 1.16 | 0.45 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 0.207 | 0.207 | 0.207 | 1.19 | 0.46 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.096 | 0.083 | 0.150 | 1.00 | 1.00 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.074 | 0.072 | 0.081 | 1.30 | 1.29 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.079 | 0.073 | 0.098 | 1.21 | 1.21 |  |
| sail_flight_py | deliver to Python | 8* | 4 | 0.075 | 0.067 | 0.079 | 1.28 | 1.27 |  |

## subtract 2-1

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.095 | 0.094 | 0.098 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.068 | 0.065 | 0.084 | 1.41 | 1.41 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.078 | 0.071 | 0.081 | 1.22 | 1.22 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.090 | 0.087 | 0.093 | 1.06 | 1.06 |  |
| ballista | compute | 1 | 5 | 0.094 | 0.093 | 0.164 | 1.00 | 1.01 |  |
| ballista | compute | 2 | 5 | 0.075 | 0.066 | 0.075 | 1.26 | 1.28 |  |
| ballista | compute | 4 | 5 | 0.065 | 0.061 | 0.100 | 1.45 | 1.47 |  |
| ballista | compute | 8* | 5 | 0.066 | 0.065 | 0.070 | 1.42 | 1.44 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.117 | 0.110 | 0.156 | 1.00 | 0.81 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.080 | 0.077 | 0.114 | 1.46 | 1.19 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.073 | 0.072 | 0.104 | 1.60 | 1.30 |  |
| ballista_flight_py | deliver to Python | 8* | 3 | 0.110 | 0.074 | 0.110 | 1.07 | 0.87 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.114 | 0.110 | 0.149 | 1.00 | 0.84 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.084 | 0.081 | 0.105 | 1.34 | 1.13 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.072 | 0.072 | 0.075 | 1.58 | 1.33 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.074 | 0.074 | 0.102 | 1.53 | 1.28 |  |
| sail | compute | 1 | 5 | 0.082 | 0.081 | 0.088 | 1.00 | 1.16 |  |
| sail | compute | 2 | 5 | 0.061 | 0.058 | 0.077 | 1.34 | 1.56 |  |
| sail | compute | 4 | 5 | 0.054 | 0.049 | 0.060 | 1.52 | 1.76 |  |
| sail | compute | 8* | 5 | 0.052 | 0.050 | 0.058 | 1.57 | 1.83 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.379 | 0.375 | 0.391 | 1.00 | 0.25 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.330 | 0.311 | 0.336 | 1.15 | 0.29 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.293 | 0.286 | 0.305 | 1.29 | 0.32 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 0.290 | 0.290 | 0.290 | 1.30 | 0.33 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.098 | 0.096 | 0.101 | 1.00 | 0.97 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.074 | 0.069 | 0.082 | 1.33 | 1.29 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.077 | 0.075 | 0.077 | 1.28 | 1.24 |  |
| sail_flight_py | deliver to Python | 8* | 4 | 0.077 | 0.075 | 0.079 | 1.28 | 1.24 |  |

## subtract 3-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.354 | 0.347 | 0.367 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.245 | 0.233 | 0.290 | 1.44 | 1.44 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.233 | 0.220 | 0.259 | 1.52 | 1.52 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.232 | 0.225 | 0.240 | 1.53 | 1.53 |  |
| ballista | compute | 1 | 5 | 0.319 | 0.316 | 0.361 | 1.00 | 1.11 |  |
| ballista | compute | 2 | 5 | 0.223 | 0.203 | 0.224 | 1.43 | 1.59 |  |
| ballista | compute | 4 | 5 | 0.170 | 0.169 | 0.219 | 1.87 | 2.08 |  |
| ballista | compute | 8* | 5 | 0.172 | 0.165 | 0.214 | 1.86 | 2.06 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.422 | 0.413 | 0.427 | 1.00 | 0.84 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.282 | 0.276 | 0.299 | 1.50 | 1.26 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.233 | 0.232 | 0.246 | 1.81 | 1.52 |  |
| ballista_flight_py | deliver to Python | 8* | 4 | 0.244 | 0.241 | 0.245 | 1.73 | 1.45 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.426 | 0.410 | 0.430 | 1.00 | 0.83 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.289 | 0.282 | 0.305 | 1.48 | 1.23 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.240 | 0.236 | 0.281 | 1.78 | 1.48 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.249 | 0.248 | 0.256 | 1.71 | 1.42 |  |
| sail | compute | 1 | 5 | 0.321 | 0.315 | 0.325 | 1.00 | 1.10 |  |
| sail | compute | 2 | 5 | 0.223 | 0.211 | 0.259 | 1.44 | 1.59 |  |
| sail | compute | 4 | 5 | 0.170 | 0.159 | 0.176 | 1.89 | 2.09 |  |
| sail | compute | 8* | 1 | 0.174 | 0.174 | 0.174 | 1.85 | 2.04 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 1.895 | 1.884 | 1.907 | 1.00 | 0.19 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 1.359 | 1.355 | 1.377 | 1.39 | 0.26 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 1.298 | 1.271 | 1.322 | 1.46 | 0.27 |  |
| sail_stream_py | deliver to Python | 8* | 2 | 1.292 | 1.275 | 1.308 | 1.47 | 0.27 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.406 | 0.400 | 0.420 | 1.00 | 0.87 |  |
| sail_flight_py | deliver to Python | 2 | 4 | 0.287 | 0.282 | 0.297 | 1.41 | 1.23 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.230 | 0.223 | 0.248 | 1.76 | 1.54 |  |
| sail_flight_py | deliver to Python | 8* | 2 | 0.237 | 0.227 | 0.246 | 1.71 | 1.50 |  |

## subtract 5-1

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 6.685 | 6.192 | 7.234 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 5.392 | 5.175 | 5.703 | 1.24 | 1.24 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 4.132 | 3.872 | 4.372 | 1.62 | 1.62 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 3.931 | 3.890 | 4.459 | 1.70 | 1.70 |  |
| ballista | compute | 1 | 5 | 3.823 | 3.787 | 3.835 | 1.00 | 1.75 |  |
| ballista | compute | 2 | 5 | 2.045 | 2.026 | 2.080 | 1.87 | 3.27 |  |
| ballista | compute | 4 | 5 | 1.115 | 1.101 | 1.196 | 3.43 | 6.00 |  |
| ballista | compute | 8* | 5 | 1.044 | 0.971 | 1.112 | 3.66 | 6.41 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 5.379 | 5.212 | 5.558 | 1.00 | 1.24 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 3.094 | 2.995 | 3.124 | 1.74 | 2.16 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 2.237 | 2.110 | 2.543 | 2.40 | 2.99 |  |
| ballista_flight_py | deliver to Python | 8* | 4 | 2.207 | 2.195 | 2.228 | 2.44 | 3.03 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 5.367 | 5.045 | 5.881 | 1.00 | 1.25 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 2.999 | 2.961 | 3.200 | 1.79 | 2.23 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 2.217 | 2.164 | 2.669 | 2.42 | 3.01 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 2.282 | 2.204 | 2.418 | 2.35 | 2.93 |  |
| sail | compute | 1 | 5 | 4.218 | 4.175 | 4.246 | 1.00 | 1.58 |  |
| sail | compute | 2 | 5 | 2.290 | 2.258 | 2.334 | 1.84 | 2.92 |  |
| sail | compute | 4 | 5 | 1.302 | 1.295 | 1.333 | 3.24 | 5.13 |  |
| sail | compute | 8* | 4 | 1.048 | 1.020 | 1.200 | 4.02 | 6.38 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 31.160 | 31.057 | 31.344 | 1.00 | 0.21 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 19.997 | 19.896 | 20.048 | 1.56 | 0.33 |  |
| sail_stream_py | deliver to Python | 4 | 4 | 18.485 | 18.420 | 18.579 | 1.69 | 0.36 |  |
| sail_stream_py | deliver to Python | 8* | 0 | - | - | - | - | - | swap: pswpout +15669; swap: pswpin +7438 |
| sail_flight_py | deliver to Python | 1 | 4 | 5.511 | 5.436 | 5.584 | 1.00 | 1.21 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 3.316 | 3.275 | 3.440 | 1.66 | 2.02 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 2.209 | 2.190 | 2.269 | 2.49 | 3.03 |  |
| sail_flight_py | deliver to Python | 8* | 0 | - | - | - | - | - | validation run invalid: swap: pswpout +2 |

## subtract 7-3

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.791 | 0.782 | 0.799 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.506 | 0.483 | 0.516 | 1.56 | 1.56 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.434 | 0.423 | 0.453 | 1.82 | 1.82 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.344 | 0.330 | 0.353 | 2.30 | 2.30 |  |
| ballista | compute | 1 | 5 | 0.234 | 0.224 | 0.279 | 1.00 | 3.38 |  |
| ballista | compute | 2 | 5 | 0.191 | 0.181 | 0.225 | 1.23 | 4.14 |  |
| ballista | compute | 4 | 5 | 0.164 | 0.163 | 0.169 | 1.43 | 4.83 |  |
| ballista | compute | 8* | 5 | 0.165 | 0.165 | 0.167 | 1.42 | 4.79 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.240 | 0.237 | 0.293 | 1.00 | 3.30 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.194 | 0.189 | 0.202 | 1.24 | 4.09 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.171 | 0.169 | 0.174 | 1.40 | 4.64 |  |
| ballista_flight_py | deliver to Python | 8* | 4 | 0.172 | 0.171 | 0.184 | 1.39 | 4.59 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.240 | 0.236 | 0.241 | 1.00 | 3.30 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.191 | 0.190 | 0.194 | 1.26 | 4.14 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.171 | 0.170 | 0.181 | 1.40 | 4.62 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.177 | 0.172 | 0.197 | 1.36 | 4.48 |  |
| sail | compute | 1 | 5 | 0.230 | 0.226 | 0.237 | 1.00 | 3.44 |  |
| sail | compute | 2 | 5 | 0.188 | 0.183 | 0.199 | 1.22 | 4.20 |  |
| sail | compute | 4 | 5 | 0.175 | 0.164 | 0.190 | 1.31 | 4.52 |  |
| sail | compute | 8* | 3 | 0.189 | 0.179 | 0.194 | 1.22 | 4.18 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.452 | 0.445 | 0.469 | 1.00 | 1.75 |  |
| sail_stream_py | deliver to Python | 2 | 4 | 0.359 | 0.347 | 0.375 | 1.26 | 2.21 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.348 | 0.340 | 0.370 | 1.30 | 2.28 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 0.383 | 0.383 | 0.383 | 1.18 | 2.07 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.246 | 0.243 | 0.257 | 1.00 | 3.22 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.211 | 0.201 | 0.219 | 1.16 | 3.74 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.183 | 0.179 | 0.199 | 1.34 | 4.32 |  |
| sail_flight_py | deliver to Python | 8* | 1 | 0.278 | 0.278 | 0.278 | 0.88 | 2.85 |  |

## subtract 7-8

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 1.885 | 1.850 | 1.903 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 1.252 | 1.213 | 1.278 | 1.51 | 1.51 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 1.065 | 1.014 | 1.420 | 1.77 | 1.77 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.918 | 0.884 | 1.047 | 2.05 | 2.05 |  |
| ballista | compute | 1 | 5 | 0.663 | 0.656 | 0.716 | 1.00 | 2.84 |  |
| ballista | compute | 2 | 5 | 0.656 | 0.619 | 0.663 | 1.01 | 2.87 |  |
| ballista | compute | 4 | 5 | 0.612 | 0.592 | 0.702 | 1.08 | 3.08 |  |
| ballista | compute | 8* | 5 | 0.768 | 0.610 | 0.793 | 0.86 | 2.45 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.667 | 0.661 | 0.677 | 1.00 | 2.83 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.616 | 0.603 | 0.698 | 1.08 | 3.06 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.608 | 0.594 | 0.630 | 1.10 | 3.10 |  |
| ballista_flight_py | deliver to Python | 8* | 4 | 0.685 | 0.674 | 0.713 | 0.97 | 2.75 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.667 | 0.657 | 0.698 | 1.00 | 2.83 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.623 | 0.612 | 0.693 | 1.07 | 3.03 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.642 | 0.614 | 0.698 | 1.04 | 2.94 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.710 | 0.668 | 0.842 | 0.94 | 2.65 |  |
| sail | compute | 1 | 5 | 0.729 | 0.710 | 0.743 | 1.00 | 2.59 |  |
| sail | compute | 2 | 4 | 0.716 | 0.700 | 0.731 | 1.02 | 2.63 |  |
| sail | compute | 4 | 5 | 0.682 | 0.648 | 0.716 | 1.07 | 2.77 |  |
| sail | compute | 8* | 5 | 0.707 | 0.667 | 0.729 | 1.03 | 2.67 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.956 | 0.939 | 0.983 | 1.00 | 1.97 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.872 | 0.815 | 0.895 | 1.10 | 2.16 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.872 | 0.862 | 0.930 | 1.10 | 2.16 |  |
| sail_stream_py | deliver to Python | 8* | 1 | 0.881 | 0.881 | 0.881 | 1.09 | 2.14 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.758 | 0.754 | 0.793 | 1.00 | 2.49 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.723 | 0.704 | 0.741 | 1.05 | 2.61 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.713 | 0.698 | 0.720 | 1.06 | 2.64 |  |
| sail_flight_py | deliver to Python | 8* | 2 | 0.746 | 0.737 | 0.756 | 1.02 | 2.53 |  |

## subtract 8-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 1.955 | 1.942 | 2.033 | 1.00 | 1.00 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 1.315 | 1.292 | 1.397 | 1.49 | 1.49 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 1.054 | 1.002 | 1.074 | 1.86 | 1.86 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 1.016 | 0.979 | 1.073 | 1.92 | 1.92 |  |
| ballista | compute | 1 | 5 | 2.185 | 2.160 | 2.620 | 1.00 | 0.89 |  |
| ballista | compute | 2 | 5 | 1.283 | 1.269 | 1.314 | 1.70 | 1.52 |  |
| ballista | compute | 4 | 5 | 0.819 | 0.809 | 0.826 | 2.67 | 2.39 |  |
| ballista | compute | 8* | 5 | 0.798 | 0.795 | 0.815 | 2.74 | 2.45 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 3.561 | 3.506 | 3.590 | 1.00 | 0.55 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 2.305 | 2.280 | 2.314 | 1.55 | 0.85 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 1.838 | 1.814 | 2.008 | 1.94 | 1.06 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 1.877 | 1.862 | 1.928 | 1.90 | 1.04 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 3.645 | 3.590 | 3.731 | 1.00 | 0.54 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 2.375 | 2.358 | 2.390 | 1.53 | 0.82 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 1.987 | 1.970 | 2.057 | 1.83 | 0.98 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 2.067 | 2.063 | 2.219 | 1.76 | 0.95 |  |
| sail | compute | 1 | 5 | 1.898 | 1.857 | 1.956 | 1.00 | 1.03 |  |
| sail | compute | 2 | 5 | 1.109 | 1.097 | 1.121 | 1.71 | 1.76 |  |
| sail | compute | 4 | 5 | 0.683 | 0.660 | 0.737 | 2.78 | 2.86 |  |
| sail | compute | 8* | 3 | 0.611 | 0.610 | 0.613 | 3.11 | 3.20 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 18.911 | 18.839 | 18.975 | 1.00 | 0.10 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 12.920 | 12.894 | 12.985 | 1.46 | 0.15 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 12.154 | 12.078 | 12.231 | 1.56 | 0.16 |  |
| sail_stream_py | deliver to Python | 8* | 0 | - | - | - | - | - | swap: pswpin +105 |
| sail_flight_py | deliver to Python | 1 | 5 | 3.554 | 3.496 | 3.562 | 1.00 | 0.55 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 2.145 | 2.073 | 2.187 | 1.66 | 0.91 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 1.623 | 1.616 | 1.799 | 2.19 | 1.20 |  |
| sail_flight_py | deliver to Python | 8* | 2 | 1.776 | 1.732 | 1.821 | 2.00 | 1.10 |  |
