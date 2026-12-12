# Series summary

Times are medians of valid measured runs (`t_total_s`, seconds). A trailing `*` in the P column marks a point whose CPUs include SMT siblings (hollow marker in the plots). polars-bio at P = 1 is the single-threaded reference point.

Endpoint - where the clock stops (bench/config.py, VARIANT_ENDPOINT): `compute` - the result is computed and stays in the engine, the client gets only the row counts of the tasks; `deliver to Python` / `deliver to Rust` - every row of the result reaches a client process in that language and is counted there; polars-bio computes in the client's own Python process, its batches pass through Python and are counted (both at once). No variant keeps the result after the run.

## coverage 1-2

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.109 | 0.107 | 0.111 | 1.00 | 1.00 | 275 | - |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.088 | 0.085 | 0.095 | 1.24 | 1.24 | 279 | - |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.079 | 0.076 | 0.083 | 1.39 | 1.39 | 294 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.083 | 0.081 | 0.092 | 1.32 | 1.32 | 316 | - |  |
| ballista | compute | 1 | 5 | 0.100 | 0.096 | 0.125 | 1.00 | 1.10 | 198 | - |  |
| ballista | compute | 2 | 5 | 0.076 | 0.074 | 0.080 | 1.31 | 1.43 | 259 | - |  |
| ballista | compute | 4 | 5 | 0.073 | 0.070 | 0.079 | 1.37 | 1.50 | 365 | - |  |
| ballista | compute | 8* | 5 | 0.077 | 0.073 | 0.083 | 1.30 | 1.43 | 598 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.108 | 0.107 | 0.108 | 1.00 | 1.02 | 304 | - |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.085 | 0.083 | 0.087 | 1.27 | 1.29 | 365 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.077 | 0.076 | 0.079 | 1.40 | 1.42 | 486 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.081 | 0.079 | 0.087 | 1.33 | 1.36 | 705 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.108 | 0.106 | 0.109 | 1.00 | 1.02 | 201 | - |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.086 | 0.084 | 0.093 | 1.26 | 1.28 | 265 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.079 | 0.075 | 0.092 | 1.36 | 1.39 | 384 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.088 | 0.081 | 0.092 | 1.23 | 1.25 | 587 | - |  |
| sail | compute | 1 | 5 | 0.090 | 0.083 | 0.107 | 1.00 | 1.22 | 540 | - |  |
| sail | compute | 2 | 5 | 0.072 | 0.067 | 0.079 | 1.25 | 1.52 | 577 | - |  |
| sail | compute | 4 | 5 | 0.073 | 0.070 | 0.087 | 1.23 | 1.50 | 565 | - |  |
| sail | compute | 8* | 5 | 0.075 | 0.073 | 0.083 | 1.19 | 1.46 | 613 | - |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.225 | 0.207 | 0.227 | 1.00 | 0.49 | 613 | - |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.185 | 0.176 | 0.189 | 1.22 | 0.59 | 654 | - |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.173 | 0.168 | 0.175 | 1.31 | 0.63 | 664 | - |  |
| sail_stream_py | deliver to Python | 8* | 5 | 0.172 | 0.169 | 0.181 | 1.31 | 0.64 | 726 | - |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.101 | 0.099 | 0.104 | 1.00 | 1.08 | 552 | - |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.086 | 0.082 | 0.090 | 1.18 | 1.28 | 591 | - |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.080 | 0.073 | 0.086 | 1.27 | 1.38 | 586 | - |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.081 | 0.079 | 0.105 | 1.26 | 1.36 | 652 | - |  |

## coverage 2-1

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.127 | 0.126 | 0.135 | 1.00 | 1.00 | 272 | - |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.095 | 0.091 | 0.099 | 1.35 | 1.35 | 286 | - |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.079 | 0.076 | 0.082 | 1.62 | 1.62 | 301 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.085 | 0.078 | 0.124 | 1.49 | 1.49 | 322 | - |  |
| ballista | compute | 1 | 5 | 0.113 | 0.113 | 0.115 | 1.00 | 1.13 | 191 | - |  |
| ballista | compute | 2 | 5 | 0.085 | 0.082 | 0.089 | 1.33 | 1.50 | 253 | - |  |
| ballista | compute | 4 | 5 | 0.073 | 0.067 | 0.077 | 1.55 | 1.75 | 360 | - |  |
| ballista | compute | 8* | 5 | 0.072 | 0.067 | 0.074 | 1.57 | 1.77 | 583 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.134 | 0.132 | 0.135 | 1.00 | 0.95 | 298 | - |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.096 | 0.095 | 0.098 | 1.40 | 1.33 | 360 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.078 | 0.076 | 0.083 | 1.71 | 1.63 | 478 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.081 | 0.079 | 0.087 | 1.66 | 1.58 | 703 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.133 | 0.132 | 0.134 | 1.00 | 0.96 | 197 | - |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.096 | 0.093 | 0.100 | 1.38 | 1.32 | 258 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.079 | 0.079 | 0.086 | 1.68 | 1.61 | 370 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.081 | 0.079 | 0.092 | 1.64 | 1.57 | 597 | - |  |
| sail | compute | 1 | 5 | 0.105 | 0.101 | 0.113 | 1.00 | 1.21 | 547 | - |  |
| sail | compute | 2 | 5 | 0.073 | 0.073 | 0.076 | 1.44 | 1.74 | 552 | - |  |
| sail | compute | 4 | 5 | 0.060 | 0.054 | 0.074 | 1.76 | 2.13 | 640 | - |  |
| sail | compute | 8* | 5 | 0.059 | 0.057 | 0.062 | 1.79 | 2.17 | 651 | - |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.351 | 0.347 | 0.355 | 1.00 | 0.36 | 560 | - |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.265 | 0.255 | 0.279 | 1.32 | 0.48 | 657 | - |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.262 | 0.258 | 0.268 | 1.34 | 0.49 | 723 | - |  |
| sail_stream_py | deliver to Python | 8* | 5 | 0.265 | 0.256 | 0.275 | 1.33 | 0.48 | 757 | - |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.128 | 0.124 | 0.133 | 1.00 | 0.99 | 519 | - |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.091 | 0.083 | 0.095 | 1.41 | 1.40 | 585 | - |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.073 | 0.071 | 0.075 | 1.76 | 1.75 | 670 | - |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.077 | 0.070 | 0.078 | 1.67 | 1.66 | 686 | - |  |

## coverage 3-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.441 | 0.435 | 0.446 | 1.00 | 1.00 | 355 | - |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.295 | 0.279 | 0.301 | 1.49 | 1.49 | 368 | - |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.242 | 0.241 | 0.261 | 1.82 | 1.82 | 387 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.215 | 0.212 | 0.293 | 2.05 | 2.05 | 421 | - |  |
| ballista | compute | 1 | 5 | 0.359 | 0.357 | 0.366 | 1.00 | 1.23 | 226 | - |  |
| ballista | compute | 2 | 5 | 0.240 | 0.237 | 0.242 | 1.50 | 1.84 | 298 | - |  |
| ballista | compute | 4 | 5 | 0.183 | 0.174 | 0.194 | 1.96 | 2.41 | 442 | - |  |
| ballista | compute | 8* | 5 | 0.179 | 0.159 | 0.183 | 2.01 | 2.47 | 654 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.439 | 0.433 | 0.446 | 1.00 | 1.01 | 331 | - |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.289 | 0.277 | 0.290 | 1.52 | 1.53 | 390 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.223 | 0.213 | 0.241 | 1.96 | 1.98 | 536 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.211 | 0.205 | 0.213 | 2.08 | 2.09 | 773 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.446 | 0.444 | 0.449 | 1.00 | 0.99 | 232 | - |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.290 | 0.283 | 0.301 | 1.54 | 1.52 | 318 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.229 | 0.214 | 0.238 | 1.95 | 1.93 | 453 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.223 | 0.210 | 0.233 | 2.00 | 1.98 | 671 | - |  |
| sail | compute | 1 | 5 | 0.371 | 0.365 | 0.382 | 1.00 | 1.19 | 572 | - |  |
| sail | compute | 2 | 5 | 0.244 | 0.240 | 0.247 | 1.52 | 1.81 | 645 | - |  |
| sail | compute | 4 | 5 | 0.179 | 0.176 | 0.191 | 2.08 | 2.47 | 697 | - |  |
| sail | compute | 8* | 5 | 0.219 | 0.170 | 0.228 | 1.69 | 2.01 | 904 | - |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 1.505 | 1.489 | 1.546 | 1.00 | 0.29 | 666 | 572 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 1.066 | 1.064 | 1.089 | 1.41 | 0.41 | 736 | 636 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.984 | 0.981 | 0.988 | 1.53 | 0.45 | 912 | 807 |  |
| sail_stream_py | deliver to Python | 8* | 5 | 0.986 | 0.962 | 1.018 | 1.53 | 0.45 | 1096 | 989 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.438 | 0.437 | 0.445 | 1.00 | 1.01 | 590 | - |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.302 | 0.299 | 0.306 | 1.45 | 1.46 | 632 | - |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.215 | 0.212 | 0.227 | 2.04 | 2.06 | 726 | - |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.221 | 0.217 | 0.223 | 1.98 | 2.00 | 975 | - |  |

## coverage 7-3

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.315 | 0.312 | 0.327 | 1.00 | 1.00 | 342 | - |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.241 | 0.232 | 0.253 | 1.31 | 1.31 | 360 | - |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.224 | 0.218 | 0.254 | 1.40 | 1.40 | 378 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.215 | 0.208 | 0.218 | 1.47 | 1.47 | 402 | - |  |
| ballista | compute | 1 | 5 | 0.253 | 0.246 | 0.256 | 1.00 | 1.25 | 253 | - |  |
| ballista | compute | 2 | 5 | 0.203 | 0.200 | 0.225 | 1.25 | 1.55 | 354 | - |  |
| ballista | compute | 4 | 5 | 0.182 | 0.176 | 0.199 | 1.39 | 1.74 | 475 | - |  |
| ballista | compute | 8* | 5 | 0.194 | 0.189 | 0.205 | 1.30 | 1.62 | 714 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.295 | 0.294 | 0.301 | 1.00 | 1.07 | 359 | - |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.221 | 0.219 | 0.242 | 1.33 | 1.43 | 463 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.211 | 0.192 | 0.214 | 1.40 | 1.50 | 567 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.221 | 0.215 | 0.226 | 1.33 | 1.42 | 842 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.294 | 0.291 | 0.297 | 1.00 | 1.07 | 265 | - |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.232 | 0.221 | 0.241 | 1.26 | 1.36 | 363 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.203 | 0.201 | 0.232 | 1.45 | 1.55 | 509 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.220 | 0.214 | 0.227 | 1.34 | 1.43 | 694 | - |  |
| sail | compute | 1 | 5 | 0.274 | 0.268 | 0.281 | 1.00 | 1.15 | 646 | - |  |
| sail | compute | 2 | 5 | 0.213 | 0.201 | 0.220 | 1.29 | 1.48 | 685 | - |  |
| sail | compute | 4 | 5 | 0.186 | 0.172 | 0.200 | 1.48 | 1.70 | 759 | - |  |
| sail | compute | 8* | 5 | 0.191 | 0.182 | 0.203 | 1.44 | 1.65 | 986 | - |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 1.039 | 1.028 | 1.044 | 1.00 | 0.30 | 727 | 630 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.810 | 0.785 | 0.819 | 1.28 | 0.39 | 825 | 737 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.747 | 0.729 | 0.777 | 1.39 | 0.42 | 907 | 814 |  |
| sail_stream_py | deliver to Python | 8* | 5 | 0.749 | 0.743 | 0.788 | 1.39 | 0.42 | 1221 | 1122 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.310 | 0.301 | 0.317 | 1.00 | 1.02 | 670 | - |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.248 | 0.233 | 0.255 | 1.25 | 1.27 | 679 | - |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.214 | 0.210 | 0.229 | 1.45 | 1.47 | 844 | - |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.227 | 0.212 | 0.258 | 1.37 | 1.39 | 1010 | - |  |

## coverage 7-8

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.854 | 0.837 | 0.863 | 1.00 | 1.00 | 572 | 429 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.710 | 0.704 | 0.732 | 1.20 | 1.20 | 604 | 520 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.667 | 0.647 | 0.686 | 1.28 | 1.28 | 660 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.691 | 0.684 | 0.712 | 1.24 | 1.24 | 706 | 624 |  |
| ballista | compute | 1 | 5 | 0.666 | 0.651 | 0.675 | 1.00 | 1.28 | 532 | - |  |
| ballista | compute | 2 | 5 | 0.624 | 0.616 | 0.727 | 1.07 | 1.37 | 786 | - |  |
| ballista | compute | 4 | 5 | 0.664 | 0.656 | 0.875 | 1.00 | 1.29 | 1126 | - |  |
| ballista | compute | 8* | 5 | 0.826 | 0.689 | 0.859 | 0.81 | 1.03 | 1502 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.699 | 0.690 | 0.760 | 1.00 | 1.22 | 620 | - |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.623 | 0.599 | 0.728 | 1.12 | 1.37 | 845 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.649 | 0.621 | 0.828 | 1.08 | 1.32 | 1045 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.702 | 0.640 | 0.727 | 1.00 | 1.22 | 1268 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.694 | 0.687 | 0.719 | 1.00 | 1.23 | 543 | - |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.646 | 0.637 | 0.740 | 1.08 | 1.32 | 614 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.754 | 0.634 | 0.791 | 0.92 | 1.13 | 1141 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.730 | 0.711 | 0.811 | 0.95 | 1.17 | 1341 | - |  |
| sail | compute | 1 | 5 | 0.791 | 0.778 | 0.875 | 1.00 | 1.08 | 1155 | 1047 |  |
| sail | compute | 2 | 5 | 0.756 | 0.741 | 0.818 | 1.05 | 1.13 | 1431 | 1222 |  |
| sail | compute | 4 | 5 | 0.723 | 0.707 | 0.817 | 1.09 | 1.18 | 1311 | 1211 |  |
| sail | compute | 8* | 5 | 0.720 | 0.714 | 0.733 | 1.10 | 1.19 | 1599 | 1476 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 1.554 | 1.541 | 1.582 | 1.00 | 0.55 | 1229 | 1108 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 1.328 | 1.310 | 1.352 | 1.17 | 0.64 | 1269 | 1097 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 1.298 | 1.281 | 1.308 | 1.20 | 0.66 | 1503 | 1287 |  |
| sail_stream_py | deliver to Python | 8* | 5 | 1.268 | 1.185 | 1.296 | 1.23 | 0.67 | 1699 | 1602 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.820 | 0.817 | 0.834 | 1.00 | 1.04 | 1177 | 1078 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.765 | 0.751 | 0.790 | 1.07 | 1.12 | 1366 | 1203 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.726 | 0.651 | 0.740 | 1.13 | 1.18 | 1337 | 1242 |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.740 | 0.626 | 0.772 | 1.11 | 1.15 | 1591 | 1445 |  |

## coverage 8-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 2.301 | 2.285 | 2.316 | 1.00 | 1.00 | 543 | 517 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 1.282 | 1.265 | 1.308 | 1.79 | 1.79 | 590 | 568 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.718 | 0.710 | 0.741 | 3.20 | 3.20 | 654 | 600 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.601 | 0.563 | 0.659 | 3.83 | 3.83 | 704 | - |  |
| ballista | compute | 1 | 5 | 1.811 | 1.808 | 1.900 | 1.00 | 1.27 | 230 | 186 |  |
| ballista | compute | 2 | 5 | 0.986 | 0.978 | 1.004 | 1.84 | 2.33 | 291 | - |  |
| ballista | compute | 4 | 5 | 0.576 | 0.568 | 0.585 | 3.14 | 4.00 | 453 | - |  |
| ballista | compute | 8* | 5 | 0.448 | 0.440 | 0.454 | 4.04 | 5.14 | 722 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 2.410 | 2.397 | 2.435 | 1.00 | 0.95 | 341 | 285 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 1.330 | 1.301 | 1.361 | 1.81 | 1.73 | 442 | 338 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.844 | 0.833 | 0.907 | 2.85 | 2.73 | 585 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.651 | 0.640 | 0.664 | 3.70 | 3.53 | 835 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 2.482 | 2.444 | 2.489 | 1.00 | 0.93 | 246 | 203 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 1.332 | 1.322 | 1.345 | 1.86 | 1.73 | 350 | 257 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.853 | 0.820 | 0.926 | 2.91 | 2.70 | 463 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.663 | 0.655 | 0.673 | 3.74 | 3.47 | 738 | - |  |
| sail | compute | 1 | 5 | 1.856 | 1.843 | 1.863 | 1.00 | 1.24 | 600 | 530 |  |
| sail | compute | 2 | 5 | 1.019 | 1.005 | 1.021 | 1.82 | 2.26 | 657 | 585 |  |
| sail | compute | 4 | 5 | 0.577 | 0.570 | 0.590 | 3.22 | 3.99 | 720 | 643 |  |
| sail | compute | 8* | 5 | 0.439 | 0.428 | 0.448 | 4.23 | 5.25 | 957 | - |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 9.136 | 9.100 | 9.198 | 1.00 | 0.25 | 793 | 699 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 6.069 | 5.968 | 6.170 | 1.51 | 0.38 | 889 | 791 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 5.538 | 5.515 | 5.656 | 1.65 | 0.42 | 1018 | 927 |  |
| sail_stream_py | deliver to Python | 8* | 5 | 5.499 | 5.473 | 5.627 | 1.66 | 0.42 | 1253 | 1166 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 2.446 | 2.428 | 2.451 | 1.00 | 0.94 | 579 | 505 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 1.364 | 1.341 | 1.380 | 1.79 | 1.69 | 669 | 595 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.831 | 0.821 | 0.850 | 2.94 | 2.77 | 774 | 702 |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.646 | 0.637 | 0.712 | 3.78 | 3.56 | 994 | 917 |  |

## merge 1

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.037 | 0.031 | 0.041 | 1.00 | 1.00 | 242 | - |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.035 | 0.030 | 0.038 | 1.08 | 1.08 | 251 | - |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.039 | 0.036 | 0.044 | 0.95 | 0.95 | 265 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.044 | 0.043 | 0.047 | 0.84 | 0.84 | 303 | - |  |
| ballista | compute | 1 | 5 | 0.070 | 0.069 | 0.072 | 1.00 | 0.54 | 186 | - |  |
| ballista | compute | 2 | 5 | 0.064 | 0.061 | 0.070 | 1.09 | 0.58 | 242 | - |  |
| ballista | compute | 4 | 5 | 0.069 | 0.064 | 0.069 | 1.01 | 0.54 | 352 | - |  |
| ballista | compute | 8* | 5 | 0.082 | 0.075 | 0.109 | 0.85 | 0.46 | 569 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.080 | 0.078 | 0.082 | 1.00 | 0.47 | 296 | - |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.072 | 0.071 | 0.073 | 1.10 | 0.52 | 352 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.076 | 0.074 | 0.078 | 1.05 | 0.49 | 466 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.083 | 0.082 | 0.085 | 0.95 | 0.45 | 681 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.079 | 0.078 | 0.081 | 1.00 | 0.47 | 193 | - |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.075 | 0.074 | 0.080 | 1.05 | 0.50 | 249 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.079 | 0.078 | 0.086 | 1.00 | 0.47 | 360 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.091 | 0.084 | 0.094 | 0.87 | 0.41 | 577 | - |  |
| sail | compute | 1 | 5 | 0.074 | 0.069 | 0.079 | 1.00 | 0.50 | 536 | - |  |
| sail | compute | 2 | 5 | 0.074 | 0.073 | 0.083 | 1.00 | 0.50 | 582 | - |  |
| sail | compute | 4 | 5 | 0.073 | 0.069 | 0.083 | 1.02 | 0.51 | 604 | - |  |
| sail | compute | 8* | 5 | 0.071 | 0.068 | 0.077 | 1.04 | 0.52 | 626 | - |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.184 | 0.179 | 0.193 | 1.00 | 0.20 | 588 | - |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.173 | 0.164 | 0.178 | 1.06 | 0.21 | 663 | - |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.163 | 0.158 | 0.182 | 1.13 | 0.23 | 667 | - |  |
| sail_stream_py | deliver to Python | 8* | 5 | 0.172 | 0.164 | 0.182 | 1.07 | 0.22 | 713 | - |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.092 | 0.078 | 0.099 | 1.00 | 0.41 | 564 | - |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.089 | 0.085 | 0.092 | 1.03 | 0.42 | 595 | - |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.079 | 0.074 | 0.082 | 1.17 | 0.47 | 609 | - |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.078 | 0.077 | 0.088 | 1.18 | 0.48 | 639 | - |  |

## merge 2

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.054 | 0.051 | 0.056 | 1.00 | 1.00 | 250 | - |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.049 | 0.048 | 0.073 | 1.10 | 1.10 | 263 | - |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.049 | 0.043 | 0.051 | 1.10 | 1.10 | 277 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.055 | 0.053 | 0.057 | 0.98 | 0.98 | 315 | - |  |
| ballista | compute | 1 | 5 | 0.098 | 0.095 | 0.099 | 1.00 | 0.55 | 193 | - |  |
| ballista | compute | 2 | 5 | 0.085 | 0.084 | 0.090 | 1.16 | 0.64 | 253 | - |  |
| ballista | compute | 4 | 5 | 0.098 | 0.095 | 0.103 | 1.01 | 0.55 | 375 | - |  |
| ballista | compute | 8* | 5 | 0.129 | 0.120 | 0.144 | 0.76 | 0.42 | 593 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.109 | 0.108 | 0.110 | 1.00 | 0.50 | 303 | - |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.095 | 0.094 | 0.098 | 1.15 | 0.57 | 363 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.108 | 0.103 | 0.109 | 1.01 | 0.50 | 482 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.131 | 0.128 | 0.134 | 0.83 | 0.41 | 704 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.109 | 0.108 | 0.112 | 1.00 | 0.50 | 198 | - |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.097 | 0.093 | 0.102 | 1.12 | 0.55 | 259 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.111 | 0.110 | 0.118 | 0.98 | 0.49 | 376 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.140 | 0.136 | 0.150 | 0.78 | 0.39 | 598 | - |  |
| sail | compute | 1 | 5 | 0.096 | 0.085 | 0.109 | 1.00 | 0.56 | 518 | - |  |
| sail | compute | 2 | 5 | 0.114 | 0.099 | 0.122 | 0.84 | 0.47 | 606 | - |  |
| sail | compute | 4 | 5 | 0.114 | 0.111 | 0.126 | 0.85 | 0.48 | 654 | - |  |
| sail | compute | 8* | 5 | 0.122 | 0.115 | 0.141 | 0.79 | 0.44 | 707 | - |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.220 | 0.216 | 0.244 | 1.00 | 0.25 | 603 | - |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.214 | 0.200 | 0.223 | 1.03 | 0.25 | 624 | - |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.238 | 0.228 | 0.247 | 0.93 | 0.23 | 751 | - |  |
| sail_stream_py | deliver to Python | 8* | 5 | 0.242 | 0.223 | 0.252 | 0.91 | 0.22 | 781 | - |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.109 | 0.105 | 0.116 | 1.00 | 0.50 | 518 | - |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.112 | 0.101 | 0.121 | 0.97 | 0.48 | 579 | - |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.130 | 0.116 | 0.132 | 0.84 | 0.42 | 686 | - |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.126 | 0.116 | 0.127 | 0.87 | 0.43 | 730 | - |  |

## merge 3

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.164 | 0.160 | 0.167 | 1.00 | 1.00 | 294 | - |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.135 | 0.126 | 0.137 | 1.21 | 1.21 | 316 | - |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.125 | 0.117 | 0.132 | 1.31 | 1.31 | 343 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.127 | 0.124 | 0.132 | 1.28 | 1.28 | 384 | - |  |
| ballista | compute | 1 | 5 | 0.225 | 0.168 | 0.236 | 1.00 | 0.73 | 219 | - |  |
| ballista | compute | 2 | 5 | 0.109 | 0.105 | 0.113 | 2.06 | 1.50 | 297 | - |  |
| ballista | compute | 4 | 5 | 0.088 | 0.086 | 0.105 | 2.55 | 1.86 | 418 | - |  |
| ballista | compute | 8* | 5 | 0.112 | 0.102 | 0.119 | 2.00 | 1.46 | 644 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.169 | 0.165 | 0.172 | 1.00 | 0.97 | 323 | - |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.108 | 0.106 | 0.110 | 1.57 | 1.52 | 404 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.098 | 0.095 | 0.100 | 1.73 | 1.67 | 525 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.100 | 0.097 | 0.102 | 1.70 | 1.64 | 742 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.173 | 0.169 | 0.175 | 1.00 | 0.94 | 222 | - |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.110 | 0.107 | 0.115 | 1.57 | 1.49 | 303 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.091 | 0.087 | 0.101 | 1.90 | 1.79 | 422 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.104 | 0.102 | 0.106 | 1.67 | 1.58 | 640 | - |  |
| sail | compute | 1 | 5 | 0.187 | 0.173 | 0.193 | 1.00 | 0.88 | 587 | - |  |
| sail | compute | 2 | 5 | 0.132 | 0.128 | 0.137 | 1.42 | 1.24 | 636 | - |  |
| sail | compute | 4 | 5 | 0.096 | 0.091 | 0.102 | 1.95 | 1.71 | 700 | - |  |
| sail | compute | 8* | 5 | 0.111 | 0.102 | 0.115 | 1.68 | 1.47 | 855 | - |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.209 | 0.201 | 0.221 | 1.00 | 0.78 | 636 | - |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.165 | 0.156 | 0.172 | 1.27 | 0.99 | 686 | - |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.136 | 0.124 | 0.145 | 1.54 | 1.20 | 734 | - |  |
| sail_stream_py | deliver to Python | 8* | 5 | 0.142 | 0.136 | 0.158 | 1.47 | 1.15 | 900 | - |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.184 | 0.178 | 0.219 | 1.00 | 0.89 | 589 | - |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.125 | 0.114 | 0.144 | 1.47 | 1.31 | 667 | - |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.107 | 0.100 | 0.113 | 1.73 | 1.53 | 706 | - |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.122 | 0.111 | 0.136 | 1.51 | 1.34 | 883 | - |  |

## merge 5

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 4.078 | 4.023 | 4.114 | 1.00 | 1.00 | 1803 | 1789 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 3.631 | 3.504 | 3.956 | 1.12 | 1.12 | 1835 | 1819 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 3.379 | 3.062 | 3.605 | 1.21 | 1.21 | 1893 | 1686 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 3.219 | 3.117 | 3.792 | 1.27 | 1.27 | 2096 | 1895 |  |
| ballista | compute | 1 | 5 | 4.276 | 4.201 | 4.405 | 1.00 | 0.95 | 785 | 692 |  |
| ballista | compute | 2 | 5 | 2.602 | 2.597 | 2.725 | 1.64 | 1.57 | 1401 | 1212 |  |
| ballista | compute | 4 | 5 | 1.925 | 1.893 | 2.009 | 2.22 | 2.12 | 1585 | 1226 |  |
| ballista | compute | 8* | 5 | 1.925 | 1.913 | 1.956 | 2.22 | 2.12 | 2049 | 1342 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 4.167 | 4.163 | 4.260 | 1.00 | 0.98 | 883 | 774 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 2.649 | 2.498 | 2.777 | 1.57 | 1.54 | 1525 | 1319 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 1.997 | 1.968 | 2.048 | 2.09 | 2.04 | 1716 | 1323 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 1.995 | 1.968 | 2.092 | 2.09 | 2.04 | 2101 | 1512 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 4.193 | 4.158 | 4.242 | 1.00 | 0.97 | 782 | 683 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 2.664 | 2.574 | 2.689 | 1.57 | 1.53 | 1414 | 1223 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 1.965 | 1.953 | 2.025 | 2.13 | 2.08 | 1615 | 1290 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 2.014 | 1.989 | 2.266 | 2.08 | 2.03 | 2069 | 1357 |  |
| sail | compute | 1 | 5 | 4.920 | 4.711 | 5.112 | 1.00 | 0.83 | 1851 | 1782 |  |
| sail | compute | 2 | 5 | 3.100 | 3.007 | 3.198 | 1.59 | 1.32 | 1845 | 1777 |  |
| sail | compute | 4 | 5 | 2.245 | 2.211 | 2.307 | 2.19 | 1.82 | 2014 | 1946 |  |
| sail | compute | 8* | 5 | 2.278 | 2.252 | 2.429 | 2.16 | 1.79 | 2322 | 2190 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 5.440 | 5.414 | 5.491 | 1.00 | 0.75 | 1627 | 1536 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 3.608 | 3.586 | 3.660 | 1.51 | 1.13 | 1910 | 1819 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 2.771 | 2.758 | 2.822 | 1.96 | 1.47 | 2149 | 2058 |  |
| sail_stream_py | deliver to Python | 8* | 5 | 2.848 | 2.809 | 2.957 | 1.91 | 1.43 | 2457 | 2237 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 4.717 | 4.693 | 4.732 | 1.00 | 0.86 | 1710 | 1637 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 3.013 | 2.982 | 3.102 | 1.57 | 1.35 | 2083 | 2012 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 2.268 | 2.243 | 2.306 | 2.08 | 1.80 | 2037 | 1966 |  |
| sail_flight_py | deliver to Python | 8* | 5 | 2.349 | 2.314 | 2.438 | 2.01 | 1.74 | 2312 | 2177 |  |

## merge 7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.118 | 0.114 | 0.120 | 1.00 | 1.00 | 280 | - |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.102 | 0.097 | 0.111 | 1.15 | 1.15 | 296 | - |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.089 | 0.084 | 0.091 | 1.32 | 1.32 | 317 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.092 | 0.089 | 0.101 | 1.28 | 1.28 | 347 | - |  |
| ballista | compute | 1 | 5 | 0.188 | 0.184 | 0.246 | 1.00 | 0.62 | 203 | - |  |
| ballista | compute | 2 | 5 | 0.149 | 0.147 | 0.180 | 1.26 | 0.79 | 282 | - |  |
| ballista | compute | 4 | 5 | 0.172 | 0.167 | 0.188 | 1.10 | 0.69 | 397 | - |  |
| ballista | compute | 8* | 5 | 0.244 | 0.241 | 0.257 | 0.77 | 0.48 | 634 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.198 | 0.197 | 0.199 | 1.00 | 0.59 | 311 | - |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.158 | 0.156 | 0.160 | 1.25 | 0.74 | 385 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.186 | 0.183 | 0.225 | 1.07 | 0.63 | 503 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.262 | 0.262 | 0.265 | 0.75 | 0.45 | 743 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.199 | 0.195 | 0.200 | 1.00 | 0.59 | 210 | - |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.162 | 0.160 | 0.163 | 1.23 | 0.73 | 281 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.193 | 0.182 | 0.200 | 1.03 | 0.61 | 403 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.264 | 0.261 | 0.268 | 0.75 | 0.45 | 641 | - |  |
| sail | compute | 1 | 5 | 0.180 | 0.175 | 0.188 | 1.00 | 0.65 | 601 | - |  |
| sail | compute | 2 | 5 | 0.173 | 0.166 | 0.177 | 1.04 | 0.68 | 627 | - |  |
| sail | compute | 4 | 5 | 0.212 | 0.198 | 0.224 | 0.85 | 0.55 | 753 | - |  |
| sail | compute | 8* | 5 | 0.313 | 0.294 | 0.318 | 0.57 | 0.38 | 935 | - |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.391 | 0.382 | 0.405 | 1.00 | 0.30 | 599 | - |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.373 | 0.371 | 0.390 | 1.05 | 0.32 | 731 | - |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.390 | 0.373 | 0.393 | 1.00 | 0.30 | 837 | - |  |
| sail_stream_py | deliver to Python | 8* | 5 | 0.490 | 0.475 | 0.511 | 0.80 | 0.24 | 1066 | - |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.194 | 0.167 | 0.199 | 1.00 | 0.61 | 605 | - |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.198 | 0.182 | 0.203 | 0.98 | 0.59 | 695 | - |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.221 | 0.216 | 0.230 | 0.88 | 0.53 | 751 | - |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.321 | 0.315 | 0.359 | 0.60 | 0.37 | 973 | - |  |

## merge 8

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.753 | 0.750 | 0.763 | 1.00 | 1.00 | 498 | 469 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.567 | 0.562 | 0.592 | 1.33 | 1.33 | 538 | - |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.469 | 0.443 | 0.503 | 1.61 | 1.61 | 586 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.517 | 0.466 | 0.527 | 1.46 | 1.46 | 682 | - |  |
| ballista | compute | 1 | 5 | 0.603 | 0.592 | 0.640 | 1.00 | 1.25 | 328 | - |  |
| ballista | compute | 2 | 5 | 0.377 | 0.361 | 0.387 | 1.60 | 2.00 | 508 | - |  |
| ballista | compute | 4 | 5 | 0.262 | 0.258 | 0.338 | 2.31 | 2.88 | 615 | - |  |
| ballista | compute | 8* | 5 | 0.264 | 0.258 | 0.272 | 2.29 | 2.86 | 847 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.691 | 0.672 | 0.706 | 1.00 | 1.09 | 429 | - |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.368 | 0.355 | 0.385 | 1.88 | 2.05 | 616 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.261 | 0.255 | 0.330 | 2.65 | 2.88 | 705 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.262 | 0.261 | 0.268 | 2.64 | 2.88 | 957 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.646 | 0.645 | 0.655 | 1.00 | 1.17 | 327 | - |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.382 | 0.369 | 0.499 | 1.69 | 1.97 | 510 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.267 | 0.263 | 0.327 | 2.42 | 2.82 | 603 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.274 | 0.267 | 0.275 | 2.36 | 2.75 | 850 | - |  |
| sail | compute | 1 | 5 | 0.798 | 0.790 | 0.820 | 1.00 | 0.94 | 758 | 690 |  |
| sail | compute | 2 | 5 | 0.478 | 0.463 | 0.485 | 1.67 | 1.57 | 792 | - |  |
| sail | compute | 4 | 5 | 0.312 | 0.311 | 0.328 | 2.55 | 2.41 | 869 | - |  |
| sail | compute | 8* | 5 | 0.299 | 0.297 | 0.308 | 2.67 | 2.52 | 1106 | - |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.818 | 0.809 | 0.834 | 1.00 | 0.92 | 713 | 630 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.497 | 0.496 | 0.504 | 1.65 | 1.51 | 855 | - |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.334 | 0.329 | 0.363 | 2.45 | 2.25 | 910 | - |  |
| sail_stream_py | deliver to Python | 8* | 5 | 0.326 | 0.318 | 0.340 | 2.51 | 2.31 | 1138 | - |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.808 | 0.796 | 0.825 | 1.00 | 0.93 | 779 | 709 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.480 | 0.473 | 0.491 | 1.69 | 1.57 | 872 | - |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.317 | 0.316 | 0.326 | 2.55 | 2.38 | 893 | - |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.308 | 0.306 | 0.329 | 2.62 | 2.44 | 1116 | - |  |

## nearest 1-2

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.254 | 0.251 | 0.259 | 1.00 | 1.00 | 321 | - |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.188 | 0.181 | 0.197 | 1.35 | 1.35 | 335 | - |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.153 | 0.149 | 0.159 | 1.66 | 1.66 | 358 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.154 | 0.151 | 0.184 | 1.64 | 1.64 | 401 | - |  |
| ballista | compute | 1 | 5 | 0.265 | 0.260 | 0.269 | 1.00 | 0.96 | 256 | - |  |
| ballista | compute | 2 | 5 | 0.189 | 0.178 | 0.196 | 1.40 | 1.34 | 343 | - |  |
| ballista | compute | 4 | 5 | 0.173 | 0.169 | 0.182 | 1.53 | 1.46 | 530 | - |  |
| ballista | compute | 8* | 5 | 0.166 | 0.160 | 0.186 | 1.60 | 1.53 | 867 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.286 | 0.274 | 0.338 | 1.00 | 0.89 | 362 | - |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.202 | 0.198 | 0.209 | 1.42 | 1.26 | 474 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.174 | 0.165 | 0.179 | 1.64 | 1.46 | 654 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.165 | 0.162 | 0.185 | 1.74 | 1.54 | 985 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.294 | 0.283 | 0.299 | 1.00 | 0.86 | 262 | - |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.210 | 0.197 | 0.222 | 1.40 | 1.21 | 360 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.185 | 0.173 | 0.197 | 1.59 | 1.37 | 553 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.188 | 0.181 | 0.233 | 1.57 | 1.35 | 907 | - |  |
| sail | compute | 1 | 5 | 0.224 | 0.218 | 0.227 | 1.00 | 1.13 | 620 | - |  |
| sail | compute | 2 | 5 | 0.160 | 0.148 | 0.163 | 1.40 | 1.58 | 622 | - |  |
| sail | compute | 4 | 5 | 0.148 | 0.147 | 0.163 | 1.51 | 1.71 | 631 | - |  |
| sail | compute | 8* | 5 | 0.153 | 0.150 | 0.168 | 1.46 | 1.66 | 659 | - |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.504 | 0.499 | 0.510 | 1.00 | 0.50 | 643 | - |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.396 | 0.390 | 0.398 | 1.27 | 0.64 | 723 | - |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.341 | 0.337 | 0.360 | 1.48 | 0.74 | 703 | - |  |
| sail_stream_py | deliver to Python | 8* | 5 | 0.347 | 0.336 | 0.371 | 1.45 | 0.73 | 827 | - |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.258 | 0.252 | 0.269 | 1.00 | 0.99 | 555 | - |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.182 | 0.180 | 0.205 | 1.41 | 1.39 | 642 | - |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.174 | 0.165 | 0.175 | 1.48 | 1.46 | 646 | - |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.170 | 0.161 | 0.184 | 1.52 | 1.50 | 691 | - |  |

## nearest 2-1

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.227 | 0.224 | 0.229 | 1.00 | 1.00 | 297 | - |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.159 | 0.155 | 0.166 | 1.42 | 1.42 | 308 | - |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.129 | 0.125 | 0.133 | 1.76 | 1.76 | 332 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.126 | 0.123 | 0.131 | 1.80 | 1.80 | 367 | - |  |
| ballista | compute | 1 | 5 | 0.208 | 0.201 | 0.217 | 1.00 | 1.09 | 219 | - |  |
| ballista | compute | 2 | 5 | 0.143 | 0.133 | 0.157 | 1.45 | 1.59 | 293 | - |  |
| ballista | compute | 4 | 5 | 0.130 | 0.112 | 0.135 | 1.60 | 1.75 | 436 | - |  |
| ballista | compute | 8* | 5 | 0.122 | 0.116 | 0.131 | 1.71 | 1.87 | 699 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.246 | 0.243 | 0.251 | 1.00 | 0.92 | 325 | - |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.162 | 0.161 | 0.176 | 1.52 | 1.40 | 406 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.144 | 0.135 | 0.147 | 1.71 | 1.58 | 558 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.134 | 0.131 | 0.137 | 1.84 | 1.69 | 837 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.257 | 0.250 | 0.259 | 1.00 | 0.88 | 227 | - |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.178 | 0.168 | 0.184 | 1.44 | 1.28 | 305 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.143 | 0.136 | 0.146 | 1.79 | 1.59 | 448 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.140 | 0.136 | 0.144 | 1.84 | 1.62 | 727 | - |  |
| sail | compute | 1 | 5 | 0.187 | 0.182 | 0.190 | 1.00 | 1.21 | 529 | - |  |
| sail | compute | 2 | 5 | 0.129 | 0.122 | 0.137 | 1.45 | 1.76 | 567 | - |  |
| sail | compute | 4 | 5 | 0.092 | 0.086 | 0.101 | 2.02 | 2.45 | 658 | - |  |
| sail | compute | 8* | 5 | 0.093 | 0.092 | 0.096 | 2.00 | 2.43 | 679 | - |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.729 | 0.723 | 0.732 | 1.00 | 0.31 | 626 | 521 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.554 | 0.550 | 0.568 | 1.31 | 0.41 | 693 | - |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.523 | 0.504 | 0.552 | 1.39 | 0.43 | 796 | - |  |
| sail_stream_py | deliver to Python | 8* | 5 | 0.516 | 0.510 | 0.521 | 1.41 | 0.44 | 854 | - |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.233 | 0.226 | 0.236 | 1.00 | 0.97 | 521 | - |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.155 | 0.151 | 0.165 | 1.51 | 1.47 | 591 | - |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.122 | 0.121 | 0.132 | 1.91 | 1.86 | 674 | - |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.122 | 0.119 | 0.131 | 1.91 | 1.86 | 715 | - |  |

## nearest 3-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 1.069 | 1.064 | 1.077 | 1.00 | 1.00 | 461 | 450 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.715 | 0.680 | 0.800 | 1.50 | 1.50 | 471 | 455 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.527 | 0.525 | 0.534 | 2.03 | 2.03 | 515 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.489 | 0.483 | 0.496 | 2.19 | 2.19 | 593 | - |  |
| ballista | compute | 1 | 5 | 1.043 | 1.032 | 1.059 | 1.00 | 1.02 | 378 | - |  |
| ballista | compute | 2 | 5 | 0.692 | 0.690 | 0.727 | 1.51 | 1.54 | 528 | - |  |
| ballista | compute | 4 | 5 | 0.535 | 0.524 | 0.554 | 1.95 | 2.00 | 869 | - |  |
| ballista | compute | 8* | 5 | 0.515 | 0.509 | 0.526 | 2.03 | 2.08 | 1444 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 1.192 | 1.173 | 1.252 | 1.00 | 0.90 | 511 | 451 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.774 | 0.767 | 0.809 | 1.54 | 1.38 | 656 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.588 | 0.586 | 0.590 | 2.03 | 1.82 | 941 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.576 | 0.566 | 0.579 | 2.07 | 1.86 | 1540 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 1.246 | 1.221 | 1.272 | 1.00 | 0.86 | 350 | 308 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.783 | 0.769 | 0.798 | 1.59 | 1.37 | 557 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.601 | 0.582 | 0.611 | 2.07 | 1.78 | 895 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.590 | 0.576 | 0.625 | 2.11 | 1.81 | 1502 | - |  |
| sail | compute | 1 | 5 | 0.933 | 0.928 | 0.936 | 1.00 | 1.15 | 652 | 583 |  |
| sail | compute | 2 | 5 | 0.598 | 0.566 | 0.603 | 1.56 | 1.79 | 820 | 684 |  |
| sail | compute | 4 | 5 | 0.425 | 0.409 | 0.427 | 2.20 | 2.51 | 832 | - |  |
| sail | compute | 8* | 5 | 0.409 | 0.388 | 0.426 | 2.28 | 2.61 | 1034 | - |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 3.342 | 3.308 | 3.344 | 1.00 | 0.32 | 825 | 734 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 2.286 | 2.265 | 2.366 | 1.46 | 0.47 | 885 | 794 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 2.093 | 2.052 | 2.098 | 1.60 | 0.51 | 1051 | 959 |  |
| sail_stream_py | deliver to Python | 8* | 5 | 2.090 | 2.048 | 2.135 | 1.60 | 0.51 | 1344 | 1178 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 1.128 | 1.101 | 1.136 | 1.00 | 0.95 | 738 | 669 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.757 | 0.747 | 0.785 | 1.49 | 1.41 | 749 | 679 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.530 | 0.518 | 0.586 | 2.13 | 2.02 | 925 | 715 |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.495 | 0.478 | 0.507 | 2.28 | 2.16 | 1120 | - |  |

## nearest 7-3

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 1.136 | 1.122 | 1.175 | 1.00 | 1.00 | 537 | 523 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.819 | 0.794 | 0.832 | 1.39 | 1.39 | 552 | 540 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.634 | 0.617 | 0.662 | 1.79 | 1.79 | 619 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.537 | 0.525 | 0.569 | 2.11 | 2.11 | 716 | - |  |
| ballista | compute | 1 | 5 | 1.145 | 1.106 | 1.193 | 1.00 | 0.99 | 480 | - |  |
| ballista | compute | 2 | 5 | 0.852 | 0.828 | 0.885 | 1.34 | 1.33 | 679 | - |  |
| ballista | compute | 4 | 5 | 0.802 | 0.776 | 0.864 | 1.43 | 1.42 | 1057 | - |  |
| ballista | compute | 8* | 5 | 0.748 | 0.705 | 0.845 | 1.53 | 1.52 | 1867 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 1.270 | 1.241 | 1.288 | 1.00 | 0.89 | 540 | 476 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.909 | 0.882 | 0.923 | 1.40 | 1.25 | 785 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.783 | 0.758 | 0.829 | 1.62 | 1.45 | 1203 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.771 | 0.756 | 0.795 | 1.65 | 1.47 | 1884 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 1.302 | 1.263 | 1.316 | 1.00 | 0.87 | 473 | 423 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.930 | 0.896 | 1.013 | 1.40 | 1.22 | 708 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.815 | 0.735 | 0.863 | 1.60 | 1.39 | 1092 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.800 | 0.769 | 0.844 | 1.63 | 1.42 | 1865 | - |  |
| sail | compute | 1 | 5 | 0.965 | 0.946 | 0.976 | 1.00 | 1.18 | 771 | 702 |  |
| sail | compute | 2 | 5 | 0.690 | 0.672 | 0.699 | 1.40 | 1.65 | 887 | 818 |  |
| sail | compute | 4 | 5 | 0.559 | 0.557 | 0.569 | 1.73 | 2.03 | 1173 | - |  |
| sail | compute | 8* | 5 | 0.515 | 0.492 | 0.523 | 1.87 | 2.21 | 1144 | - |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 2.352 | 2.318 | 2.374 | 1.00 | 0.48 | 919 | 831 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 1.684 | 1.669 | 1.708 | 1.40 | 0.67 | 1050 | 954 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 1.511 | 1.459 | 1.534 | 1.56 | 0.75 | 1205 | 1107 |  |
| sail_stream_py | deliver to Python | 8* | 5 | 1.447 | 1.439 | 1.511 | 1.63 | 0.79 | 1432 | 1307 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 1.115 | 1.103 | 1.120 | 1.00 | 1.02 | 870 | 801 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.834 | 0.807 | 0.847 | 1.34 | 1.36 | 940 | 872 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.651 | 0.631 | 0.666 | 1.71 | 1.75 | 1229 | 1123 |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.584 | 0.579 | 0.590 | 1.91 | 1.95 | 1254 | 1114 |  |

## nearest 7-8

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 4.330 | 4.311 | 4.631 | 1.00 | 1.00 | 1439 | 1426 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 3.290 | 3.091 | 3.619 | 1.32 | 1.32 | 1387 | 1306 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 2.886 | 2.729 | 3.273 | 1.50 | 1.50 | 1536 | 1463 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 2.571 | 2.407 | 2.863 | 1.68 | 1.68 | 1894 | 1836 |  |
| ballista | compute | 1 | 5 | 5.513 | 5.413 | 6.067 | 1.00 | 0.79 | 1409 | 1366 |  |
| ballista | compute | 2 | 5 | 4.792 | 4.434 | 5.362 | 1.15 | 0.90 | 2195 | 1431 |  |
| ballista | compute | 4 | 5 | 4.484 | 4.053 | 5.122 | 1.23 | 0.97 | 3680 | 1944 |  |
| ballista | compute | 8* | 5 | 4.261 | 4.050 | 4.994 | 1.29 | 1.02 | 5853 | 1595 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 5.591 | 5.527 | 5.711 | 1.00 | 0.77 | 1468 | 1404 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 4.562 | 4.294 | 5.234 | 1.23 | 0.95 | 2426 | 1836 |  |
| ballista_flight_py | deliver to Python | 4 | 4 | 4.593 | 4.059 | 4.978 | 1.22 | 0.94 | 3737 | 1923 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 4.272 | 4.085 | 4.688 | 1.31 | 1.01 | 5939 | 1795 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 5.559 | 5.477 | 5.769 | 1.00 | 0.78 | 1377 | 1319 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 4.823 | 4.348 | 5.037 | 1.15 | 0.90 | 2383 | 1619 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 4.640 | 4.299 | 5.220 | 1.20 | 0.93 | 3810 | 2023 |  |
| ballista_flight_rs | deliver to Rust | 8* | 4 | 4.368 | 4.309 | 4.554 | 1.27 | 0.99 | 6117 | 2038 |  |
| sail | compute | 1 | 5 | 4.330 | 4.144 | 4.476 | 1.00 | 1.00 | 1990 | 1921 |  |
| sail | compute | 2 | 5 | 3.298 | 3.231 | 3.370 | 1.31 | 1.31 | 2017 | 1920 |  |
| sail | compute | 4 | 5 | 2.998 | 2.942 | 3.148 | 1.44 | 1.44 | 2318 | 2248 |  |
| sail | compute | 8* | 2 | 2.867 | 2.811 | 2.923 | 1.51 | 1.51 | 2562 | 2076 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 5.548 | 5.452 | 5.687 | 1.00 | 0.78 | 2014 | 1923 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 4.020 | 3.915 | 4.103 | 1.38 | 1.08 | 1884 | 1795 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 3.228 | 3.098 | 3.430 | 1.72 | 1.34 | 2390 | 2295 |  |
| sail_stream_py | deliver to Python | 8* | 5 | 3.473 | 3.353 | 3.579 | 1.60 | 1.25 | 2839 | 2317 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 4.206 | 4.109 | 4.543 | 1.00 | 1.03 | 1806 | 1696 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 3.358 | 3.316 | 3.456 | 1.25 | 1.29 | 1977 | 1909 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 2.920 | 2.804 | 3.107 | 1.44 | 1.48 | 2322 | 2070 |  |
| sail_flight_py | deliver to Python | 8* | 5 | 2.904 | 2.646 | 3.086 | 1.45 | 1.49 | 2919 | 2655 |  |

## nearest 8-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 7.923 | 7.885 | 8.021 | 1.00 | 1.00 | 649 | 619 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 4.261 | 4.233 | 4.307 | 1.86 | 1.86 | 673 | 610 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 2.448 | 2.361 | 2.513 | 3.24 | 3.24 | 746 | 694 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 1.725 | 1.693 | 1.988 | 4.59 | 4.59 | 878 | 814 |  |
| ballista | compute | 1 | 5 | 7.909 | 7.786 | 8.082 | 1.00 | 1.00 | 413 | 373 |  |
| ballista | compute | 2 | 5 | 4.274 | 4.178 | 4.333 | 1.85 | 1.85 | 607 | 449 |  |
| ballista | compute | 4 | 5 | 2.437 | 2.423 | 2.478 | 3.25 | 3.25 | 944 | 557 |  |
| ballista | compute | 8* | 5 | 1.718 | 1.700 | 1.726 | 4.60 | 4.61 | 1470 | 619 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 8.884 | 8.767 | 8.959 | 1.00 | 0.89 | 511 | 456 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 4.746 | 4.691 | 4.820 | 1.87 | 1.67 | 692 | 520 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 2.915 | 2.823 | 3.110 | 3.05 | 2.72 | 1091 | 681 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 2.067 | 2.033 | 2.106 | 4.30 | 3.83 | 1630 | 716 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 8.985 | 8.950 | 9.016 | 1.00 | 0.88 | 378 | 335 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 4.899 | 4.873 | 4.920 | 1.83 | 1.62 | 602 | 444 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 2.889 | 2.878 | 3.230 | 3.11 | 2.74 | 922 | 524 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 2.098 | 2.057 | 2.123 | 4.28 | 3.78 | 1506 | 662 |  |
| sail | compute | 1 | 5 | 7.738 | 7.676 | 7.755 | 1.00 | 1.02 | 657 | 589 |  |
| sail | compute | 2 | 5 | 4.053 | 4.020 | 4.062 | 1.91 | 1.95 | 774 | 705 |  |
| sail | compute | 4 | 5 | 2.347 | 2.317 | 2.367 | 3.30 | 3.38 | 935 | 867 |  |
| sail | compute | 8* | 5 | 1.568 | 1.519 | 1.589 | 4.94 | 5.05 | 1086 | 1018 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 18.946 | 18.726 | 19.112 | 1.00 | 0.42 | 807 | 719 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 10.693 | 10.575 | 10.722 | 1.77 | 0.74 | 988 | 901 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 8.511 | 8.413 | 8.667 | 2.23 | 0.93 | 1325 | 1236 |  |
| sail_stream_py | deliver to Python | 8* | 5 | 8.015 | 7.897 | 8.124 | 2.36 | 0.99 | 1721 | 1633 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 8.963 | 8.926 | 9.040 | 1.00 | 0.88 | 703 | 634 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 4.813 | 4.703 | 4.894 | 1.86 | 1.65 | 847 | 778 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 2.948 | 2.905 | 3.001 | 3.04 | 2.69 | 884 | 815 |  |
| sail_flight_py | deliver to Python | 8* | 5 | 2.148 | 2.081 | 2.293 | 4.17 | 3.69 | 1186 | 1117 |  |

## overlap 1-2

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.150 | 0.149 | 0.153 | 1.00 | 1.00 | 307 | - |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.127 | 0.116 | 0.129 | 1.18 | 1.18 | 315 | - |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.108 | 0.107 | 0.140 | 1.39 | 1.39 | 329 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.112 | 0.110 | 0.115 | 1.34 | 1.34 | 357 | - |  |
| ballista | compute | 1 | 5 | 0.140 | 0.139 | 0.142 | 1.00 | 1.07 | 222 | - |  |
| ballista | compute | 2 | 5 | 0.106 | 0.102 | 0.115 | 1.32 | 1.42 | 297 | - |  |
| ballista | compute | 4 | 5 | 0.095 | 0.091 | 0.100 | 1.47 | 1.58 | 438 | - |  |
| ballista | compute | 8* | 5 | 0.094 | 0.092 | 0.103 | 1.49 | 1.60 | 684 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.153 | 0.151 | 0.158 | 1.00 | 0.98 | 327 | - |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.115 | 0.113 | 0.115 | 1.34 | 1.31 | 404 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.097 | 0.094 | 0.098 | 1.58 | 1.55 | 545 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.095 | 0.094 | 0.095 | 1.62 | 1.59 | 800 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.157 | 0.153 | 0.159 | 1.00 | 0.96 | 224 | - |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.117 | 0.105 | 0.121 | 1.34 | 1.28 | 305 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.106 | 0.102 | 0.116 | 1.49 | 1.42 | 440 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.102 | 0.093 | 0.105 | 1.54 | 1.47 | 703 | - |  |
| sail | compute | 1 | 5 | 0.135 | 0.128 | 0.138 | 1.00 | 1.11 | 587 | - |  |
| sail | compute | 2 | 5 | 0.094 | 0.091 | 0.101 | 1.44 | 1.60 | 608 | - |  |
| sail | compute | 4 | 5 | 0.085 | 0.084 | 0.086 | 1.59 | 1.76 | 686 | - |  |
| sail | compute | 8* | 5 | 0.088 | 0.082 | 0.091 | 1.54 | 1.71 | 744 | - |  |
| sail_right | compute | 1 | 5 | 0.129 | 0.120 | 0.133 | 1.00 | 1.17 | 593 | - |  |
| sail_right | compute | 2 | 5 | 0.098 | 0.094 | 0.103 | 1.32 | 1.53 | 603 | - |  |
| sail_right | compute | 4 | 5 | 0.094 | 0.088 | 0.100 | 1.36 | 1.59 | 623 | - |  |
| sail_right | compute | 8* | 5 | 0.093 | 0.088 | 0.110 | 1.39 | 1.62 | 660 | - |  |
| sail_stream_py | deliver to Python | 1 | 5 | 0.197 | 0.196 | 0.208 | 1.00 | 0.76 | 582 | - |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.153 | 0.147 | 0.159 | 1.29 | 0.98 | 626 | - |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.134 | 0.129 | 0.143 | 1.47 | 1.12 | 734 | - |  |
| sail_stream_py | deliver to Python | 8* | 5 | 0.127 | 0.127 | 0.143 | 1.55 | 1.18 | 797 | - |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.146 | 0.144 | 0.154 | 1.00 | 1.03 | 562 | - |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.109 | 0.103 | 0.114 | 1.34 | 1.38 | 609 | - |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.094 | 0.091 | 0.099 | 1.55 | 1.59 | 712 | - |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.093 | 0.087 | 0.111 | 1.57 | 1.61 | 768 | - |  |

## overlap 2-1

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.146 | 0.143 | 0.148 | 1.00 | 1.00 | 295 | - |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.112 | 0.107 | 0.123 | 1.30 | 1.30 | 302 | - |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.099 | 0.094 | 0.121 | 1.48 | 1.48 | 318 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.097 | 0.091 | 0.101 | 1.50 | 1.50 | 343 | - |  |
| ballista | compute | 1 | 5 | 0.139 | 0.137 | 0.142 | 1.00 | 1.04 | 224 | - |  |
| ballista | compute | 2 | 5 | 0.110 | 0.108 | 0.114 | 1.27 | 1.32 | 297 | - |  |
| ballista | compute | 4 | 5 | 0.095 | 0.091 | 0.100 | 1.47 | 1.53 | 438 | - |  |
| ballista | compute | 8* | 5 | 0.100 | 0.093 | 0.108 | 1.40 | 1.46 | 684 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.152 | 0.151 | 0.155 | 1.00 | 0.96 | 330 | - |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.112 | 0.110 | 0.116 | 1.36 | 1.30 | 405 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.095 | 0.092 | 0.097 | 1.61 | 1.54 | 535 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.094 | 0.093 | 0.095 | 1.61 | 1.54 | 795 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.155 | 0.154 | 0.157 | 1.00 | 0.94 | 225 | - |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.119 | 0.114 | 0.134 | 1.30 | 1.22 | 301 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.100 | 0.093 | 0.107 | 1.55 | 1.46 | 441 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.098 | 0.091 | 0.110 | 1.57 | 1.48 | 705 | - |  |
| sail | compute | 1 | 5 | 0.137 | 0.129 | 0.155 | 1.00 | 1.06 | 585 | - |  |
| sail | compute | 2 | 5 | 0.092 | 0.091 | 0.108 | 1.49 | 1.58 | 596 | - |  |
| sail | compute | 4 | 5 | 0.084 | 0.081 | 0.087 | 1.64 | 1.74 | 706 | - |  |
| sail | compute | 8* | 5 | 0.083 | 0.082 | 0.089 | 1.65 | 1.75 | 741 | - |  |
| sail_right | compute | 1 | 5 | 0.124 | 0.116 | 0.126 | 1.00 | 1.17 | 528 | - |  |
| sail_right | compute | 2 | 5 | 0.087 | 0.080 | 0.091 | 1.43 | 1.68 | 606 | - |  |
| sail_right | compute | 4 | 5 | 0.073 | 0.065 | 0.096 | 1.69 | 1.98 | 655 | - |  |
| sail_right | compute | 8* | 5 | 0.065 | 0.063 | 0.072 | 1.93 | 2.26 | 688 | - |  |
| sail_stream_py | deliver to Python | 1 | 5 | 0.201 | 0.190 | 0.206 | 1.00 | 0.72 | 613 | - |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.155 | 0.148 | 0.158 | 1.30 | 0.94 | 663 | - |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.124 | 0.122 | 0.135 | 1.62 | 1.17 | 713 | - |  |
| sail_stream_py | deliver to Python | 8* | 5 | 0.131 | 0.124 | 0.132 | 1.53 | 1.11 | 786 | - |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.150 | 0.140 | 0.157 | 1.00 | 0.97 | 616 | - |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.115 | 0.101 | 0.118 | 1.30 | 1.27 | 630 | - |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.094 | 0.091 | 0.099 | 1.58 | 1.54 | 679 | - |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.090 | 0.086 | 0.098 | 1.67 | 1.62 | 749 | - |  |

## overlap 3-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.797 | 0.784 | 0.804 | 1.00 | 1.00 | 422 | 405 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.522 | 0.498 | 0.554 | 1.53 | 1.53 | 436 | - |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.438 | 0.417 | 0.453 | 1.82 | 1.82 | 449 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.396 | 0.389 | 0.417 | 2.01 | 2.01 | 496 | - |  |
| ballista | compute | 1 | 5 | 0.755 | 0.744 | 0.761 | 1.00 | 1.05 | 349 | - |  |
| ballista | compute | 2 | 5 | 0.496 | 0.491 | 0.525 | 1.52 | 1.61 | 493 | - |  |
| ballista | compute | 4 | 5 | 0.412 | 0.404 | 0.419 | 1.83 | 1.93 | 733 | - |  |
| ballista | compute | 8* | 5 | 0.392 | 0.384 | 0.397 | 1.92 | 2.03 | 1174 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 1.010 | 1.002 | 1.014 | 1.00 | 0.79 | 459 | 337 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.679 | 0.673 | 0.715 | 1.49 | 1.17 | 584 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.554 | 0.551 | 0.564 | 1.82 | 1.44 | 864 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.566 | 0.563 | 0.580 | 1.78 | 1.41 | 1374 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 1.011 | 0.997 | 1.039 | 1.00 | 0.79 | 368 | - |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.691 | 0.682 | 0.707 | 1.46 | 1.15 | 511 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.601 | 0.584 | 0.634 | 1.68 | 1.33 | 760 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.599 | 0.596 | 0.694 | 1.69 | 1.33 | 1204 | - |  |
| sail | compute | 1 | 5 | 0.724 | 0.719 | 0.731 | 1.00 | 1.10 | 771 | 681 |  |
| sail | compute | 2 | 5 | 0.453 | 0.448 | 0.467 | 1.60 | 1.76 | 803 | - |  |
| sail | compute | 4 | 5 | 0.332 | 0.316 | 0.345 | 2.18 | 2.40 | 822 | - |  |
| sail | compute | 8* | 5 | 0.327 | 0.304 | 0.330 | 2.21 | 2.43 | 1076 | - |  |
| sail_right | compute | 1 | 5 | 0.717 | 0.712 | 0.723 | 1.00 | 1.11 | 703 | 633 |  |
| sail_right | compute | 2 | 5 | 0.451 | 0.449 | 0.451 | 1.59 | 1.77 | 749 | - |  |
| sail_right | compute | 4 | 5 | 0.324 | 0.316 | 0.341 | 2.21 | 2.46 | 849 | - |  |
| sail_right | compute | 8* | 5 | 0.304 | 0.288 | 0.306 | 2.36 | 2.62 | 1030 | - |  |
| sail_stream_py | deliver to Python | 1 | 5 | 2.735 | 2.708 | 2.764 | 1.00 | 0.29 | 840 | 745 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 1.776 | 1.771 | 1.797 | 1.54 | 0.45 | 890 | 792 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 1.639 | 1.593 | 1.650 | 1.67 | 0.49 | 1094 | 996 |  |
| sail_stream_py | deliver to Python | 8* | 5 | 1.667 | 1.639 | 1.682 | 1.64 | 0.48 | 1210 | 1100 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.924 | 0.919 | 0.938 | 1.00 | 0.86 | 760 | 668 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.633 | 0.625 | 0.640 | 1.46 | 1.26 | 797 | 690 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.492 | 0.486 | 0.503 | 1.88 | 1.62 | 1023 | - |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.506 | 0.504 | 0.518 | 1.83 | 1.57 | 1150 | - |  |

## overlap 7-3

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.916 | 0.906 | 0.920 | 1.00 | 1.00 | 467 | 440 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.655 | 0.641 | 0.668 | 1.40 | 1.40 | 497 | - |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.513 | 0.472 | 0.519 | 1.79 | 1.79 | 522 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.476 | 0.463 | 0.547 | 1.93 | 1.93 | 601 | - |  |
| ballista | compute | 1 | 5 | 0.740 | 0.736 | 0.747 | 1.00 | 1.24 | 351 | - |  |
| ballista | compute | 2 | 5 | 0.511 | 0.499 | 0.513 | 1.45 | 1.79 | 484 | - |  |
| ballista | compute | 4 | 5 | 0.416 | 0.380 | 0.432 | 1.78 | 2.20 | 733 | - |  |
| ballista | compute | 8* | 5 | 0.396 | 0.388 | 0.422 | 1.87 | 2.31 | 1139 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.997 | 0.984 | 1.045 | 1.00 | 0.92 | 463 | 340 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.674 | 0.662 | 0.808 | 1.48 | 1.36 | 616 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.564 | 0.549 | 0.587 | 1.77 | 1.62 | 856 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.577 | 0.559 | 0.593 | 1.73 | 1.59 | 1326 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 1.032 | 1.008 | 1.049 | 1.00 | 0.89 | 363 | - |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.707 | 0.685 | 0.713 | 1.46 | 1.30 | 506 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.592 | 0.580 | 0.637 | 1.75 | 1.55 | 745 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.615 | 0.603 | 0.622 | 1.68 | 1.49 | 1216 | - |  |
| sail | compute | 1 | 5 | 0.735 | 0.729 | 0.749 | 1.00 | 1.25 | 805 | 714 |  |
| sail | compute | 2 | 5 | 0.460 | 0.454 | 0.470 | 1.60 | 1.99 | 779 | - |  |
| sail | compute | 4 | 5 | 0.335 | 0.325 | 0.353 | 2.20 | 2.74 | 892 | - |  |
| sail | compute | 8* | 5 | 0.323 | 0.297 | 0.348 | 2.28 | 2.84 | 1063 | - |  |
| sail_right | compute | 1 | 5 | 0.864 | 0.854 | 0.875 | 1.00 | 1.06 | 897 | 828 |  |
| sail_right | compute | 2 | 5 | 0.586 | 0.576 | 0.600 | 1.47 | 1.56 | 950 | 765 |  |
| sail_right | compute | 4 | 5 | 0.438 | 0.392 | 0.454 | 1.97 | 2.09 | 924 | - |  |
| sail_right | compute | 8* | 5 | 0.406 | 0.384 | 0.421 | 2.13 | 2.26 | 1203 | - |  |
| sail_stream_py | deliver to Python | 1 | 5 | 2.734 | 2.721 | 2.751 | 1.00 | 0.34 | 866 | 765 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 1.804 | 1.775 | 1.851 | 1.52 | 0.51 | 857 | 760 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 1.636 | 1.602 | 1.661 | 1.67 | 0.56 | 1038 | 944 |  |
| sail_stream_py | deliver to Python | 8* | 5 | 1.668 | 1.612 | 1.679 | 1.64 | 0.55 | 1285 | 1170 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.926 | 0.921 | 0.934 | 1.00 | 0.99 | 754 | 661 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.638 | 0.627 | 0.645 | 1.45 | 1.43 | 787 | 674 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.476 | 0.474 | 0.489 | 1.95 | 1.93 | 919 | - |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.515 | 0.489 | 0.518 | 1.80 | 1.78 | 1144 | - |  |

## overlap 7-8

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 15.047 | 14.775 | 15.341 | 1.00 | 1.00 | 1176 | 1147 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 11.240 | 11.188 | 11.367 | 1.34 | 1.34 | 1850 | 1733 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 10.443 | 10.226 | 10.525 | 1.44 | 1.44 | 2487 | 2299 |  |
| polars_bio | compute, in-process Python | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: memory trial of index_once: swapped out 7.3·10^2 MB and hit the memory guard at P = 8 on 5 GB |
| ballista | compute | 1 | 5 | 10.998 | 10.951 | 11.050 | 1.00 | 1.37 | 376 | 303 |  |
| ballista | compute | 2 | 5 | 7.190 | 7.032 | 7.529 | 1.53 | 2.09 | 574 | 400 |  |
| ballista | compute | 4 | 5 | 5.555 | 5.482 | 6.135 | 1.98 | 2.71 | 935 | 597 |  |
| ballista | compute | 8* | 5 | 5.869 | 5.864 | 5.985 | 1.87 | 2.56 | 1550 | 815 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 28.284 | 28.204 | 28.312 | 1.00 | 0.53 | 528 | 453 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 20.108 | 20.046 | 20.295 | 1.41 | 0.75 | 787 | 608 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 18.632 | 18.557 | 19.092 | 1.52 | 0.81 | 1166 | 781 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 19.180 | 19.137 | 19.351 | 1.47 | 0.78 | 2252 | 1436 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 28.803 | 28.660 | 28.929 | 1.00 | 0.52 | 421 | 374 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 22.496 | 22.187 | 22.648 | 1.28 | 0.67 | 657 | 514 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 20.820 | 20.806 | 21.042 | 1.38 | 0.72 | 1120 | 757 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 21.535 | 21.452 | 21.579 | 1.34 | 0.70 | 1869 | 1090 |  |
| sail | compute | 1 | 5 | 15.280 | 15.228 | 15.297 | 1.00 | 0.98 | 812 | 722 |  |
| sail | compute | 2 | 5 | 11.032 | 8.526 | 11.052 | 1.39 | 1.36 | 769 | 676 |  |
| sail | compute | 4 | 5 | 7.052 | 6.220 | 7.892 | 2.17 | 2.13 | 1016 | 920 |  |
| sail | compute | 8* | 5 | 6.599 | 6.560 | 6.751 | 2.32 | 2.28 | 1487 | 1395 |  |
| sail_right | compute | 1 | 5 | 21.258 | 21.191 | 21.463 | 1.00 | 0.71 | 1322 | 1247 |  |
| sail_right | compute | 2 | 5 | 13.874 | 13.515 | 14.351 | 1.53 | 1.08 | 2373 | 2281 |  |
| sail_right | compute | 4 | 3 | 11.787 | 11.548 | 12.333 | 1.80 | 1.28 | 3478 | 3356 |  |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: memory trial: 8 tasks probing an index of ex-rna (about 257 result rows per probe row) add 3.2 GB to the server in the checksum warm-up at P = 8 on 5 GB, as ballista_right in index_once |
| sail_stream_py | deliver to Python | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB, the same growth at P = 1 (memory trial) |
| sail_stream_py | deliver to Python | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB, the same growth at P = 1 (memory trial) |
| sail_stream_py | deliver to Python | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB, the same growth at P = 1 (memory trial) |
| sail_stream_py | deliver to Python | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB, the same growth at P = 1 (memory trial) |
| sail_flight_py | deliver to Python | 1 | 5 | 31.804 | 31.411 | 31.835 | 1.00 | 0.47 | 733 | 632 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 21.858 | 21.453 | 22.619 | 1.45 | 0.69 | 894 | 785 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 17.331 | 17.168 | 17.801 | 1.84 | 0.87 | 1244 | 1142 |  |
| sail_flight_py | deliver to Python | 8* | 5 | 18.346 | 18.049 | 18.831 | 1.73 | 0.82 | 1983 | 1857 |  |

## overlap 8-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 11.427 | 11.325 | 11.462 | 1.00 | 1.00 | 625 | 586 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 8.132 | 7.999 | 8.764 | 1.41 | 1.41 | 708 | 657 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 6.658 | 6.551 | 7.024 | 1.72 | 1.72 | 853 | 779 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 7.224 | 7.131 | 7.454 | 1.58 | 1.58 | 1086 | 982 |  |
| ballista | compute | 1 | 5 | 11.129 | 10.995 | 11.296 | 1.00 | 1.03 | 373 | 305 |  |
| ballista | compute | 2 | 5 | 7.028 | 6.932 | 7.183 | 1.58 | 1.63 | 572 | 403 |  |
| ballista | compute | 4 | 5 | 5.602 | 5.542 | 5.785 | 1.99 | 2.04 | 911 | 542 |  |
| ballista | compute | 8* | 5 | 5.928 | 5.908 | 6.041 | 1.88 | 1.93 | 1564 | 810 |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 26.892 | 26.827 | 26.984 | 1.00 | 0.42 | 532 | 472 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 21.146 | 20.643 | 21.218 | 1.27 | 0.54 | 765 | 598 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 18.550 | 18.340 | 18.692 | 1.45 | 0.62 | 1219 | 824 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 19.172 | 19.131 | 19.277 | 1.40 | 0.60 | 2211 | 1368 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 29.033 | 28.162 | 29.249 | 1.00 | 0.39 | 421 | 370 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 21.977 | 21.887 | 22.788 | 1.32 | 0.52 | 661 | 516 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 20.877 | 20.867 | 20.923 | 1.39 | 0.55 | 1105 | 722 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 21.577 | 21.556 | 21.604 | 1.35 | 0.53 | 1864 | 1065 |  |
| sail | compute | 1 | 5 | 15.231 | 15.202 | 15.296 | 1.00 | 0.75 | 754 | 663 |  |
| sail | compute | 2 | 5 | 10.912 | 8.809 | 11.084 | 1.40 | 1.05 | 770 | 677 |  |
| sail | compute | 4 | 5 | 6.970 | 6.317 | 7.196 | 2.19 | 1.64 | 1016 | 921 |  |
| sail | compute | 8* | 5 | 6.627 | 6.482 | 6.714 | 2.30 | 1.72 | 1478 | 1385 |  |
| sail_right | compute | 1 | 5 | 15.372 | 15.349 | 15.534 | 1.00 | 0.74 | 664 | 595 |  |
| sail_right | compute | 2 | 5 | 10.884 | 8.777 | 11.077 | 1.41 | 1.05 | 809 | 740 |  |
| sail_right | compute | 4 | 5 | 7.291 | 7.009 | 7.968 | 2.11 | 1.57 | 1037 | 966 |  |
| sail_right | compute | 8* | 5 | 6.540 | 6.397 | 6.632 | 2.35 | 1.75 | 1477 | 1406 |  |
| sail_stream_py | deliver to Python | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB (memory trial) |
| sail_stream_py | deliver to Python | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB (memory trial) |
| sail_stream_py | deliver to Python | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB (memory trial) |
| sail_stream_py | deliver to Python | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: Sail buffers the output of map functions without backpressure from the Spark Connect client: the server holds the rows not yet delivered (307 M rows, ~10 GB; delivery ~2.5 M rows/s); memory guard at P = 8 on 5 GB (memory trial) |
| sail_flight_py | deliver to Python | 1 | 5 | 31.755 | 31.505 | 34.479 | 1.00 | 0.36 | 767 | 663 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 21.976 | 21.647 | 22.286 | 1.45 | 0.52 | 843 | 737 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 17.550 | 17.354 | 17.688 | 1.81 | 0.65 | 1207 | 1085 |  |
| sail_flight_py | deliver to Python | 8* | 5 | 18.050 | 17.956 | 18.324 | 1.76 | 0.63 | 1908 | 1773 |  |

## subtract 1-2

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.078 | 0.076 | 0.080 | 1.00 | 1.00 | 278 | - |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.075 | 0.074 | 0.087 | 1.05 | 1.05 | 295 | - |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.068 | 0.065 | 0.116 | 1.15 | 1.15 | 307 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.079 | 0.076 | 0.081 | 0.99 | 0.99 | 354 | - |  |
| ballista | compute | 1 | 5 | 0.085 | 0.084 | 0.087 | 1.00 | 0.92 | 193 | - |  |
| ballista | compute | 2 | 5 | 0.078 | 0.074 | 0.080 | 1.09 | 1.01 | 255 | - |  |
| ballista | compute | 4 | 5 | 0.072 | 0.068 | 0.076 | 1.18 | 1.09 | 368 | - |  |
| ballista | compute | 8* | 5 | 0.079 | 0.076 | 0.090 | 1.07 | 0.99 | 582 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.101 | 0.099 | 0.102 | 1.00 | 0.78 | 300 | - |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.082 | 0.078 | 0.083 | 1.24 | 0.96 | 359 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.076 | 0.075 | 0.077 | 1.33 | 1.03 | 476 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.080 | 0.079 | 0.082 | 1.26 | 0.98 | 692 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.101 | 0.098 | 0.102 | 1.00 | 0.78 | 199 | - |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.084 | 0.080 | 0.087 | 1.20 | 0.94 | 259 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.081 | 0.078 | 0.085 | 1.24 | 0.97 | 374 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.082 | 0.079 | 0.096 | 1.23 | 0.96 | 590 | - |  |
| sail | compute | 1 | 5 | 0.082 | 0.077 | 0.084 | 1.00 | 0.95 | 541 | - |  |
| sail | compute | 2 | 5 | 0.071 | 0.068 | 0.076 | 1.17 | 1.11 | 558 | - |  |
| sail | compute | 4 | 5 | 0.066 | 0.064 | 0.071 | 1.26 | 1.20 | 567 | - |  |
| sail | compute | 8* | 5 | 0.071 | 0.064 | 0.075 | 1.15 | 1.10 | 624 | - |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.256 | 0.247 | 0.265 | 1.00 | 0.31 | 618 | - |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.230 | 0.215 | 0.236 | 1.11 | 0.34 | 639 | - |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.212 | 0.205 | 0.223 | 1.21 | 0.37 | 655 | - |  |
| sail_stream_py | deliver to Python | 8* | 5 | 0.215 | 0.212 | 0.224 | 1.19 | 0.37 | 726 | - |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.095 | 0.091 | 0.100 | 1.00 | 0.82 | 566 | - |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.080 | 0.076 | 0.083 | 1.19 | 0.98 | 588 | - |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.075 | 0.072 | 0.082 | 1.27 | 1.05 | 599 | - |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.075 | 0.072 | 0.086 | 1.28 | 1.05 | 636 | - |  |

## subtract 2-1

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.086 | 0.079 | 0.088 | 1.00 | 1.00 | 282 | - |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.083 | 0.080 | 0.084 | 1.04 | 1.04 | 304 | - |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.077 | 0.072 | 0.127 | 1.12 | 1.12 | 323 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.086 | 0.081 | 0.116 | 1.00 | 1.00 | 364 | - |  |
| ballista | compute | 1 | 5 | 0.094 | 0.091 | 0.095 | 1.00 | 0.91 | 192 | - |  |
| ballista | compute | 2 | 5 | 0.075 | 0.074 | 0.079 | 1.24 | 1.13 | 249 | - |  |
| ballista | compute | 4 | 5 | 0.071 | 0.065 | 0.072 | 1.31 | 1.20 | 360 | - |  |
| ballista | compute | 8* | 5 | 0.073 | 0.069 | 0.074 | 1.28 | 1.17 | 569 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.111 | 0.110 | 0.113 | 1.00 | 0.77 | 300 | - |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.083 | 0.081 | 0.084 | 1.34 | 1.03 | 353 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.073 | 0.071 | 0.077 | 1.53 | 1.18 | 474 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.080 | 0.077 | 0.120 | 1.39 | 1.07 | 692 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.110 | 0.109 | 0.112 | 1.00 | 0.78 | 199 | - |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.087 | 0.081 | 0.087 | 1.27 | 0.99 | 251 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.074 | 0.072 | 0.079 | 1.48 | 1.15 | 365 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.077 | 0.076 | 0.082 | 1.43 | 1.11 | 583 | - |  |
| sail | compute | 1 | 5 | 0.084 | 0.082 | 0.087 | 1.00 | 1.02 | 496 | - |  |
| sail | compute | 2 | 5 | 0.063 | 0.062 | 0.069 | 1.34 | 1.36 | 554 | - |  |
| sail | compute | 4 | 5 | 0.055 | 0.053 | 0.059 | 1.54 | 1.57 | 599 | - |  |
| sail | compute | 8* | 5 | 0.055 | 0.053 | 0.060 | 1.52 | 1.55 | 664 | - |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.388 | 0.382 | 0.396 | 1.00 | 0.22 | 572 | - |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.308 | 0.294 | 0.343 | 1.26 | 0.28 | 638 | - |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.300 | 0.289 | 0.301 | 1.29 | 0.29 | 714 | - |  |
| sail_stream_py | deliver to Python | 8* | 5 | 0.298 | 0.294 | 0.303 | 1.30 | 0.29 | 803 | - |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.105 | 0.099 | 0.110 | 1.00 | 0.81 | 519 | - |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.078 | 0.074 | 0.082 | 1.35 | 1.10 | 578 | - |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.076 | 0.063 | 0.078 | 1.38 | 1.12 | 657 | - |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.082 | 0.076 | 0.083 | 1.28 | 1.04 | 686 | - |  |

## subtract 3-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.353 | 0.346 | 0.358 | 1.00 | 1.00 | 405 | - |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.264 | 0.259 | 0.266 | 1.34 | 1.34 | 431 | - |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.220 | 0.209 | 0.225 | 1.61 | 1.61 | 469 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.229 | 0.222 | 0.247 | 1.54 | 1.54 | 521 | - |  |
| ballista | compute | 1 | 5 | 0.320 | 0.317 | 0.322 | 1.00 | 1.10 | 225 | - |  |
| ballista | compute | 2 | 5 | 0.217 | 0.209 | 0.241 | 1.48 | 1.63 | 305 | - |  |
| ballista | compute | 4 | 5 | 0.179 | 0.165 | 0.185 | 1.79 | 1.97 | 430 | - |  |
| ballista | compute | 8* | 5 | 0.188 | 0.176 | 0.220 | 1.70 | 1.88 | 655 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.434 | 0.428 | 0.440 | 1.00 | 0.81 | 332 | - |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.290 | 0.281 | 0.311 | 1.49 | 1.22 | 393 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.238 | 0.230 | 0.241 | 1.83 | 1.49 | 550 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.252 | 0.247 | 0.253 | 1.72 | 1.40 | 830 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.432 | 0.430 | 0.441 | 1.00 | 0.82 | 231 | - |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.292 | 0.288 | 0.305 | 1.48 | 1.21 | 304 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.244 | 0.243 | 0.250 | 1.77 | 1.44 | 429 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.290 | 0.268 | 0.306 | 1.49 | 1.22 | 682 | - |  |
| sail | compute | 1 | 5 | 0.330 | 0.322 | 0.331 | 1.00 | 1.07 | 563 | - |  |
| sail | compute | 2 | 5 | 0.221 | 0.212 | 0.234 | 1.49 | 1.60 | 615 | - |  |
| sail | compute | 4 | 5 | 0.174 | 0.157 | 0.181 | 1.90 | 2.03 | 716 | - |  |
| sail | compute | 8* | 5 | 0.174 | 0.160 | 0.182 | 1.90 | 2.03 | 923 | - |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 1.929 | 1.913 | 1.931 | 1.00 | 0.18 | 670 | 579 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 1.388 | 1.361 | 1.402 | 1.39 | 0.25 | 756 | 666 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 1.287 | 1.285 | 1.334 | 1.50 | 0.27 | 902 | 767 |  |
| sail_stream_py | deliver to Python | 8* | 5 | 1.333 | 1.306 | 1.338 | 1.45 | 0.26 | 1118 | 996 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.420 | 0.412 | 0.432 | 1.00 | 0.84 | 641 | - |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.292 | 0.289 | 0.310 | 1.44 | 1.21 | 654 | - |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.242 | 0.237 | 0.254 | 1.73 | 1.46 | 781 | - |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.251 | 0.230 | 0.259 | 1.67 | 1.40 | 1020 | - |  |

## subtract 5-1

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 6.183 | 5.935 | 6.449 | 1.00 | 1.00 | 1846 | 1662 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 4.998 | 4.920 | 5.083 | 1.24 | 1.24 | 1899 | 1831 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 4.270 | 4.160 | 4.960 | 1.45 | 1.45 | 2008 | 1882 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 4.150 | 3.922 | 4.751 | 1.49 | 1.49 | 2385 | 2153 |  |
| ballista | compute | 1 | 5 | 3.924 | 3.921 | 3.948 | 1.00 | 1.58 | 246 | 206 |  |
| ballista | compute | 2 | 5 | 2.058 | 2.038 | 2.076 | 1.91 | 3.00 | 352 | 265 |  |
| ballista | compute | 4 | 5 | 1.117 | 1.110 | 1.137 | 3.51 | 5.54 | 569 | - |  |
| ballista | compute | 8* | 5 | 1.037 | 0.946 | 1.056 | 3.78 | 5.96 | 974 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 5.466 | 5.408 | 5.486 | 1.00 | 1.13 | 354 | 302 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 3.147 | 3.061 | 3.218 | 1.74 | 1.96 | 465 | 364 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 2.080 | 2.058 | 2.239 | 2.63 | 2.97 | 690 | 489 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 2.189 | 2.162 | 2.228 | 2.50 | 2.82 | 1325 | 881 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 5.407 | 5.365 | 5.436 | 1.00 | 1.14 | 260 | 221 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 3.087 | 2.991 | 3.158 | 1.75 | 2.00 | 365 | 278 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 2.098 | 2.085 | 2.492 | 2.58 | 2.95 | 591 | 411 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 2.188 | 2.169 | 2.216 | 2.47 | 2.83 | 1029 | 664 |  |
| sail | compute | 1 | 5 | 4.202 | 4.179 | 4.216 | 1.00 | 1.47 | 596 | 527 |  |
| sail | compute | 2 | 5 | 2.264 | 2.209 | 2.296 | 1.86 | 2.73 | 696 | 628 |  |
| sail | compute | 4 | 5 | 1.269 | 1.236 | 1.284 | 3.31 | 4.87 | 933 | 864 |  |
| sail | compute | 8* | 5 | 0.966 | 0.949 | 0.994 | 4.35 | 6.40 | 1251 | 1183 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 31.359 | 31.233 | 31.499 | 1.00 | 0.20 | 1712 | 1615 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 19.991 | 19.814 | 20.073 | 1.57 | 0.31 | 1914 | 1823 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 18.539 | 18.465 | 18.592 | 1.69 | 0.33 | 2255 | 2167 |  |
| sail_stream_py | deliver to Python | 8* | 5 | 18.612 | 18.529 | 18.808 | 1.68 | 0.33 | 2663 | 2573 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 5.670 | 5.647 | 5.746 | 1.00 | 1.09 | 612 | 543 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 3.325 | 3.303 | 3.443 | 1.71 | 1.86 | 713 | 644 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 2.134 | 2.112 | 2.184 | 2.66 | 2.90 | 965 | 891 |  |
| sail_flight_py | deliver to Python | 8* | 5 | 2.119 | 2.102 | 2.134 | 2.68 | 2.92 | 1412 | 1311 |  |

## subtract 7-3

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 0.796 | 0.790 | 0.805 | 1.00 | 1.00 | 374 | 337 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 0.523 | 0.507 | 0.530 | 1.52 | 1.52 | 405 | - |  |
| polars_bio | compute, in-process Python | 4 | 5 | 0.425 | 0.413 | 0.464 | 1.87 | 1.87 | 447 | - |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.338 | 0.333 | 0.381 | 2.35 | 2.35 | 477 | - |  |
| ballista | compute | 1 | 5 | 0.230 | 0.229 | 0.234 | 1.00 | 3.46 | 251 | - |  |
| ballista | compute | 2 | 5 | 0.195 | 0.183 | 0.222 | 1.18 | 4.08 | 354 | - |  |
| ballista | compute | 4 | 5 | 0.183 | 0.166 | 0.201 | 1.26 | 4.35 | 448 | - |  |
| ballista | compute | 8* | 5 | 0.198 | 0.178 | 0.215 | 1.16 | 4.02 | 690 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.244 | 0.242 | 0.250 | 1.00 | 3.26 | 356 | - |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.202 | 0.198 | 0.215 | 1.21 | 3.93 | 448 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.192 | 0.181 | 0.215 | 1.27 | 4.14 | 601 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.196 | 0.193 | 0.206 | 1.25 | 4.06 | 787 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.245 | 0.243 | 0.248 | 1.00 | 3.25 | 255 | - |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.203 | 0.190 | 0.229 | 1.20 | 3.92 | 339 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.211 | 0.203 | 0.217 | 1.16 | 3.77 | 504 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.207 | 0.195 | 0.217 | 1.18 | 3.85 | 670 | - |  |
| sail | compute | 1 | 5 | 0.243 | 0.239 | 0.251 | 1.00 | 3.28 | 643 | - |  |
| sail | compute | 2 | 5 | 0.204 | 0.194 | 0.215 | 1.19 | 3.91 | 706 | - |  |
| sail | compute | 4 | 5 | 0.183 | 0.169 | 0.187 | 1.33 | 4.35 | 765 | - |  |
| sail | compute | 8* | 5 | 0.194 | 0.171 | 0.196 | 1.25 | 4.10 | 926 | - |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 0.468 | 0.459 | 0.482 | 1.00 | 1.70 | 707 | - |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.370 | 0.361 | 0.373 | 1.27 | 2.15 | 784 | - |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.348 | 0.345 | 0.366 | 1.35 | 2.29 | 828 | - |  |
| sail_stream_py | deliver to Python | 8* | 5 | 0.353 | 0.343 | 0.379 | 1.33 | 2.25 | 1048 | - |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.265 | 0.263 | 0.272 | 1.00 | 3.01 | 695 | - |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.217 | 0.214 | 0.228 | 1.22 | 3.67 | 700 | - |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.198 | 0.180 | 0.216 | 1.34 | 4.02 | 752 | - |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.203 | 0.199 | 0.210 | 1.31 | 3.93 | 931 | - |  |

## subtract 7-8

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 1.905 | 1.902 | 1.908 | 1.00 | 1.00 | 584 | 558 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 1.251 | 1.247 | 1.274 | 1.52 | 1.52 | 615 | 585 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 1.028 | 1.022 | 1.048 | 1.85 | 1.85 | 652 | 622 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.903 | 0.878 | 1.009 | 2.11 | 2.11 | 737 | 670 |  |
| ballista | compute | 1 | 5 | 0.700 | 0.693 | 0.739 | 1.00 | 2.72 | 555 | - |  |
| ballista | compute | 2 | 5 | 0.641 | 0.635 | 0.789 | 1.09 | 2.97 | 824 | - |  |
| ballista | compute | 4 | 5 | 0.749 | 0.660 | 0.925 | 0.93 | 2.54 | 1106 | - |  |
| ballista | compute | 8* | 5 | 0.794 | 0.697 | 0.839 | 0.88 | 2.40 | 1395 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 0.703 | 0.684 | 0.725 | 1.00 | 2.71 | 645 | - |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 0.640 | 0.625 | 0.741 | 1.10 | 2.98 | 905 | - |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 0.699 | 0.678 | 0.796 | 1.01 | 2.72 | 1153 | - |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 0.764 | 0.741 | 0.886 | 0.92 | 2.49 | 1481 | - |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 0.707 | 0.700 | 0.731 | 1.00 | 2.69 | 511 | - |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 0.669 | 0.620 | 0.769 | 1.06 | 2.85 | 792 | - |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 0.769 | 0.691 | 0.789 | 0.92 | 2.48 | 1295 | - |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 0.769 | 0.731 | 0.786 | 0.92 | 2.48 | 1336 | - |  |
| sail | compute | 1 | 5 | 0.798 | 0.792 | 0.850 | 1.00 | 2.39 | 1124 | 1030 |  |
| sail | compute | 2 | 5 | 0.768 | 0.734 | 0.810 | 1.04 | 2.48 | 1228 | 1132 |  |
| sail | compute | 4 | 5 | 0.770 | 0.694 | 0.831 | 1.04 | 2.47 | 1307 | 1200 |  |
| sail | compute | 8* | 5 | 0.777 | 0.767 | 0.898 | 1.03 | 2.45 | 1668 | 1565 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 1.023 | 1.018 | 1.048 | 1.00 | 1.86 | 1218 | 1094 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 0.941 | 0.918 | 0.951 | 1.09 | 2.02 | 1219 | 1101 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 0.869 | 0.820 | 0.935 | 1.18 | 2.19 | 1393 | 1264 |  |
| sail_stream_py | deliver to Python | 8* | 5 | 0.921 | 0.880 | 0.953 | 1.11 | 2.07 | 1697 | 1557 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 0.826 | 0.820 | 0.837 | 1.00 | 2.31 | 1180 | 1079 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 0.806 | 0.795 | 0.828 | 1.03 | 2.36 | 1313 | 1229 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 0.789 | 0.766 | 0.816 | 1.05 | 2.41 | 1522 | 1372 |  |
| sail_flight_py | deliver to Python | 8* | 5 | 0.758 | 0.688 | 0.796 | 1.09 | 2.51 | 1597 | 1464 |  |

## subtract 8-7

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | peak RSS sum [MiB] | peak PSS sum [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 5 | 2.008 | 1.995 | 2.048 | 1.00 | 1.00 | 762 | 738 |  |
| polars_bio | compute, in-process Python | 2 | 5 | 1.305 | 1.270 | 1.311 | 1.54 | 1.54 | 834 | 788 |  |
| polars_bio | compute, in-process Python | 4 | 5 | 1.004 | 0.975 | 1.048 | 2.00 | 2.00 | 897 | 812 |  |
| polars_bio | compute, in-process Python | 8* | 5 | 0.971 | 0.954 | 1.084 | 2.07 | 2.07 | 1017 | 913 |  |
| ballista | compute | 1 | 5 | 2.155 | 2.147 | 2.167 | 1.00 | 0.93 | 230 | 187 |  |
| ballista | compute | 2 | 5 | 1.230 | 1.142 | 1.239 | 1.75 | 1.63 | 290 | 203 |  |
| ballista | compute | 4 | 5 | 0.821 | 0.781 | 0.890 | 2.63 | 2.45 | 475 | - |  |
| ballista | compute | 8* | 5 | 0.763 | 0.754 | 0.784 | 2.82 | 2.63 | 713 | - |  |
| ballista_flight_py | deliver to Python | 1 | 5 | 3.612 | 3.584 | 3.651 | 1.00 | 0.56 | 341 | 284 |  |
| ballista_flight_py | deliver to Python | 2 | 5 | 2.265 | 2.242 | 2.358 | 1.60 | 0.89 | 441 | 339 |  |
| ballista_flight_py | deliver to Python | 4 | 5 | 1.811 | 1.801 | 1.998 | 1.99 | 1.11 | 613 | 420 |  |
| ballista_flight_py | deliver to Python | 8* | 5 | 1.882 | 1.865 | 1.893 | 1.92 | 1.07 | 1005 | 584 |  |
| ballista_flight_rs | deliver to Rust | 1 | 5 | 3.690 | 3.658 | 3.757 | 1.00 | 0.54 | 250 | 207 |  |
| ballista_flight_rs | deliver to Rust | 2 | 5 | 2.417 | 2.383 | 2.546 | 1.53 | 0.83 | 353 | 263 |  |
| ballista_flight_rs | deliver to Rust | 4 | 5 | 1.978 | 1.972 | 1.991 | 1.87 | 1.02 | 515 | 335 |  |
| ballista_flight_rs | deliver to Rust | 8* | 5 | 2.065 | 2.034 | 2.071 | 1.79 | 0.97 | 857 | 474 |  |
| sail | compute | 1 | 5 | 1.912 | 1.863 | 1.915 | 1.00 | 1.05 | 606 | 531 |  |
| sail | compute | 2 | 5 | 1.105 | 1.086 | 1.314 | 1.73 | 1.82 | 637 | 561 |  |
| sail | compute | 4 | 5 | 0.695 | 0.670 | 0.731 | 2.75 | 2.89 | 731 | 661 |  |
| sail | compute | 8* | 5 | 0.613 | 0.612 | 0.659 | 3.12 | 3.28 | 978 | 907 |  |
| sail_right | compute | 1 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 2 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 4 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_right | compute | 8 | 0 | - | - | - | - | - | - | - | skipped by configuration: sail_right differs from sail only for overlap |
| sail_stream_py | deliver to Python | 1 | 5 | 19.047 | 18.906 | 19.185 | 1.00 | 0.11 | 1623 | 1530 |  |
| sail_stream_py | deliver to Python | 2 | 5 | 12.967 | 12.874 | 13.049 | 1.47 | 0.15 | 2547 | 2456 |  |
| sail_stream_py | deliver to Python | 4 | 5 | 12.275 | 12.237 | 12.337 | 1.55 | 0.16 | 2475 | 2386 |  |
| sail_stream_py | deliver to Python | 8* | 5 | 12.385 | 12.276 | 12.503 | 1.54 | 0.16 | 3036 | 2944 |  |
| sail_flight_py | deliver to Python | 1 | 5 | 3.514 | 3.506 | 3.605 | 1.00 | 0.57 | 632 | 560 |  |
| sail_flight_py | deliver to Python | 2 | 5 | 2.173 | 2.170 | 2.194 | 1.62 | 0.92 | 694 | 616 |  |
| sail_flight_py | deliver to Python | 4 | 5 | 1.676 | 1.658 | 1.707 | 2.10 | 1.20 | 835 | 751 |  |
| sail_flight_py | deliver to Python | 8* | 5 | 1.719 | 1.709 | 1.767 | 2.04 | 1.17 | 1179 | 1076 |  |
