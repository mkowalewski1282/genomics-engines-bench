# Series summary

Times are medians of valid measured runs (`t_total_s`, seconds). A trailing `*` in the P column marks a point whose CPUs include SMT siblings (hollow marker in the plots). polars-bio at P = 1 is the single-threaded reference point.

## coverage 1-2

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 0.110 | 0.100 | 0.112 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.087 | 0.080 | 0.090 | 1.25 | 1.25 |  |
| polars_bio | 4 | 5 | 0.083 | 0.074 | 0.087 | 1.32 | 1.32 |  |
| polars_bio | 8* | 5 | 0.087 | 0.081 | 0.105 | 1.26 | 1.26 |  |
| ballista | 1 | 5 | 0.093 | 0.092 | 0.098 | 1.00 | 1.18 |  |
| ballista | 2 | 5 | 0.078 | 0.072 | 0.080 | 1.19 | 1.41 |  |
| ballista | 4 | 5 | 0.071 | 0.070 | 0.074 | 1.31 | 1.55 |  |
| ballista | 8* | 5 | 0.073 | 0.072 | 0.127 | 1.27 | 1.50 |  |
| ballista_local | 1 | 5 | 0.089 | 0.089 | 0.090 | 1.00 | 1.23 |  |
| ballista_local | 2 | 5 | 0.069 | 0.068 | 0.140 | 1.30 | 1.60 |  |
| ballista_local | 4 | 5 | 0.076 | 0.072 | 0.123 | 1.17 | 1.45 |  |
| ballista_local | 8* | 0 | - | - | - | - | - | validation run invalid: swap: pswpin +116 |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## coverage 2-1

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 0.131 | 0.119 | 0.134 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.088 | 0.084 | 0.097 | 1.49 | 1.49 |  |
| polars_bio | 4 | 5 | 0.078 | 0.074 | 0.100 | 1.68 | 1.68 |  |
| polars_bio | 8* | 5 | 0.078 | 0.066 | 0.088 | 1.68 | 1.68 |  |
| ballista | 1 | 5 | 0.113 | 0.112 | 0.118 | 1.00 | 1.17 |  |
| ballista | 2 | 5 | 0.084 | 0.076 | 0.087 | 1.34 | 1.57 |  |
| ballista | 4 | 5 | 0.084 | 0.067 | 0.089 | 1.35 | 1.57 |  |
| ballista | 8* | 5 | 0.068 | 0.066 | 0.091 | 1.66 | 1.93 |  |
| ballista_local | 1 | 5 | 0.110 | 0.108 | 0.111 | 1.00 | 1.20 |  |
| ballista_local | 2 | 5 | 0.074 | 0.072 | 0.074 | 1.49 | 1.78 |  |
| ballista_local | 4 | 5 | 0.065 | 0.063 | 0.078 | 1.69 | 2.02 |  |
| ballista_local | 8* | 5 | 0.081 | 0.080 | 0.124 | 1.36 | 1.63 |  |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## coverage 3-7

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 0.443 | 0.434 | 0.452 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.289 | 0.283 | 0.292 | 1.53 | 1.53 |  |
| polars_bio | 4 | 5 | 0.240 | 0.234 | 0.250 | 1.84 | 1.84 |  |
| polars_bio | 8* | 5 | 0.211 | 0.198 | 0.218 | 2.09 | 2.09 |  |
| ballista | 1 | 5 | 0.361 | 0.359 | 0.368 | 1.00 | 1.23 |  |
| ballista | 2 | 5 | 0.234 | 0.226 | 0.301 | 1.54 | 1.89 |  |
| ballista | 4 | 5 | 0.175 | 0.165 | 0.187 | 2.07 | 2.53 |  |
| ballista | 8* | 5 | 0.163 | 0.155 | 0.215 | 2.21 | 2.71 |  |
| ballista_local | 1 | 5 | 0.358 | 0.352 | 0.358 | 1.00 | 1.24 |  |
| ballista_local | 2 | 5 | 0.230 | 0.229 | 0.277 | 1.56 | 1.93 |  |
| ballista_local | 4 | 5 | 0.202 | 0.191 | 0.235 | 1.77 | 2.19 |  |
| ballista_local | 8* | 3 | 0.272 | 0.265 | 0.305 | 1.32 | 1.63 |  |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## coverage 7-3

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 0.314 | 0.312 | 0.329 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.252 | 0.214 | 0.260 | 1.25 | 1.25 |  |
| polars_bio | 4 | 5 | 0.204 | 0.199 | 0.216 | 1.54 | 1.54 |  |
| polars_bio | 8* | 5 | 0.204 | 0.192 | 0.209 | 1.54 | 1.54 |  |
| ballista | 1 | 5 | 0.257 | 0.251 | 0.258 | 1.00 | 1.22 |  |
| ballista | 2 | 5 | 0.190 | 0.187 | 0.200 | 1.35 | 1.65 |  |
| ballista | 4 | 5 | 0.163 | 0.162 | 0.172 | 1.58 | 1.93 |  |
| ballista | 8* | 5 | 0.171 | 0.163 | 0.218 | 1.50 | 1.83 |  |
| ballista_local | 1 | 5 | 0.252 | 0.248 | 0.259 | 1.00 | 1.25 |  |
| ballista_local | 2 | 5 | 0.198 | 0.197 | 0.200 | 1.27 | 1.59 |  |
| ballista_local | 4 | 5 | 0.247 | 0.212 | 0.251 | 1.02 | 1.27 |  |
| ballista_local | 8* | 3 | 0.365 | 0.364 | 0.386 | 0.69 | 0.86 |  |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## coverage 7-8

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 0.839 | 0.824 | 0.845 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.700 | 0.670 | 0.760 | 1.20 | 1.20 |  |
| polars_bio | 4 | 5 | 0.664 | 0.645 | 0.690 | 1.26 | 1.26 |  |
| polars_bio | 8* | 5 | 0.685 | 0.669 | 0.693 | 1.22 | 1.22 |  |
| ballista | 1 | 5 | 0.629 | 0.618 | 0.637 | 1.00 | 1.33 |  |
| ballista | 2 | 5 | 0.568 | 0.565 | 0.590 | 1.11 | 1.48 |  |
| ballista | 4 | 5 | 0.601 | 0.590 | 0.649 | 1.05 | 1.40 |  |
| ballista | 8* | 5 | 0.621 | 0.569 | 0.660 | 1.01 | 1.35 |  |
| ballista_local | 1 | 5 | 0.630 | 0.620 | 0.675 | 1.00 | 1.33 |  |
| ballista_local | 2 | 5 | 0.628 | 0.625 | 0.632 | 1.00 | 1.34 |  |
| ballista_local | 4 | 5 | 0.958 | 0.953 | 1.044 | 0.66 | 0.88 |  |
| ballista_local | 8 | 0 | - | - | - | - | - | skipped by configuration: memory trial: swapped out up to 1.1·10^2 MB at P = 8 on 5 GB (8 executors each building the coverage index of ex-rna) |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## coverage 8-7

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 2.288 | 2.263 | 2.302 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 1.230 | 1.221 | 1.257 | 1.86 | 1.86 |  |
| polars_bio | 4 | 5 | 0.722 | 0.709 | 0.743 | 3.17 | 3.17 |  |
| polars_bio | 8* | 5 | 0.596 | 0.535 | 0.610 | 3.84 | 3.84 |  |
| ballista | 1 | 5 | 1.897 | 1.886 | 1.976 | 1.00 | 1.21 |  |
| ballista | 2 | 5 | 0.995 | 0.989 | 1.018 | 1.91 | 2.30 |  |
| ballista | 4 | 5 | 0.570 | 0.558 | 0.689 | 3.33 | 4.01 |  |
| ballista | 8* | 5 | 0.445 | 0.424 | 0.488 | 4.27 | 5.15 |  |
| ballista_local | 1 | 5 | 1.883 | 1.859 | 1.906 | 1.00 | 1.22 |  |
| ballista_local | 2 | 5 | 1.018 | 0.992 | 1.122 | 1.85 | 2.25 |  |
| ballista_local | 4 | 5 | 0.701 | 0.682 | 0.705 | 2.68 | 3.26 |  |
| ballista_local | 8* | 0 | - | - | - | - | - | validation run invalid: swap: pswpout +3427; swap: pswpin +12594 |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## merge 1

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 0.045 | 0.035 | 0.051 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.040 | 0.035 | 0.045 | 1.13 | 1.13 |  |
| polars_bio | 4 | 5 | 0.038 | 0.036 | 0.039 | 1.19 | 1.19 |  |
| polars_bio | 8* | 5 | 0.047 | 0.037 | 0.051 | 0.96 | 0.96 |  |
| ballista | 1 | 5 | 0.070 | 0.069 | 0.111 | 1.00 | 0.64 |  |
| ballista | 2 | 5 | 0.064 | 0.063 | 0.070 | 1.10 | 0.70 |  |
| ballista | 4 | 5 | 0.067 | 0.064 | 0.073 | 1.06 | 0.68 |  |
| ballista | 8* | 5 | 0.072 | 0.070 | 0.131 | 0.98 | 0.63 |  |
| ballista_local | 1 | 5 | 0.071 | 0.069 | 0.071 | 1.00 | 0.64 |  |
| ballista_local | 2 | 5 | 0.064 | 0.064 | 0.065 | 1.10 | 0.71 |  |
| ballista_local | 4 | 5 | 0.070 | 0.067 | 0.086 | 1.02 | 0.65 |  |
| ballista_local | 8* | 4 | 0.071 | 0.070 | 0.072 | 1.00 | 0.64 |  |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## merge 2

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 0.057 | 0.048 | 0.064 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.051 | 0.044 | 0.053 | 1.12 | 1.12 |  |
| polars_bio | 4 | 5 | 0.050 | 0.044 | 0.061 | 1.14 | 1.14 |  |
| polars_bio | 8* | 5 | 0.054 | 0.051 | 0.055 | 1.06 | 1.06 |  |
| ballista | 1 | 5 | 0.098 | 0.096 | 0.098 | 1.00 | 0.58 |  |
| ballista | 2 | 5 | 0.086 | 0.084 | 0.087 | 1.14 | 0.66 |  |
| ballista | 4 | 5 | 0.094 | 0.092 | 0.127 | 1.04 | 0.61 |  |
| ballista | 8* | 5 | 0.156 | 0.121 | 0.174 | 0.63 | 0.36 |  |
| ballista_local | 1 | 5 | 0.099 | 0.098 | 0.101 | 1.00 | 0.58 |  |
| ballista_local | 2 | 5 | 0.086 | 0.085 | 0.087 | 1.14 | 0.66 |  |
| ballista_local | 4 | 5 | 0.094 | 0.093 | 0.096 | 1.05 | 0.61 |  |
| ballista_local | 8* | 3 | 0.120 | 0.118 | 0.127 | 0.82 | 0.47 |  |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## merge 3

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 0.173 | 0.169 | 0.175 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.132 | 0.116 | 0.152 | 1.31 | 1.31 |  |
| polars_bio | 4 | 5 | 0.125 | 0.108 | 0.147 | 1.39 | 1.39 |  |
| polars_bio | 8* | 5 | 0.122 | 0.122 | 0.136 | 1.41 | 1.41 |  |
| ballista | 1 | 5 | 0.152 | 0.150 | 0.152 | 1.00 | 1.14 |  |
| ballista | 2 | 5 | 0.098 | 0.096 | 0.136 | 1.55 | 1.76 |  |
| ballista | 4 | 5 | 0.083 | 0.081 | 0.127 | 1.84 | 2.09 |  |
| ballista | 8* | 5 | 0.096 | 0.095 | 0.104 | 1.58 | 1.80 |  |
| ballista_local | 1 | 5 | 0.151 | 0.150 | 0.163 | 1.00 | 1.14 |  |
| ballista_local | 2 | 5 | 0.100 | 0.096 | 0.125 | 1.51 | 1.73 |  |
| ballista_local | 4 | 5 | 0.093 | 0.083 | 0.094 | 1.62 | 1.85 |  |
| ballista_local | 8* | 1 | 0.091 | 0.091 | 0.091 | 1.66 | 1.90 |  |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## merge 5

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 4.378 | 4.051 | 4.493 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 3.543 | 3.455 | 4.142 | 1.24 | 1.24 |  |
| polars_bio | 4 | 5 | 3.101 | 2.898 | 3.225 | 1.41 | 1.41 |  |
| polars_bio | 8* | 5 | 3.210 | 2.925 | 3.368 | 1.36 | 1.36 |  |
| ballista | 1 | 5 | 4.381 | 4.332 | 4.493 | 1.00 | 1.00 |  |
| ballista | 2 | 5 | 2.584 | 2.502 | 2.860 | 1.70 | 1.69 |  |
| ballista | 4 | 5 | 1.901 | 1.861 | 1.952 | 2.30 | 2.30 |  |
| ballista | 8* | 5 | 1.955 | 1.891 | 1.997 | 2.24 | 2.24 |  |
| ballista_local | 1 | 5 | 4.121 | 4.050 | 4.153 | 1.00 | 1.06 |  |
| ballista_local | 2 | 5 | 2.369 | 2.352 | 2.436 | 1.74 | 1.85 |  |
| ballista_local | 4 | 0 | - | - | - | - | - | skipped: memory guard: MemAvailable 289 MiB < 300 MiB; swap: pswpout +5778; swap: pswpin +12 |
| ballista_local | 8* | 2 | 1.908 | 1.892 | 1.924 | 2.16 | 2.29 |  |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## merge 7

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 0.122 | 0.118 | 0.129 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.100 | 0.092 | 0.108 | 1.22 | 1.22 |  |
| polars_bio | 4 | 5 | 0.085 | 0.084 | 0.090 | 1.43 | 1.43 |  |
| polars_bio | 8* | 5 | 0.085 | 0.084 | 0.099 | 1.43 | 1.43 |  |
| ballista | 1 | 5 | 0.174 | 0.173 | 0.180 | 1.00 | 0.70 |  |
| ballista | 2 | 5 | 0.140 | 0.139 | 0.142 | 1.25 | 0.87 |  |
| ballista | 4 | 5 | 0.167 | 0.164 | 0.171 | 1.04 | 0.73 |  |
| ballista | 8* | 5 | 0.239 | 0.236 | 0.274 | 0.73 | 0.51 |  |
| ballista_local | 1 | 5 | 0.174 | 0.172 | 0.177 | 1.00 | 0.70 |  |
| ballista_local | 2 | 5 | 0.139 | 0.138 | 0.145 | 1.24 | 0.87 |  |
| ballista_local | 4 | 4 | 0.166 | 0.165 | 0.168 | 1.05 | 0.73 |  |
| ballista_local | 8* | 3 | 0.240 | 0.236 | 0.260 | 0.72 | 0.51 |  |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## merge 8

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 0.761 | 0.749 | 0.792 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.558 | 0.540 | 0.579 | 1.36 | 1.36 |  |
| polars_bio | 4 | 5 | 0.496 | 0.477 | 0.509 | 1.54 | 1.54 |  |
| polars_bio | 8* | 5 | 0.506 | 0.467 | 0.544 | 1.50 | 1.50 |  |
| ballista | 1 | 5 | 0.596 | 0.587 | 0.601 | 1.00 | 1.28 |  |
| ballista | 2 | 5 | 0.336 | 0.333 | 0.339 | 1.77 | 2.26 |  |
| ballista | 4 | 5 | 0.235 | 0.233 | 0.275 | 2.54 | 3.24 |  |
| ballista | 8* | 5 | 0.256 | 0.246 | 0.260 | 2.33 | 2.98 |  |
| ballista_local | 1 | 5 | 0.597 | 0.591 | 0.604 | 1.00 | 1.28 |  |
| ballista_local | 2 | 5 | 0.338 | 0.335 | 0.354 | 1.77 | 2.25 |  |
| ballista_local | 4 | 5 | 0.237 | 0.234 | 0.295 | 2.52 | 3.21 |  |
| ballista_local | 8* | 3 | 0.247 | 0.247 | 0.279 | 2.41 | 3.07 |  |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## nearest 1-2

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 0.257 | 0.240 | 0.262 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.183 | 0.180 | 0.226 | 1.40 | 1.40 |  |
| polars_bio | 4 | 5 | 0.156 | 0.152 | 0.159 | 1.65 | 1.65 |  |
| polars_bio | 8* | 5 | 0.159 | 0.135 | 0.174 | 1.62 | 1.62 |  |
| ballista | 1 | 5 | 0.247 | 0.241 | 0.282 | 1.00 | 1.04 |  |
| ballista | 2 | 5 | 0.179 | 0.169 | 0.180 | 1.38 | 1.43 |  |
| ballista | 4 | 5 | 0.151 | 0.142 | 0.177 | 1.64 | 1.71 |  |
| ballista | 8* | 5 | 0.151 | 0.140 | 0.183 | 1.64 | 1.70 |  |
| ballista_local | 1 | 5 | 0.221 | 0.221 | 0.225 | 1.00 | 1.16 |  |
| ballista_local | 2 | 5 | 0.149 | 0.149 | 0.150 | 1.48 | 1.72 |  |
| ballista_local | 4 | 5 | 0.152 | 0.151 | 0.158 | 1.46 | 1.69 |  |
| ballista_local | 8* | 2 | 0.223 | 0.221 | 0.225 | 0.99 | 1.15 |  |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## nearest 2-1

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 0.231 | 0.216 | 0.238 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.145 | 0.144 | 0.161 | 1.59 | 1.59 |  |
| polars_bio | 4 | 5 | 0.130 | 0.122 | 0.133 | 1.78 | 1.78 |  |
| polars_bio | 8* | 5 | 0.121 | 0.111 | 0.129 | 1.91 | 1.91 |  |
| ballista | 1 | 5 | 0.207 | 0.204 | 0.263 | 1.00 | 1.12 |  |
| ballista | 2 | 5 | 0.132 | 0.129 | 0.138 | 1.57 | 1.76 |  |
| ballista | 4 | 5 | 0.115 | 0.104 | 0.123 | 1.79 | 2.00 |  |
| ballista | 8* | 5 | 0.123 | 0.103 | 0.143 | 1.68 | 1.88 |  |
| ballista_local | 1 | 5 | 0.189 | 0.188 | 0.191 | 1.00 | 1.23 |  |
| ballista_local | 2 | 5 | 0.118 | 0.117 | 0.118 | 1.60 | 1.96 |  |
| ballista_local | 4 | 5 | 0.113 | 0.111 | 0.175 | 1.67 | 2.05 |  |
| ballista_local | 8* | 4 | 0.144 | 0.144 | 0.152 | 1.31 | 1.60 |  |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## nearest 3-7

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 1.057 | 1.047 | 1.086 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.665 | 0.637 | 0.710 | 1.59 | 1.59 |  |
| polars_bio | 4 | 5 | 0.550 | 0.550 | 0.558 | 1.92 | 1.92 |  |
| polars_bio | 8* | 5 | 0.511 | 0.488 | 0.529 | 2.07 | 2.07 |  |
| ballista | 1 | 5 | 0.969 | 0.960 | 0.987 | 1.00 | 1.09 |  |
| ballista | 2 | 5 | 0.608 | 0.604 | 0.661 | 1.59 | 1.74 |  |
| ballista | 4 | 5 | 0.469 | 0.452 | 0.615 | 2.07 | 2.25 |  |
| ballista | 8* | 5 | 0.451 | 0.436 | 0.508 | 2.15 | 2.34 |  |
| ballista_local | 1 | 5 | 0.911 | 0.906 | 0.954 | 1.00 | 1.16 |  |
| ballista_local | 2 | 5 | 0.565 | 0.560 | 0.567 | 1.61 | 1.87 |  |
| ballista_local | 4 | 5 | 0.534 | 0.526 | 0.669 | 1.71 | 1.98 |  |
| ballista_local | 8* | 2 | 0.791 | 0.751 | 0.832 | 1.15 | 1.34 |  |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## nearest 7-3

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 1.128 | 1.092 | 1.131 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.813 | 0.806 | 0.821 | 1.39 | 1.39 |  |
| polars_bio | 4 | 5 | 0.670 | 0.646 | 0.708 | 1.68 | 1.68 |  |
| polars_bio | 8* | 5 | 0.597 | 0.566 | 0.629 | 1.89 | 1.89 |  |
| ballista | 1 | 5 | 1.098 | 1.088 | 1.119 | 1.00 | 1.03 |  |
| ballista | 2 | 5 | 0.790 | 0.779 | 0.796 | 1.39 | 1.43 |  |
| ballista | 4 | 5 | 0.656 | 0.634 | 0.699 | 1.67 | 1.72 |  |
| ballista | 8* | 5 | 0.712 | 0.632 | 0.888 | 1.54 | 1.58 |  |
| ballista_local | 1 | 5 | 0.936 | 0.925 | 1.015 | 1.00 | 1.21 |  |
| ballista_local | 2 | 5 | 0.672 | 0.669 | 0.711 | 1.39 | 1.68 |  |
| ballista_local | 4 | 4 | 0.815 | 0.812 | 0.876 | 1.15 | 1.38 |  |
| ballista_local | 8* | 2 | 1.434 | 1.404 | 1.464 | 0.65 | 0.79 |  |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## nearest 7-8

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 4.464 | 4.451 | 4.496 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 3.236 | 3.218 | 3.875 | 1.38 | 1.38 |  |
| polars_bio | 4 | 5 | 2.687 | 2.611 | 2.739 | 1.66 | 1.66 |  |
| polars_bio | 8* | 5 | 2.562 | 2.536 | 2.710 | 1.74 | 1.74 |  |
| ballista | 1 | 5 | 5.845 | 5.479 | 5.976 | 1.00 | 0.76 |  |
| ballista | 2 | 5 | 5.105 | 4.586 | 6.358 | 1.14 | 0.87 |  |
| ballista | 4 | 5 | 7.199 | 6.931 | 8.875 | 0.81 | 0.62 |  |
| ballista | 8* | 2 | 8.539 | 8.038 | 9.041 | 0.68 | 0.52 |  |
| ballista_local | 1 | 5 | 4.080 | 4.053 | 4.105 | 1.00 | 1.09 |  |
| ballista_local | 2 | 5 | 3.383 | 3.354 | 3.628 | 1.21 | 1.32 |  |
| ballista_local | 4 | 0 | - | - | - | - | - | skipped: memory guard: MemAvailable 295 MiB < 300 MiB; swap: pswpout +39 |
| ballista_local | 8 | 0 | - | - | - | - | - | skipped by configuration: memory trial: hit the memory guard at P = 8 on 5 GB (8 executors each building the nearest index of ex-rna) |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## nearest 8-7

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 7.872 | 7.750 | 7.892 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 4.212 | 4.192 | 4.434 | 1.87 | 1.87 |  |
| polars_bio | 4 | 5 | 2.458 | 2.396 | 2.931 | 3.20 | 3.20 |  |
| polars_bio | 8* | 5 | 1.919 | 1.835 | 1.947 | 4.10 | 4.10 |  |
| ballista | 1 | 5 | 8.086 | 8.061 | 8.203 | 1.00 | 0.97 |  |
| ballista | 2 | 5 | 4.183 | 4.073 | 4.215 | 1.93 | 1.88 |  |
| ballista | 4 | 5 | 2.358 | 2.333 | 2.372 | 3.43 | 3.34 |  |
| ballista | 8* | 5 | 1.641 | 1.585 | 1.682 | 4.93 | 4.80 |  |
| ballista_local | 1 | 5 | 8.229 | 8.131 | 8.310 | 1.00 | 0.96 |  |
| ballista_local | 2 | 5 | 4.263 | 4.225 | 4.313 | 1.93 | 1.85 |  |
| ballista_local | 4 | 5 | 3.120 | 2.991 | 3.544 | 2.64 | 2.52 |  |
| ballista_local | 8* | 2 | 2.628 | 2.612 | 2.644 | 3.13 | 3.00 |  |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## overlap 1-2

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 0.167 | 0.164 | 0.177 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.126 | 0.109 | 0.156 | 1.32 | 1.32 |  |
| polars_bio | 4 | 5 | 0.110 | 0.099 | 0.117 | 1.51 | 1.51 |  |
| polars_bio | 8* | 5 | 0.110 | 0.102 | 0.117 | 1.52 | 1.52 |  |
| ballista | 1 | 5 | 0.135 | 0.133 | 0.139 | 1.00 | 1.23 |  |
| ballista | 2 | 5 | 0.094 | 0.094 | 0.097 | 1.44 | 1.77 |  |
| ballista | 4 | 5 | 0.083 | 0.077 | 0.099 | 1.63 | 2.00 |  |
| ballista | 8* | 5 | 0.081 | 0.077 | 0.114 | 1.67 | 2.06 |  |
| ballista_local | 1 | 5 | 0.125 | 0.123 | 0.126 | 1.00 | 1.34 |  |
| ballista_local | 2 | 5 | 0.085 | 0.084 | 0.139 | 1.47 | 1.96 |  |
| ballista_local | 4 | 5 | 0.083 | 0.078 | 0.091 | 1.50 | 2.01 |  |
| ballista_local | 8* | 5 | 0.109 | 0.106 | 0.117 | 1.15 | 1.54 |  |
| ballista_right | 1 | 5 | 0.141 | 0.136 | 0.158 | 1.00 | 1.19 |  |
| ballista_right | 2 | 5 | 0.107 | 0.104 | 0.116 | 1.31 | 1.55 |  |
| ballista_right | 4 | 5 | 0.099 | 0.098 | 0.107 | 1.43 | 1.69 |  |
| ballista_right | 8* | 5 | 0.100 | 0.096 | 0.142 | 1.40 | 1.67 |  |

## overlap 2-1

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 0.158 | 0.150 | 0.159 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.110 | 0.101 | 0.114 | 1.43 | 1.43 |  |
| polars_bio | 4 | 5 | 0.098 | 0.093 | 0.103 | 1.62 | 1.62 |  |
| polars_bio | 8* | 5 | 0.096 | 0.081 | 0.110 | 1.64 | 1.64 |  |
| ballista | 1 | 5 | 0.134 | 0.132 | 0.170 | 1.00 | 1.17 |  |
| ballista | 2 | 5 | 0.093 | 0.091 | 0.100 | 1.44 | 1.69 |  |
| ballista | 4 | 5 | 0.081 | 0.078 | 0.083 | 1.67 | 1.95 |  |
| ballista | 8* | 5 | 0.112 | 0.088 | 0.128 | 1.20 | 1.41 |  |
| ballista_local | 1 | 5 | 0.125 | 0.123 | 0.166 | 1.00 | 1.27 |  |
| ballista_local | 2 | 5 | 0.084 | 0.082 | 0.134 | 1.47 | 1.87 |  |
| ballista_local | 4 | 5 | 0.081 | 0.078 | 0.099 | 1.54 | 1.95 |  |
| ballista_local | 8* | 4 | 0.103 | 0.103 | 0.111 | 1.21 | 1.53 |  |
| ballista_right | 1 | 5 | 0.134 | 0.129 | 0.163 | 1.00 | 1.18 |  |
| ballista_right | 2 | 5 | 0.093 | 0.092 | 0.098 | 1.44 | 1.70 |  |
| ballista_right | 4 | 5 | 0.077 | 0.074 | 0.079 | 1.73 | 2.04 |  |
| ballista_right | 8* | 5 | 0.077 | 0.076 | 0.080 | 1.73 | 2.04 |  |

## overlap 3-7

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 0.792 | 0.783 | 0.871 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.530 | 0.496 | 0.547 | 1.49 | 1.49 |  |
| polars_bio | 4 | 5 | 0.425 | 0.396 | 0.445 | 1.86 | 1.86 |  |
| polars_bio | 8* | 5 | 0.358 | 0.340 | 0.389 | 2.21 | 2.21 |  |
| ballista | 1 | 5 | 0.679 | 0.672 | 0.681 | 1.00 | 1.17 |  |
| ballista | 2 | 5 | 0.433 | 0.427 | 0.442 | 1.57 | 1.83 |  |
| ballista | 4 | 5 | 0.342 | 0.337 | 0.352 | 1.98 | 2.31 |  |
| ballista | 8* | 5 | 0.322 | 0.314 | 0.367 | 2.11 | 2.46 |  |
| ballista_local | 1 | 5 | 0.634 | 0.633 | 0.637 | 1.00 | 1.25 |  |
| ballista_local | 2 | 5 | 0.409 | 0.407 | 0.412 | 1.55 | 1.94 |  |
| ballista_local | 4 | 5 | 0.381 | 0.375 | 0.589 | 1.66 | 2.08 |  |
| ballista_local | 8* | 4 | 0.587 | 0.577 | 0.611 | 1.08 | 1.35 |  |
| ballista_right | 1 | 5 | 0.671 | 0.661 | 0.684 | 1.00 | 1.18 |  |
| ballista_right | 2 | 0 | - | - | - | - | - | validation run invalid: swap: pswpin +8 |
| ballista_right | 4 | 5 | 0.330 | 0.325 | 0.336 | 2.04 | 2.40 |  |
| ballista_right | 8* | 5 | 0.353 | 0.347 | 0.364 | 1.90 | 2.24 |  |

## overlap 7-3

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 0.922 | 0.912 | 0.973 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.629 | 0.610 | 0.641 | 1.46 | 1.46 |  |
| polars_bio | 4 | 5 | 0.518 | 0.496 | 0.558 | 1.78 | 1.78 |  |
| polars_bio | 8* | 5 | 0.466 | 0.452 | 0.506 | 1.98 | 1.98 |  |
| ballista | 1 | 5 | 0.681 | 0.675 | 0.685 | 1.00 | 1.35 |  |
| ballista | 2 | 5 | 0.440 | 0.437 | 0.455 | 1.55 | 2.10 |  |
| ballista | 4 | 5 | 0.361 | 0.341 | 0.426 | 1.89 | 2.55 |  |
| ballista | 8* | 5 | 0.355 | 0.319 | 0.385 | 1.92 | 2.59 |  |
| ballista_local | 1 | 5 | 0.635 | 0.633 | 0.666 | 1.00 | 1.45 |  |
| ballista_local | 2 | 5 | 0.407 | 0.403 | 0.545 | 1.56 | 2.27 |  |
| ballista_local | 4 | 5 | 0.380 | 0.377 | 0.385 | 1.67 | 2.42 |  |
| ballista_local | 8* | 3 | 0.578 | 0.573 | 0.583 | 1.10 | 1.60 |  |
| ballista_right | 1 | 5 | 0.843 | 0.823 | 0.908 | 1.00 | 1.09 |  |
| ballista_right | 2 | 5 | 0.589 | 0.586 | 0.646 | 1.43 | 1.56 |  |
| ballista_right | 4 | 5 | 0.462 | 0.452 | 0.551 | 1.82 | 1.99 |  |
| ballista_right | 8* | 5 | 0.504 | 0.489 | 0.539 | 1.67 | 1.83 |  |

## overlap 7-8

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 14.874 | 14.515 | 15.239 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 11.215 | 10.937 | 11.470 | 1.33 | 1.33 |  |
| polars_bio | 4 | 5 | 10.281 | 10.016 | 10.566 | 1.45 | 1.45 |  |
| polars_bio | 8 | 0 | - | - | - | - | - | skipped by configuration: memory trial: swapped out 7.3·10^2 MB and hit the memory guard at P = 8 on 5 GB |
| ballista | 1 | 5 | 11.024 | 10.953 | 11.054 | 1.00 | 1.35 |  |
| ballista | 2 | 5 | 7.071 | 6.921 | 7.110 | 1.56 | 2.10 |  |
| ballista | 4 | 5 | 5.496 | 5.386 | 5.999 | 2.01 | 2.71 |  |
| ballista | 8* | 5 | 5.920 | 5.785 | 5.995 | 1.86 | 2.51 |  |
| ballista_local | 1 | 5 | 11.041 | 10.981 | 11.116 | 1.00 | 1.35 |  |
| ballista_local | 2 | 5 | 7.194 | 7.136 | 7.226 | 1.53 | 2.07 |  |
| ballista_local | 4 | 5 | 6.434 | 6.287 | 7.308 | 1.72 | 2.31 |  |
| ballista_local | 8* | 2 | 6.780 | 6.768 | 6.791 | 1.63 | 2.19 |  |
| ballista_right | 1 | 5 | 14.335 | 13.550 | 15.205 | 1.00 | 1.04 |  |
| ballista_right | 2 | 5 | 11.187 | 10.591 | 12.954 | 1.28 | 1.33 |  |
| ballista_right | 4 | 4 | 10.382 | 9.724 | 10.948 | 1.38 | 1.43 |  |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: memory trial: swapped out 1.7-3.6·10^2 MB and hit the memory guard at P = 8 on 5 GB (8 executors probing an index of ex-rna) |

## overlap 8-7

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 11.413 | 11.275 | 11.663 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 7.778 | 7.564 | 7.907 | 1.47 | 1.47 |  |
| polars_bio | 4 | 5 | 6.548 | 6.426 | 6.883 | 1.74 | 1.74 |  |
| polars_bio | 8* | 5 | 7.144 | 7.028 | 7.395 | 1.60 | 1.60 |  |
| ballista | 1 | 5 | 10.995 | 10.957 | 11.068 | 1.00 | 1.04 |  |
| ballista | 2 | 5 | 7.057 | 7.044 | 7.395 | 1.56 | 1.62 |  |
| ballista | 4 | 5 | 5.479 | 5.323 | 6.027 | 2.01 | 2.08 |  |
| ballista | 8* | 5 | 5.889 | 5.878 | 5.931 | 1.87 | 1.94 |  |
| ballista_local | 1 | 5 | 11.053 | 11.000 | 11.097 | 1.00 | 1.03 |  |
| ballista_local | 2 | 5 | 7.196 | 7.181 | 7.424 | 1.54 | 1.59 |  |
| ballista_local | 4 | 4 | 6.567 | 6.188 | 7.011 | 1.68 | 1.74 |  |
| ballista_local | 8* | 4 | 6.767 | 6.754 | 6.842 | 1.63 | 1.69 |  |
| ballista_right | 1 | 5 | 11.010 | 10.962 | 11.378 | 1.00 | 1.04 |  |
| ballista_right | 2 | 5 | 7.175 | 7.095 | 7.998 | 1.53 | 1.59 |  |
| ballista_right | 4 | 5 | 5.467 | 5.455 | 6.016 | 2.01 | 2.09 |  |
| ballista_right | 8* | 5 | 5.888 | 5.803 | 5.912 | 1.87 | 1.94 |  |

## subtract 1-2

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 0.084 | 0.078 | 0.090 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.076 | 0.068 | 0.085 | 1.10 | 1.10 |  |
| polars_bio | 4 | 5 | 0.068 | 0.066 | 0.077 | 1.23 | 1.23 |  |
| polars_bio | 8* | 5 | 0.082 | 0.075 | 0.083 | 1.02 | 1.02 |  |
| ballista | 1 | 5 | 0.113 | 0.111 | 0.149 | 1.00 | 0.74 |  |
| ballista | 2 | 5 | 0.088 | 0.085 | 0.091 | 1.28 | 0.95 |  |
| ballista | 4 | 5 | 0.076 | 0.073 | 0.078 | 1.48 | 1.10 |  |
| ballista | 8* | 5 | 0.076 | 0.074 | 0.116 | 1.48 | 1.09 |  |
| ballista_local | 1 | 5 | 0.107 | 0.106 | 0.107 | 1.00 | 0.79 |  |
| ballista_local | 2 | 5 | 0.079 | 0.078 | 0.080 | 1.36 | 1.07 |  |
| ballista_local | 4 | 5 | 0.090 | 0.085 | 0.117 | 1.18 | 0.93 |  |
| ballista_local | 8* | 5 | 0.116 | 0.115 | 0.157 | 0.92 | 0.72 |  |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## subtract 2-1

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 0.094 | 0.087 | 0.104 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.077 | 0.068 | 0.083 | 1.22 | 1.22 |  |
| polars_bio | 4 | 5 | 0.075 | 0.073 | 0.081 | 1.26 | 1.26 |  |
| polars_bio | 8* | 5 | 0.086 | 0.073 | 0.087 | 1.10 | 1.10 |  |
| ballista | 1 | 5 | 0.123 | 0.121 | 0.127 | 1.00 | 0.77 |  |
| ballista | 2 | 5 | 0.088 | 0.085 | 0.127 | 1.40 | 1.08 |  |
| ballista | 4 | 5 | 0.071 | 0.070 | 0.072 | 1.73 | 1.33 |  |
| ballista | 8* | 5 | 0.085 | 0.069 | 0.121 | 1.45 | 1.12 |  |
| ballista_local | 1 | 5 | 0.118 | 0.117 | 0.166 | 1.00 | 0.80 |  |
| ballista_local | 2 | 5 | 0.077 | 0.076 | 0.090 | 1.53 | 1.22 |  |
| ballista_local | 4 | 5 | 0.065 | 0.064 | 0.075 | 1.80 | 1.44 |  |
| ballista_local | 8* | 0 | - | - | - | - | - | validation run invalid: swap: pswpin +321 |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## subtract 3-7

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 0.357 | 0.343 | 0.365 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.263 | 0.227 | 0.275 | 1.35 | 1.35 |  |
| polars_bio | 4 | 5 | 0.221 | 0.210 | 0.225 | 1.61 | 1.61 |  |
| polars_bio | 8* | 5 | 0.214 | 0.200 | 0.238 | 1.66 | 1.66 |  |
| ballista | 1 | 5 | 0.554 | 0.550 | 0.557 | 1.00 | 0.64 |  |
| ballista | 2 | 5 | 0.330 | 0.328 | 0.333 | 1.68 | 1.08 |  |
| ballista | 4 | 5 | 0.238 | 0.235 | 0.240 | 2.33 | 1.50 |  |
| ballista | 8* | 5 | 0.218 | 0.214 | 0.283 | 2.54 | 1.64 |  |
| ballista_local | 1 | 5 | 0.544 | 0.541 | 0.548 | 1.00 | 0.66 |  |
| ballista_local | 2 | 5 | 0.327 | 0.326 | 0.333 | 1.66 | 1.09 |  |
| ballista_local | 4 | 5 | 0.264 | 0.261 | 0.270 | 2.06 | 1.35 |  |
| ballista_local | 8* | 0 | - | - | - | - | - | validation run invalid: swap: pswpin +236 |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## subtract 5-1

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 6.288 | 6.236 | 6.372 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 5.150 | 4.953 | 5.288 | 1.22 | 1.22 |  |
| polars_bio | 4 | 5 | 4.015 | 3.927 | 4.519 | 1.57 | 1.57 |  |
| polars_bio | 8* | 5 | 4.272 | 3.950 | 4.507 | 1.47 | 1.47 |  |
| ballista | 1 | 5 | 5.853 | 5.814 | 5.929 | 1.00 | 1.07 |  |
| ballista | 2 | 5 | 2.941 | 2.932 | 2.957 | 1.99 | 2.14 |  |
| ballista | 4 | 5 | 1.590 | 1.578 | 1.613 | 3.68 | 3.95 |  |
| ballista | 8* | 5 | 1.314 | 1.214 | 1.455 | 4.45 | 4.78 |  |
| ballista_local | 1 | 5 | 5.804 | 5.763 | 5.824 | 1.00 | 1.08 |  |
| ballista_local | 2 | 5 | 2.908 | 2.877 | 2.915 | 2.00 | 2.16 |  |
| ballista_local | 4 | 5 | 1.593 | 1.586 | 1.760 | 3.64 | 3.95 |  |
| ballista_local | 8* | 3 | 1.356 | 1.296 | 1.465 | 4.28 | 4.64 |  |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## subtract 7-3

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 0.806 | 0.791 | 0.831 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 0.504 | 0.476 | 0.530 | 1.60 | 1.60 |  |
| polars_bio | 4 | 5 | 0.439 | 0.425 | 0.441 | 1.84 | 1.84 |  |
| polars_bio | 8* | 5 | 0.435 | 0.333 | 0.470 | 1.86 | 1.86 |  |
| ballista | 1 | 5 | 0.599 | 0.598 | 0.621 | 1.00 | 1.35 |  |
| ballista | 2 | 5 | 0.380 | 0.379 | 0.383 | 1.58 | 2.12 |  |
| ballista | 4 | 5 | 0.290 | 0.283 | 0.341 | 2.07 | 2.78 |  |
| ballista | 8* | 5 | 0.259 | 0.254 | 0.276 | 2.31 | 3.11 |  |
| ballista_local | 1 | 5 | 0.582 | 0.579 | 0.619 | 1.00 | 1.39 |  |
| ballista_local | 2 | 5 | 0.377 | 0.375 | 0.414 | 1.54 | 2.14 |  |
| ballista_local | 4 | 5 | 0.347 | 0.336 | 0.388 | 1.67 | 2.32 |  |
| ballista_local | 8* | 1 | 0.515 | 0.515 | 0.515 | 1.13 | 1.57 |  |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## subtract 7-8

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 1.888 | 1.881 | 1.892 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 1.230 | 1.215 | 1.239 | 1.53 | 1.53 |  |
| polars_bio | 4 | 5 | 1.005 | 1.003 | 1.080 | 1.88 | 1.88 |  |
| polars_bio | 8* | 5 | 0.946 | 0.917 | 1.145 | 2.00 | 2.00 |  |
| ballista | 1 | 5 | 6.335 | 6.301 | 6.345 | 1.00 | 0.30 |  |
| ballista | 2 | 5 | 3.540 | 3.525 | 3.593 | 1.79 | 0.53 |  |
| ballista | 4 | 5 | 2.325 | 2.270 | 2.403 | 2.72 | 0.81 |  |
| ballista | 8* | 5 | 2.045 | 1.966 | 2.104 | 3.10 | 0.92 |  |
| ballista_local | 1 | 5 | 6.183 | 6.154 | 6.236 | 1.00 | 0.31 |  |
| ballista_local | 2 | 5 | 3.539 | 3.523 | 3.554 | 1.75 | 0.53 |  |
| ballista_local | 4 | 5 | 2.740 | 2.676 | 3.503 | 2.26 | 0.69 |  |
| ballista_local | 8* | 0 | - | - | - | - | - | skipped: memory guard: MemAvailable 293 MiB < 300 MiB; swap: pswpout +3740; swap: pswpin +3523 |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |

## subtract 8-7

| variant | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | note |
|---|---|---|---|---|---|---|---|---|
| polars_bio | 1 | 5 | 1.942 | 1.933 | 1.956 | 1.00 | 1.00 |  |
| polars_bio | 2 | 5 | 1.217 | 1.164 | 1.245 | 1.60 | 1.60 |  |
| polars_bio | 4 | 5 | 1.039 | 1.017 | 1.093 | 1.87 | 1.87 |  |
| polars_bio | 8* | 5 | 1.055 | 0.960 | 1.109 | 1.84 | 1.84 |  |
| ballista | 1 | 5 | 7.424 | 7.343 | 7.478 | 1.00 | 0.26 |  |
| ballista | 2 | 5 | 3.780 | 3.757 | 3.785 | 1.96 | 0.51 |  |
| ballista | 4 | 5 | 2.062 | 2.049 | 2.122 | 3.60 | 0.94 |  |
| ballista | 8* | 5 | 1.480 | 1.464 | 1.516 | 5.02 | 1.31 |  |
| ballista_local | 1 | 5 | 7.421 | 7.389 | 7.474 | 1.00 | 0.26 |  |
| ballista_local | 2 | 5 | 3.843 | 3.818 | 3.851 | 1.93 | 0.51 |  |
| ballista_local | 4 | 5 | 2.368 | 2.361 | 2.369 | 3.13 | 0.82 |  |
| ballista_local | 8* | 0 | - | - | - | - | - | validation run invalid: swap: pswpin +995 |
| ballista_right | 1 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 2 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 4 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
| ballista_right | 8 | 0 | - | - | - | - | - | skipped by configuration: ballista_right differs from ballista only for overlap |
