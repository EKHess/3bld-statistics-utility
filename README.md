# 3BLD Stats Calculation Tool

This is a CLI tool for calculating a variety of 3BLD statistic directly from a CSV file exported by csTimer. Simply time a bunch of solves using [csTimer](https://cstimer.net/), export your session CSV, and this tool will do the rest. 

## Features

This tool was designed to compute competition-style statistics using the new Bo5 format. 

Currently supported statistics are:

- Total number of Bo5 rounds completed
- Detection of SUCCESSes or DNFs
- Solve accuracy (success divided by total number of solves, displays as percent)
- Round accuracy (number of rounds with at least one success, divided by the total number of completed rounds, displays as percent)
- Round average accuracy (number of rounds where a WCA ao5 is achieved, divided by the total number of rounds, displays as a percent)
- Probability benchmarking (customizeable by the user, returns the probabilities of achieving a time less than the benchmark)
- Average best solve (for ever round with at least one solve, the fastest solve is recorded and then averaged across all successful rounds)

## Installation

This tool requires and installation of Python 3 on your comuter, and `argparse`, `numpy` and `pandas`. If your installation of Python 3 was Anaconda3, you'll have these. If not, you can check for them using,

```sh
$ pip show <package-name>
```

Anything missing can be install via:

```sh
$ pip install <package-name>
```

## Usage

To use the utility, download your session CSV from csTimer and put it in the same folder as the `compute_stats_csTimer.py` file.

Then, in your terminal run:

```sh
$ python compute_stats_csTimer.py <name-of-your-csv-file> 
```

An example CSV is included, which can be analyzed using:

```sh
$ python compute_stats_csTimer.py csTimerExport_20260511_100002.csv 
```

which prints the following results:

```txt
============================================================
BLINDFOLDED 3x3 STATISTICS
============================================================

GENERAL
------------------------------------------------------------
Total rounds:               20
Solves per round:           5
Total solves:               100
Successful solves:          46
DNFs:                       54

ACCURACY
------------------------------------------------------------
Solve accuracy:             46.00%
Round accuracy:             90.00%
Round average accuracy:     20.00%

PROBABILITY BY BENCHMARK
------------------------------------------------------------
Sub-20 probability:        0.00%
Sub-25 probability:        8.70%
Sub-30 probability:        39.13%
Sub-35 probability:        67.39%
Sub-40 probability:        89.13%
Sub-45 probability:        93.48%

BEST SOLVES
------------------------------------------------------------
Average best solve:         28.89

ROUND AVERAGES
------------------------------------------------------------
Round   1:               DNF
Round   2:               DNF
Round   3:               DNF
Round   4:               DNF
Round   5:               27.90
Round   6:               DNF
Round   7:               DNF
Round   8:               DNF
Round   9:               35.17
Round  10:               DNF
Round  11:               DNF
Round  12:               DNF
Round  13:               40.54
Round  14:               DNF
Round  15:               DNF
Round  16:               39.03
Round  17:               DNF
Round  18:               DNF
Round  19:               DNF
Round  20:               DNF

DONE
============================================================
```

Note that some systems (i.e. MacOS) may require you to type `python3` instead of just `python` in your terminal. 

### Optional CLI Arguments

To view all available CLI arguments, 

```sh
$ python compute_stats_csTimer.py --help
usage: compute_stats_csTimer.py [-h] [--benchmark_low [BENCHMARK_LOW]] [--benchmark_high [BENCHMARK_HIGH]] [csv_file]

Analyze blindfolded Rubik's Cube statistics.

positional arguments:
  csv_file              CSV file to analyze (default: stats.csv)

options:
  -h, --help            show this help message and exit
  --benchmark_low [BENCHMARK_LOW]
                        Lower limit for solving time benchmark (default: 20)
  --benchmark_high [BENCHMARK_HIGH]
                        Upper limit for solving time benchmark (default: 45)
```

For a solver who averages between 1:00.00 and 1:30.00, you may wish to change the benchmarking limits. For example,

```sh
$ python compute_stats_csTimer.py --benchmark_low 60 --benchmark_high 90 <csv-file-name>
```

Note that benchmarks (and all computed statistics) are in units of seconds, and only time under one hour (i.e. times less than 59:59.59) are currently supported. 

## OS Compatibility (MacOS, Windows, Linux)

This tool will work from the command line of any Linux (Debian) or MacOS machine (as long as you have installed Python 3 and have the packages mentioned above).

It should also work on Windows, but this hasn't been verified, and CLI syntax varies slightly in PowerShell (above terminal snippets assume a BASH terminal, which is default on all Linux and MacOS machines).