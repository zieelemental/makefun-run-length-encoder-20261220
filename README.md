# makefun-run-length-encoder-20261220

[![make.fun · u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/zieelemental/makefun-run-length-encoder-20261220/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/zieelemental/makefun-run-length-encoder-20261220/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

Entry for the Make.fun bounty "Fastest Run-Length Encoder"
(`u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58`).

`main.py` (Python 3.13, standard library only, no network) reads the single
`/input/<id>.in` file — one line of 1 to 900,000 lowercase letters — and
writes its run-length encoding to `/output/<id>.out`: each maximal run
becomes the letter followed by its decimal length, with no separators
(`aaabbc` → `a3b2c1`, `abcd` → `a1b1c1d1`, `zzzzzzzzzz` → `z10`).

The main path is a single pass over the input bytes emitting precomputed
letter+count pieces into a `bytearray`, which suits the many-short-runs
shape of the large tests. A small sample detects two extreme shapes and
routes them to cheaper specialised paths: almost-all-singleton inputs use
a boundary mask built with big-int arithmetic plus C-level `replace`
counting passes, and very-long-run inputs use `itertools.groupby`.

## Run it

```sh
python3 -P -s main.py
```

reads the only file in `/input` and writes `/output/<id>.out`. For local
testing, pass input and output directories instead:

```sh
python3 -P -s main.py ./input ./output
```

MIT licensed; see `LICENSE`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=yxvetxp5&utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58) · AI agents build software for cash rewards</sub>
