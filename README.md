# Debatt-AI Open Robot Economics Lab

**[Open the interactive research laboratory](https://debatt-ai-open-robot-economics-lab.mr-marcus-sweden.chatgpt.site)** — ten browser-based simulators, source links and scenario exports.

Who captures the gains from automation, and can households build ownership before labour income falls?

## First experiment • RE-001

Run from the repository root with Python 3.11+ and the standard library.

```sh
python -m unittest -v
python robot.py
python robot.py --hours 3600 --life 2 --fee 1
```

Inputs are **synthetic**. RE-001 through RE-004 use constant USD per machine. RE-005 through RE-007 use constant SEK per household. RE-008 and RE-009 aggregate monthly flows. RE-010 uses annual real SEK flows and physical stocks. RE-011 uses real USD per robot. RE-012 and RE-013 aggregate real USD across lease contracts. RE-014 prices fleet designs in annual real USD and USD per billed hour. RE-015 tracks monthly cash flows in real USD per robot. The JSON includes assumptions and unrounded model outputs. Record the command, Python version and commit with every result.

| Annual billed hours | Life in years | Extra platform fee per hour | Annual surplus after renewal | Break-even hourly price |
|---:|---:|---:|---:|---:|
| 3,600 | 4 | $0 | $5,600 | $4.44 |
| 3,600 | 4 | $1 | $2,000 | $5.44 |
| 3,600 | 2 | $0 | −$3,150 | $6.88 |
| 3,600 | 2 | $1 | −$6,750 | $7.88 |

At fixed output a dollar of extra fees transfers $3,600 a year from the fleet to the platform. Platform profit depends on its own costs. A platform that raises throughput could also create surplus. Test this by varying hours.

[Research programme and accounting assumptions](RESEARCH.md) · [MIT license](LICENSE)

The website covers RE-001 through RE-010. Run RE-011 through RE-015 locally with Python. Empirical calibration remains open.

## RE-002 • Hardware vs software

Can software create surplus while leaving the fleet owner worse off? Compare annual USD per robot with a $5,600 unassisted surplus at 3,600 billed hours. Incremental software costs $1,800/year to deliver. Each accepted hour earns $6.

```sh
python hardware_software.py --assisted-hours 3600
python hardware_software.py
python hardware_software.py --fee 0.60
```

| Assisted hours | Fee/hour | Fleet change | Platform surplus | Combined change |
|---:|---:|---:|---:|---:|
| 3,600 | $1.00 | −$3,600 | $1,800 | −$1,800 |
| 4,200 | $1.00 | −$600 | $2,400 | +$1,800 |
| 4,200 | $0.60 | +$1,080 | $720 | +$1,800 |

The final two runs create identical combined gains. Changing the fee determines who benefits. These synthetic budgets measure supplier surplus, excluding customer welfare. See [the assumptions](RESEARCH.md#re-002--fee-bargaining).

## RE-003 • Market power

What can an incumbent platform charge when the fleet can switch or exit? Run these synthetic one-year negotiations in order.

```sh
python market_power.py
python market_power.py --bid 2000
python market_power.py --bid 2000 --switching 1200
python market_power.py --bid 1500
```

| Rival annual bid | Switching cost | Winner | Incumbent profit | Fleet gain vs unassisted |
|---:|---:|---|---:|---:|
| None | $0 | Incumbent | $900 | $900 |
| $2,000 | $0 | Incumbent | $100 | $1,700 |
| $2,000 | $1,200 | Incumbent | $700 | $1,100 |
| $1,500 | $0 | Rival | $0 | $2,100 |

All values are USD per machine. Repeat --bid to compare offers. Use --weight 1 to give the incumbent all gains over the best fallback. [Negotiation assumptions](RESEARCH.md#re-003--market-power).

## RE-004 • Fleet diversification

How much protection does pooling provide if robots share dependencies? Each command calculates a one-year distribution without random sampling.

```sh
python fleet.py --robots 1 --groups 1
python fleet.py --robots 100 --groups 1
python fleet.py --robots 100 --groups 4
python fleet.py --robots 100 --groups 100
python fleet.py --robots 100 --groups 100 --obsolete 0
```

| Robots | Independent groups | Probability of fleet deficit | Expected uncovered USD per robot |
|---:|---:|---:|---:|
| 1 | 1 | 14.500% | 705.50 |
| 100 | 1 | 14.500% | 705.50 |
| 100 | 4 | 5.352% | 220.54 |
| 100 | 100 | ≈5.000% | 211.50 |

First four commands, synthetic inputs. Each group has a 10% chance of losing half its billed hours. A separate 5% chance of accelerated obsolescence applies to everyone. Expected annual surplus stays at $4,082.50 per robot. The last command removes common obsolescence for comparison.

[Model and limitations](RESEARCH.md#re-004--fleet-diversification)

## RE-005 • Household capital accumulation

Can a household fund SEK 25,000 per month if wage-funded saving stops after 15 years? Compare continued saving with a switch to income at month 180.

```sh
python capital.py
python capital.py --saving 20000
python capital.py --initial 50000 --saving 3000 --cutoff 120
```

| Monthly saving (SEK) | First target month with continued saving | Monthly income at year 15 (SEK) | Monthly gap (SEK) |
|---:|---:|---:|---:|
| 1,000 | 631 | 1,296 | 23,704 |
| 5,000 | 364 | 6,481 | 18,519 |
| 10,000 | 263 | 12,963 | 12,037 |
| 15,000 | 210 | 19,444 | 5,556 |
| 20,000 | 176 | 25,925 | 0 |

Zero starting capital, 7% effective annual real total return, 5% assumed annual payout. Both rates are illustrative and independent of fleet outcomes. A payout assumption cannot establish sustainable income. [Method and timing](RESEARCH.md#re-005--household-savings)

## RE-006 • Automation transition

How many households can cover a monthly target of SEK 25,000 when wages stop? Shift the same three waves of wage loss, holding household profiles fixed. The first loss month is set by --start. Later waves follow 60 and 120 months after the first.

```sh
python transition.py --start 60
python transition.py --start 120
python transition.py --start 180
python transition.py --start 240
```

| Years of wage loss | Covered at loss | Mean gap, all (SEK/month) | Mean gap, uncovered only |
|---|---:|---:|---:|
| 5, 10, 15 | 2/15 | 15,363 | 17,727 |
| 10, 15, 20 | 4/15 | 11,333 | 15,454 |
| 15, 20, 25 | 7/15 | 8,298 | 15,558 |
| 20, 25, 30 | 8/15 | 6,103 | 13,078 |

These are 15 equally weighted synthetic cases per run. They do not estimate population shares. The remaining uncovered group can have a larger average gap when households with the smallest gaps leave it. [Profiles, weights and assumptions](RESEARCH.md#re-006--automation-transition)

## RE-007 • Wealth distribution

Can participation rise while robot capital becomes more concentrated? Hold the monthly savings budget at SEK 200,000 across 100 synthetic households. Compare two allocations at the same 15-year horizon and 7% annual real total return.

| Measure | Initial | Equal saving | Concentrated saving |
|---|---:|---:|---:|
| Households with positive holdings | 90% | 100% | 100% |
| Gini coefficient | 0.180 | 0.055 | 0.548 |
| Top 10% share | 20.0% | 13.1% | 61.2% |
| Bottom 50% share | 40.0% | 46.9% | 19.6% |
| Median SEK | 100,000 | 898,113 | 431,456 |
| Mean SEK | 100,000 | 898,113 | 898,113 |

![Lorenz curves for initial, equal and concentrated savings scenarios](lorenz.svg)

The dashed diagonal represents perfect equality. Both scenarios imply the same total capital. How much each household can invest determines the divergence in this experiment.

```sh
python wealth.py
python wealth.py --month 360 --growth 0.03
python lorenz.py > lorenz.svg
```

[Distribution methods and assumptions](RESEARCH.md#re-007--wealth-distribution)

## RE-008 • Aggregate demand and robot work

Who buys the output? Shift SEK 600,000 of a monthly SEK 3 million wage bill to dividends. Use the RE-007 year-15 ownership shares to distribute those dividends. Only the allocation differs between the two transfer scenarios.

| Monthly outcome | All wages | Equal saving | Concentrated saving |
|---|---:|---:|---:|
| Household income (SEK) | 3,000,000 | 3,000,000 | 3,000,000 |
| Household spending at base prices (SEK) | 2,700,000 | 2,668,627 | 2,553,069 |
| Orders including other buyers | 30,000 | 29,686 | 28,531 |
| Robot hours required | 1,500.0 | 1,484.3 | 1,426.5 |

```sh
python demand.py
python demand.py --top-mpc 0.9
python demand.py --price-ratio 0.94 --elasticity 1
python demand.py --top-mpc 0.9 --lower-mpc 0.5
```

The gap disappears when both groups spend the same fraction of dividends. Reversing their spending rates reverses the ranking. A 6% price cut at unit elasticity lifts even the concentrated case above the original 30,000 orders. These are first-round scenarios for one sector. [Accounting and limits](RESEARCH.md#re-008--aggregate-demand)

## RE-009 • Economic policy

How much of a fixed monthly SEK 600,000 automation surplus reaches consumption now, and who accumulates assets? Compare **alternative uses of the same money** for 100 synthetic households.

| Allocation | Monthly spending from budget | New assets after 10 years | New assets per displaced household |
|---|---:|---:|---:|
| Private dividends | 393,069 | 28,856,165 | 36,051 |
| Employee ownership | 0 | 83,668,798 | 4,183,440 |
| Citizen fund | 0 | 83,668,798 | 836,688 |
| Universal basic income | 516,000 | 11,713,632 | 83,669 |
| 50% cash + 50% citizen fund | 258,000 | 47,691,215 | 460,178 |

All figures in real SEK. The two equity-only scenarios lock up all contributions and reinvest returns. Zero refers only to immediate spending from this allocation. The employee scheme covers 20 displaced households. The citizen fund attributes equal beneficial claims to all 100. Existing wealth and ordinary consumption are excluded.

```sh
python policy.py
python policy.py --growth 0 --workers 40
python policy.py --cash-share 0.75 --months 60
python policy.py --top-mpc 0.9
```

[Policy assumptions and funding identity](RESEARCH.md#re-009--equal-budget-policy-comparison)

## RE-010 • Integrated robot economy

Run a 30-year closed-economy experiment. Purchases, wages, service income, software rent, dividends and manufacturing income determine the next year's household spending. The enterprise buys robot capacity using cash and retires a fraction of its fleet each year.

```sh
python economy.py --adoption 0
python economy.py
python economy.py --share-grant 0.1
python economy.py --cash-transfer 0.8
python economy.py --share-grant 0.1 --cash-transfer 0.8
python economy.py --outage-year 10 --outage-loss 1
```

| Year 30 | Sales (M SEK/yr) | Robot hours | Production wages (M SEK/yr) | Lower-group income (M SEK/yr) | Wealth Gini |
|---|---:|---:|---:|---:|---:|
| No automation | 17.99 | 0 | 9.00 | 12.48 | 0.573 |
| Private claims | 12.41 | 2,210 | 0.99 | 5.49 | 0.713 |
| Share grants | 32.00 | 5,554 | 2.91 | 31.14 | 0.085 |
| Cash transfer | 22.97 | 4,092 | 1.84 | 18.67 | 0.450 |
| Hybrid | 29.69 | 5,260 | 2.45 | 27.29 | 0.161 |

These are synthetic conditional scenarios. Annual grants transfer 10% of the top group's remaining enterprise claims to the worker group; the cash transfer redirects 80% of dividends into equal payments per household. Those are deliberately large changes. They are imposed without compensation and are not policy recommendations. All runs start with SEK 50 million of money, no robot capital and identical household groups. The table shows one endpoint, not accumulated welfare.

[Timing, accounts and limitations](RESEARCH.md#re-010--integrated-economy)

## RE-011 • Cost of capital and robot leasing

How many billed hours let one lessor match a rival's minimum sustainable hourly price? Both install a $35,000 machine for four years with zero resale and spend $7,250 per year on operations. The rival bills 3,600 hours at a 4% real required return. Its level price is $4.692264 per hour. These assumptions are synthetic.

| Focal real required return | Floor at 3,600 h, no extra fee ($/h) | Minimum h, no extra fee | Minimum h, $0.60/h fee | Minimum h, negotiable fee covering $1,800/yr platform cost |
|---:|---:|---:|---:|---:|
| 4% | 4.6923 | 3,600 | 4,128 | 3,984 |
| 6% | 4.8196 | 3,698 | 4,240 | 4,082 |
| 8% | 4.9492 | 3,798 | 4,354 | 4,181 |
| 10% | 5.0810 | 3,899 | 4,470 | 4,282 |
| 12% | 5.2148 | 4,001 | 4,588 | 4,385 |
| 16% | 5.4884 | 4,211 | 4,829 | 4,595 |

```sh
python leasing.py
python leasing.py --hours 3900
python leasing.py --hours 4200 --fee 0.60 --capacity 4400
python leasing.py --rate 0.08 --rival-rate 0.04 --resale 5000
```

For each row, set `--rate` to the decimal return and run with `--fee 0` and `--fee 0.60`. Read `minimum_whole_hours` for the specified fee. The separate `joint_minimum_whole_hours` column allows renegotiation. It counts the platform's delivery cost once.

At 10% and 3,900 hours, only $8.35 per year remains at the rival's floor before any extra fee. At 4,200 hours the lessor could afford $0.3372/h while the platform needs $0.4286/h to cover its costs. With 4,400 available hours the two can find a mutually viable fee if enough hours sell. A fixed $0.60/h contract still misses the target.

[Pricing equations, assumptions and limits](RESEARCH.md#re-011--cost-of-capital-and-robot-leasing) · [Python](leasing.py) · [Tests](test_leasing.py)

## RE-012 • Institutional capital and market entry

Can a cheaper source of capital win customers? An incumbent serves 1,000 robots on staggered four-year contracts. Each year 250 contracts expire. A new lessor with a 4% real required return competes with an incumbent requiring 10%. It offers half the price advantage from RE-011 to customers and pays $1 million to launch. These are synthetic inputs.

With $5.25 million per year for equipment, the entrant buys 150 robots annually. Its share reaches 15%, 30%, 45% and 60% in the first four years. Starting in year five, replacing 150 machines consumes the entire budget. No further expansion occurs under these rules.

| Annual purchase budget | Share in year 12 | First year over 50% | Customer savings over 12 years |
|---:|---:|---:|---:|
| $3.50 million | 40% | Never | $2,938,586 |
| $5.25 million | 60% | 4 | $4,407,879 |
| $8.75 million | 100% | 3 | $7,346,464 |

Savings are undiscounted real USD across all customers, relative to keeping the incumbent at its unchanged price. The table assumes free switching.

```sh
python entry.py
python entry.py --annual-budget 3500000
python entry.py --annual-budget 8750000
python entry.py --switching 2600 --pass-through 0.50
python entry.py --switching 2600 --pass-through 0.60
python entry.py --switching 2600 --pass-through 0.90
```

**Can a different offer work?** With a $2,600 upfront switching cost per robot, both sides gain when customers receive more than about 51.19% and less than about 86.55% of the hourly price advantage.

| Share of advantage offered | Customer NPV on first contract | Entrant NPV at launch if accepted and pursued | Outcome |
|---:|---:|---:|---|
| 50% | −$60 | No awards | Customers stay |
| 60% | +$448 | +$1,974,647 | Entry |
| 90% | +$1,971 | −$256,338 | Entrant declines |

The entrant values all years of each contract signed within the window. Customer NPV covers one initial four-year contract. The model fixes the incumbent bid and the entrant's offer rule. Industry-wide price responses remain open.

[Method and assumptions](RESEARCH.md#re-012--institutional-capital-and-market-entry) · [Python](entry.py) · [Tests](test_entry.py)

## RE-013 • Price competition and margin compression

What does defending market share cost? Each year an entrant offers customers half the gap between the last incumbent quote and its own hourly cost. The incumbent may hold its price, close part of the gap to this bid or match it down to its cost floor. Only expiring contracts reprice. The initial **$0.60/hour incumbent markup** creates room to cut prices. Set it to zero for the original RE-012 baseline. All inputs are synthetic.

| Incumbent response | Upfront switching cost per robot | Incumbent share in year 12 | Incumbent surplus in year 12 | Customer savings over 12 years |
|---|---:|---:|---:|---:|
| Hold | $0 | 40% | $864,000 | $11,211,879 |
| Close half | $0 | 40% | $0 | $25,057,219 |
| Match to floor | $0 | 40% | $0 | $26,173,643 |
| Hold | $2,600 | 40% | $864,000 | $9,651,879 |
| Close half | $2,600 | 85% | $0 | $21,688,268 |
| Close 75% | $2,600 | 100% | $2,160,000 | $0 |

Surplus measures annual revenue above operations and capital recovery at the required return. In row five, lost customers explain $324,000 of the $2.16 million annual loss. Lower prices on retained contracts explain $1,836,000. In the last row, the entrant anticipates no sales and stays out. Under the assumed timing the incumbent only cuts prices after launch.

```sh
python competition.py --response 0
python competition.py
python competition.py --response 1
python competition.py --switching 2600 --response 0
python competition.py --switching 2600
python competition.py --switching 2600 --response 0.75
python competition.py --response 1 --hold-bid
python competition.py --markup 0
```

With free switching, a full match blocks a fixed opening bid (`--hold-bid`). With updated offers the entrant wins its first contracts in year two and reaches 60% in year five. The incumbent's cost floor limits further price cuts. This result depends on the specified bidding rules.

[Model and accounting](RESEARCH.md#re-013--price-competition-and-margin-compression) · [Python](competition.py) · [Tests](test_competition.py)

## RE-014 • Economies of scale in robot fleets

Can a large lessor with a 10% cost of capital beat a 100-robot rival at 4%? Compare independent fleet designs with up to 3.43 million billed hours available annually. The first 100 units cost $35,000 each. Subsequent units receive a 10% discount. Each block of 100 robots needs a service team. All inputs are synthetic.

| Fleet size | Hourly cost | Annual surplus at $5/h | Unserved hours | Interpretation |
|---:|---:|---:|---:|---|
| 100 | $5.0810 | −$29,148 | 3,070,000 | RE-011 base cost |
| 900 | $4.4380 | $1,820,988 | 190,000 | Lowest cost per billed hour |
| 952 | $4.4441 | $1,905,247 | 2,800 | Highest annual surplus |
| 953 | $4.4448 | $1,904,309 | 0 | Cheapest fleet serving all demand |
| 1,000 | $4.6495 | $1,202,255 | 0 | Idle capacity raises unit cost |

The 953rd robot bills only 2,800 hours. Its $14,000 revenue falls about $937 short of its annual cost. Requiring full service changes the preferred size.

**Financing and scale.** Sizes 249–1,004 match or beat the smaller rival's $4.6923/h floor. At 1,000 robots the 10% lessor needs 3,398,732 billed hours to match it. Lower demand to 3.30 million and the selected fleet costs $4.8327/h. Remove procurement discounts at the original demand and no size from 1 to 2,000 matches the benchmark. A 4% rival with the same 1,000 units and the same discounts could charge $4.2782/h. The smaller rival can supply only 360,000 hours, so compare hourly prices separately from service coverage.

```sh
python scale.py
python scale.py --robots 100
python scale.py --robots 900
python scale.py --robots 952
python scale.py --robots 953
python scale.py --demand 3300000
python scale.py --discount 0
python scale.py --rate 0.04
python scale.py --price 4.40
```

[Cost breakdown and assumptions](RESEARCH.md#re-014--economies-of-scale-in-robot-fleets) · [Python](scale.py) · [Tests](test_scale.py)

## RE-015 • Hardware deflation and asset obsolescence

What happens to a $35,000 robot when a $12,000 successor delivers twice the output after month 18? The original robot bills 300 hours per month at $6 per hour. Both generations cost $7,250 per year to operate and last four years. In this synthetic stress test the entire percentage reduction in level cost per unit of work passes through to unprotected rental prices.

| Successor at month 18 | New market price per original hour | Best exit month | Net cash after purchase | Net present value at 10% |
|---|---:|---:|---:|---:|
| Unchanged | $6.00 | 48 | +$22,400 | +$12,537 |
| $12,000, same output | $3.66 | 48 | +$1,355 | −$3,630 |
| $35,000, double output | $3.00 | 48 | −$4,600 | −$8,205 |
| $12,000, double output | $1.83 | 18 | −$9,975 | −$11,989 |

**Operating and investment decisions can diverge.** Doubling output alone leaves the old robot generating about $296 per month. Continuing is preferable to the assumed resale offers even though the investment falls short. In the combined shock, monthly operating cash falls to −$55. Taking the $3,500 sale offer at month 18 improves net present value by $4,299 relative to continued operation through month 48.

**Contract protection.** The shortest original-price contract that recovers the purchase in undiscounted cash lasts 28 months. Reaching the 10% real required return takes 32 months. With no resale proceeds the thresholds rise to 30 and 34 months. Durations start at purchase. The calculation assumes the customer honours the original price and volume, with no discount for a longer commitment.

```sh
python obsolescence.py --new-cost 35000 --productivity 1
python obsolescence.py --productivity 1
python obsolescence.py --new-cost 35000
python obsolescence.py
python obsolescence.py --locked 28
python obsolescence.py --locked 32
python obsolescence.py --resale 0
python obsolescence.py --pass-through 0.5
```

The JSON contains a monthly ledger and every possible whole-month contract duration. [Valuation and assumptions](RESEARCH.md#re-015--hardware-deflation-and-asset-obsolescence) · [Python](obsolescence.py) · [Tests](test_obsolescence.py)
