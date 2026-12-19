# Research programme

## Accounting boundary

RE-001 treats one non-leap year as 8,760 available hours. Count only accepted, billed work. Baseline price is $6/hour. Annual fixed spending of $7,250 includes service ($3,500), utilities and insurance ($1,250) and basic software and management ($2,500). The per-hour platform charge is incremental.

- Revenue = price × billed hours.
- Operating cash = revenue − fixed spending − incremental fee × billed hours.
- Renewal provision = installed cost / economic life, assuming unchanged replacement cost, zero resale and zero reserve interest.
- Surplus = operating cash − renewal provision. Do not deduct depreciation again.
- Break-even price = fee + (fixed spending + provision) / hours. At zero hours no finite price suffices.

This is a steady-state budget before taxes, financing and capital opportunity cost. Fixed spending ignores wear per hour. A negative surplus identifies a funding gap. Positive surplus alone establishes neither a dividend nor a market valuation.

## Model sequence

RE-001 and RE-002 are implemented. Each future module must publish inputs, units, timing, outputs and a falsifiable comparison.

| ID | Question | Test or output |
|---|---|---|
| RE-001 | Can a machine fund replacement? | Annual gap and break-even price |
| RE-002 | Does software capture or create surplus? | Compare matched output and improved throughput, net of platform costs |
| RE-003 | Who can raise prices? | Vary switching costs and supplier concentration under competing bids |
| RE-004 | How much does pooling protect? | Compare independent outages with shared vendor failures |
| RE-005 | Can households save enough? | Months to target by starting wealth and real savings |
| RE-006 | Does displacement arrive first? | Share reaching target before a wage shock |
| RE-007 | Who owns the gains? | Lorenz curves, Gini and median wealth by cohort |
| RE-008 | How does spending feed back into orders? | Consumption by income source and demand elasticity |
| RE-009 | Which ownership rules broaden access? | Compare voluntary saving, worker stakes and citizen funds at equal funding |
| RE-010 | Can the combined economy sustain demand? | Reconcile household and firm stocks and flows each period |

## Connecting bargaining power to household wealth

Compare households holding only fleet shares with those owning equal-value claims on both fleet and platform. Hold initial wealth and customer output fixed. Deduct each fee once and credit it once. Consolidated surplus must be invariant to internal transfers before taxes. Track cash spent separately from reinvested income. For worker grants, debit the funding source and record dilution.

Report the share of households covering a specified real income target before displacement, including households starting at zero. Repeat under price competition, faster obsolescence and correlated demand shocks. A decline in platform costs or an increase in customer bargaining power could overturn a software-dominance hypothesis.

## Evidence protocol

Identify synthetic, observed and estimated parameters separately. For observations record source, date, sampling frame, currency year and exclusions. For stochastic work publish seeds, generator versions, path counts, quantiles and sensitivity to dependence assumptions. Test accounting identities and boundary cases before interpreting results.

## RE-002 • Fee bargaining

Compare the same machine before and after adding a platform. Both cases retain RE-001's basic software budget. The incremental platform charges the fleet a fee on **all** assisted billed hours and incurs a separate annual delivery cost per robot. The outside option for the incremental platform is zero. No ownership valuation or capital return is inferred.

Let H and A denote baseline and assisted annual billed hours, p customer revenue per hour, f the fee per assisted hour, and C annual platform cost. Incremental billed hours require available demand. The model holds hardware, useful life, wear costs and customer prices constant.

- Fleet change = p(A − H) − fA.
- Platform surplus = fA − C.
- Combined change = p(A − H) − C.

For A > 0, the platform needs at least C/A and the fleet can accept at most p(A − H)/A to preserve its baseline surplus. When the lower bound exceeds the upper, no nonnegative hourly fee satisfies both parties. A negative upper bound signals the fleet would need compensation. At zero assisted hours both bounds are undefined (JSON null). Preserving baseline surplus does not ensure solvency.

The default interval runs from 3/7 to 6/7 USD per hour. Equal bargaining power is not assumed. Observed fees outside the interval could motivate testing switching costs or contractual commitments in RE-003. To estimate causal gains, compare matched shifts with similar demand, record rejected work and measure additional staffing, energy, downtime and replacement costs.
