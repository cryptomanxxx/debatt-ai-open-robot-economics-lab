# Debatt-AI Open Robot Economics Lab

Who captures the gains from automation, and can households build ownership before labour income falls?

## First experiment • RE-001

Run from the repository root with Python 3.11+ and the standard library.

```sh
python -m unittest -v
python robot.py
python robot.py --hours 3600 --life 2 --fee 1
```

All inputs are **synthetic**, in constant USD per machine. The JSON includes assumptions and unrounded model outputs. Record the command, Python version and commit with every result.

| Annual billed hours | Life in years | Extra platform fee per hour | Annual surplus after renewal | Break-even hourly price |
|---:|---:|---:|---:|---:|
| 3,600 | 4 | $0 | $5,600 | $4.44 |
| 3,600 | 4 | $1 | $2,000 | $5.44 |
| 3,600 | 2 | $0 | −$3,150 | $6.88 |
| 3,600 | 2 | $1 | −$6,750 | $7.88 |

At fixed output a dollar of extra fees transfers $3,600 a year from the fleet to the platform. Platform profit depends on its own costs. A platform that raises throughput could also create surplus. Test this by varying hours.

[Research programme and accounting assumptions](RESEARCH.md) · [MIT license](LICENSE)

The first release is a command-line experiment. Interactive models and empirical calibration are planned.
