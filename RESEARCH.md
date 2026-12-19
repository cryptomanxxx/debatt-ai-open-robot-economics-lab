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

RE-001 through RE-015 have initial executable models. Each module must publish inputs, units, timing, outputs and a falsifiable comparison.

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
| RE-011 | Can more billed hours offset a higher cost of capital? | Compare hourly lease floors and minimum hours with fixed or negotiable software fees |
| RE-012 | Can a lower-cost lessor enter and win contracts? | Test customer switching, launch value and the budget for replacement cohorts |
| RE-013 | Does price defence preserve economic profit? | Decompose annual margin losses into price cuts and lost contracts across staggered renewals |
| RE-014 | Can fleet scale offset expensive capital? | Compare hourly floors, surplus and full service under limited demand and staffing steps |
| RE-015 | Can old hardware recover its purchase cost after a technology shock? | Compare monthly exit values and contract lengths under cheaper and faster successors |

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

## RE-003 • Market power

One annual decision, in constant USD per machine. RE-002 supplies gross incremental revenue G before software payments. All platforms deliver the same assisted hours and quality. Assume the fleet can return to unassisted production at no cost. The incumbent avoids its entire incremental delivery cost C if rejected.

The customer can instead take the cheapest binding annual rival bid plus switching expense S. Its maximum incumbent payment M equals the smaller of G and that all-in rival cost, or G alone without rivals. If M is negative even free service would be unattractive. Disagreement yields the fleet max(0, G − M) relative to operating unassisted and the incumbent zero.

For positive assisted hours and M ≥ C, the weighted Nash solution pays the incumbent C + w(M − C). This splits gains above disagreement, with incumbent weight w in [0, 1]. At the endpoints one side takes all incremental gains. Ties favour the incumbent, then unassisted production. Otherwise take the best fallback. A rejected incumbent has no quoted settlement. Rival profit is unknown because its costs are unobserved.

With a $2,000 bid and equal weights, each additional dollar of switching cost raises the incumbent payment by $0.50 until switching costs reach $1,600. No switch occurs in this range. The cost affects bargaining through a weaker alternative. Adding a higher bid changes nothing.

This is a conditional comparison. Bid counts do not estimate market concentration. Offers, bargaining weights and output are exogenous. Multi-year contracts, hidden quality differences, sunk integration costs and strategic entry require separate evidence.

## RE-004 • Fleet diversification

The unit of analysis is a pooled one-year fleet budget in constant USD. Hold RE-001 defaults fixed except for useful life. Run with N robots split into G equal groups (1–200 groups dividing N, up to 1,000,000 robots). A group represents a shared dependency such as a software release. Outages are perfectly correlated within a group and independent across groups. Group count is a scenario assumption, not a count of brands.

Let K follow a binomial distribution with G trials and group outage probability p (--outage). Affected machines lose fraction L (--loss) of normal billed hours. Independently, the entire fleet draws a useful life of two years with probability q (--obsolete), otherwise four. This is a stress on the annual renewal budget, with no additional write-off. A shorter life alone makes this baseline unprofitable.

For each life state and k from 0 to G, compute per-machine surplus S = RE-001 surplus at that life − 21,600 × L × k/G. Weight by the binomial mass and state probability. The code uses rational arithmetic for the deficit test and rounds to floating point for JSON. No sampling seed is needed.

- Shortfall probability = P(S < 0). Exact break-even counts as funded.
- Expected gap per robot = E[max(0, −S)] after pooling, averaged over all years including funded outcomes. Multiply by N for the fleet gap.
- Expected surplus per robot = 5,600 − 21,600 × L × p − 8,750 × q.

Pooling leaves the mean unchanged. With default assumptions the common two-year state puts a 5% floor under shortfall probability. The gap measures uncovered operating and renewal costs, not default probability or investor loss. No emergency reserves, debt, variable costs, contractual compensation, unequal weights or multi-year replacement timing are modelled. Real calibration would require joint downtime records, revenue lost per incident and observed retirement cohorts.

## RE-005 • Household savings

All amounts are constant purchasing-power SEK before taxes and fees. Use nonnegative initial capital, end-of-month saving and monthly target income (each at most 10^15 SEK). Rates are decimal fractions. Annual real total return g lies in (−1, 1] and the assumed annual payout y in [0.000001, 1]. These are numerical limits, not estimates.

Starting at B(0) = initial, apply B(t) = B(t−1) × (1+g)^(1/12) + saving. Returns include reinvested distributions. No extra payout is added to growth. Target capital is 12 × income / y. Compare balances before display rounding, with relative tolerance 10^−80 for the monthly root.

Two counterfactuals share the same history through the cutoff.

1. Continue contributions through the horizon (maximum 1,200 months). Report the first month at or above target including month zero. JSON null means no crossing within this horizon.
2. Stop contributions immediately after the cutoff month's deposit. Report the capital then, implied monthly income B(cutoff) × y / 12 and nonnegative gap against the income target. No withdrawal path is projected. Negative growth can undo an earlier crossing.

Savings and rates are exogenous. No household assets are converted from the USD fleet model. This deterministic benchmark excludes wage dynamics, borrowing, taxes, investment volatility and any guarantee of capital preservation. RE-006 varies displacement dates against this benchmark.

## RE-006 • Automation transition

Each household loses all wage income once, immediately after its final deposit. Treat timing as an external scenario. No further savings, unemployment benefits, pension income, re-employment or asset sales enter the snapshot. Report the first month reaching the target through the loss date and coverage on that date separately. RE-005 supplies the balance, assumed payout and gap using constant purchasing-power SEK.

The demonstration crosses each of three dates with these five pairs of starting capital and monthly saving in SEK. Each combination has weight one.

| Starting capital | Monthly saving |
|---:|---:|
| 0 | 1,000 |
| 0 | 5,000 |
| 50,000 | 10,000 |
| 500,000 | 15,000 |
| 1,000,000 | 20,000 |

Defaults assume 7% annual real total return and 5% annual payout. The design isolates timing between runs. Starting capital and savings vary together across profiles, so comparisons between profiles cannot isolate their individual effects. For a different joint distribution, pass counts and dates explicitly.

```python
from transition import Cohort, transition

cases = [Cohort(count=80, initial=0, saving=3000, month=120),
         Cohort(count=20, initial=500000, saving=10000, month=180)]
print(transition(cases, growth=0.03)["outputs"])
```

Coverage is the share of represented households meeting the target at their respective loss dates. Average the positive part of each income gap using household counts. Surplus in one household cannot offset another household's gap. Divide the same gap sum by the uncovered count for conditional severity (null if all covered). These are event-time comparisons across different dates, not a simultaneous funding requirement. The model does not predict when automation will occur or how long savings will last.

## RE-007 • Wealth distribution

Compare gross robot investment balances in real SEK at one common month. RE-006 observes households at potentially different dates, so this experiment uses RE-005 directly. No displacement, debt, withdrawals or other assets enter this cross-section. Positive balances count as ownership, however small.

| Households | Initial SEK each | Equal monthly SEK | Concentrated monthly SEK |
|---:|---:|---:|---:|
| 10 | 0 | 2,000 | 100 |
| 80 | 100,000 | 2,000 | 500 |
| 10 | 200,000 | 2,000 | 15,900 |

The top group contributes 79.5% of new savings in the concentrated case. This is an imposed stress scenario. The comparison does not estimate feasible household budgets or population inequality. Neither portfolio receives preferential returns. Compare month zero and later months with the same profiles.

For custom cross-sections, call distribution([(count, holdings_per_household), ...]) in wealth.py. Use positive integer counts totalling at most 10^12 and finite nonnegative balances up to 10^300. Tied balances form one group. Sort from lowest to highest. Lorenz points give cumulative population and wealth fractions, with linear interpolation inside groups. Allocate proportional mass at percentile boundaries, including when a group crosses the cutoff.

The population Gini equals one minus twice the trapezoidal area under the Lorenz curve, without a sample correction. The median averages the two central ranks for even populations. If total wealth is zero, shares of wealth, Lorenz coordinates and Gini are undefined (null). Participation, mean and median remain zero. The chart always uses the default experiment.

## RE-008 • Aggregate demand

This partial-equilibrium experiment represents consumption with a single composite good. All amounts are monthly SEK for the 100 synthetic households together. The wage-only benchmark holds robot productivity fixed so that changes in required robot hours isolate the demand channel. It is not a pre-automation production technology.

1. Choose RE-007 month and growth (defaults 180 and 0.07). Take the top 10% share s of robot assets for each savings profile. All claims receive proportional dividends. Equal saving need not imply equal ownership.
2. Transfer D = shift × wages from wages to distributed profit. Assume full distribution and unchanged household income W = 3,000,000. The default shift is 20%. No extra dividends are added to W. Payout feasibility is exogenous, independent of the RE-005 income target.
3. At base prices, household spending C = (W − D) × wage_mpc + D × [(1 − s) × lower_mpc + s × top_mpc]. These constant spending fractions apply to wage income (90%), dividends of the bottom 90% by robot holdings (90%) and dividends of the top 10% (50%). With no intercept they also act as marginal propensities to consume. Remaining income is saved.
4. Monthly orders Q = (C / P) × r^(−e) + other / P. Base price P is SEK 100 per unit. Other buyers order a fixed volume worth SEK 300,000 at base prices. Only household volumes respond to price ratio r (new price divided by P) and elasticity magnitude e. Both default to 1. The all-wage comparator always uses r = 1. The reported base-price spending and demand precede the price response. At e other than 1 the response can change actual expenditure without a household budget constraint.
5. Divide Q by 20 accepted units per robot hour. Orders and hours are continuous requirements, with no inventories or capacity limits.

At fixed prices, the spending difference between the two savings profiles equals D times the change in s times (top_mpc − lower_mpc). Thus a negative effect is conditional on the spending assumptions. The comparison does not estimate those propensities. No investment response to savings, government feedback, trade, subsequent wage rounds or market clearing is modelled.

CLI ranges are [0,1] for spending and transfer fractions, [0,10^15] for wages and other demand, [0.01,10^9] for base price and productivity, [0.1,10] for the price ratio and [0,5] for elasticity. Month and growth follow RE-005. Bounds are computational choices.

## RE-009 • Equal-budget policy comparison

Use the RE-008 default monthly transfer of SEK 600,000 as an exogenous distributable flow after operating and renewal costs. Alternative policies divert some or all of the private dividend stream. Every krona allocated elsewhere reduces the initial owners' payout one for one. The five scenarios are mutually exclusive. No extra government funds or debt are assumed.

Hold initial entitlements fixed at the RE-007 concentrated year-15 top-decile share. For this two-group approximation divide each group's claims equally within it. Twenty of the lower 90 households have lost work. Displacement status determines employee eligibility only. It does not change spending rates or other income in this experiment.

- Private ownership pays cash proportional to initial claims. Each household invests the unspent part privately.
- Employee ownership buys equal new shares for displaced households only.
- The citizen fund buys equal beneficial claims for all households. Attributed balances are not liquid individual accounts.
- Universal basic income pays equal cash per household. This is a household-level proxy with no means test.
- The hybrid splits the flow between universal cash and citizen fund shares. The cash fraction ranges from zero to one.

For monthly cash C, equity allocation E and spending propensity m, immediate consumption is mC. Monthly investment is E + (1 − m)C. Sum consumption and investment across households to recover the budget. The lower 90 spend 90% of cash and the top ten spend 50% by assumption. Equalising these propensities removes the private versus universal spending gap.

All investments receive the same assumed 3% annual real total return via RE-005 end-of-month contributions. Returns are reinvested and do not augment the next distributable flow. Use RE-007 to measure only newly accumulated assets. The resulting Gini excludes prior balances. A high Gini can reflect deliberate targeting of displaced workers. It cannot rank welfare or measure total inequality.

Run for 1–1,200 months with 1–90 displaced households and monthly budget from zero to 10^12 SEK. Growth follows RE-005. JSON per_household rows report monthly cash, equity, spending and saving plus terminal holdings for one household in each group. No liquidation, taxation, administrative costs, endogenous production, labour supply or price feedback is included. This accounting comparison cannot identify an optimal policy or prove a sustainable payout.

## RE-010 • Integrated economy

### Scope and timing

An annual deterministic model with two internally homogeneous household cohorts (90 workers and 10 software rent recipients) and one consolidated production enterprise. All monetary values are constant SEK. Output is one composite consumption good at SEK 100 per accepted unit. There is no banking, debt, public sector, trade, inflation or general equilibrium. Households own the entire enterprise. Cash is held in three accounts: SEK 30m by the workers, SEK 10m by the top group and SEK 10m by the firm. Initial past incomes are SEK 30m and 5m. The initial top-group share of enterprise claims is the RE-007 concentrated top-decile share at year 15 (61.2%); this is an illustrative ownership parameter, not a transfer of those earlier SEK balance sheets.

Each year proceeds in this order.

1. Household orders are funded by opening cash. Each group spends at most its cash, using its propensity (defaults 90% and 50%) times last year's income plus a 10% draw on opening cash as its spending target. This is a reduced-form spending rule, with no simultaneous multiplier or credit.
2. Robots serve demand first if their projected full unit cost is lower than human unit cost. Robot productive capacity is opening installed units × 3,600 hours × productivity. A specified outage year reduces effective capacity by the outage fraction. Humans supply residual orders up to 90 × 1,800 hours × 5 units/hour at SEK 250/hour. Production is sold up to capacity and planned purchases are rationed proportionally. There are no inventories. Receipts fund production wages and SEK 60/hour robot service income for workers. Incremental software rent defaults to SEK 20/hour, paid entirely to the top group as pure net income.
3. Retire a fraction 1/life of the opening robot stock and depreciate the same fraction of its historical book value. No salvage. This is geometric retirement, unlike the straight-line single-machine budget in RE-001. Installed replacement cost starts at SEK 350,000 and falls 5% per year. Productivity starts at 20 units/hour and rises 3% per year for all surviving machines, including old ones. Thus firmware-like upgrades are assumed free. Current cost and productivity are used for next-period planning as well.
4. Desired robot capacity equals current fulfilled orders divided by current robot annual output. Invest in the positive gap from surviving capacity at the adoption fraction (default 50%), subject to economic viability and cash. Investment is paid in full to workers as robot manufacturing income and capitalised on the firm's balance sheet. New units enter next year's production. This deliberately simplifies the capital goods sector. Manufacturing and service hours are not limited by the direct production labour constraint. When investment cannot finance replacement the fleet can shrink.
5. The firm distributes up to positive accounting profit and remaining cash after investment. It may pay dividends despite a future renewal shortfall. No separate guaranteed reserve is included. Each year an optional grant transfers a fraction of the top group's existing claims to workers without compensation; the share is then used for distributions and valuation. An optional cash transfer diverts a fraction of dividends into equal payments per household. The remaining dividend follows ownership. These are imposed transfer rules, not voluntary equity purchases. They differ from RE-009's locked contributions.
6. Household cash changes by received income minus consumption. Record book wealth as cash plus the pro-rata claim on firm cash and depreciated robot assets. RE-007 computes the Gini and top decile of the resulting wealth distribution, with re-ranking allowed. Top claim share always refers to the original ten-household cohort. Next period demand responds to new household income and cash.

### Accounting checks

The money stock F + H_worker + H_top is invariant. The firm's cash change equals sales less wages, service payments, rent, capex and dividends. Book capital changes by capex less depreciation. Firm accounting profit equals sales less production wages, service, rent and depreciation. Thus change in firm cash equals profit plus depreciation less investment and dividends. Household cash changes by all recognised receipts less fulfilled purchases. Total household wealth equals total money plus robot book value because households own the firm. Grants transfer claims but create no money. Cash transfers redistribute dividends once. Model output contains annual flows, stocks and the money identity residual. The tests verify each balance and the production and demand constraints over a parameter grid.

### Relation to the research programme

RE-001 economics and renewal motivate the viability check and capacity replacement. RE-002 and RE-003 motivate the adjustable software rent; negotiated fees are exogenous here and market power is not solved dynamically. RE-004 motivates the common outage scenario and adjustable retirement rate. RE-005/006 motivate the difference between cash-saving and labour income loss; no individual displacement dates or separately compounded financial portfolios enter this model. RE-007 supplies the initial claim share and inequality metrics. RE-008's spending mechanism becomes an annual feedback loop. RE-009 motivates the share and cash allocation experiments. This is an initial integrated prototype, not a literal coupling of all earlier model outputs.

### Interpretation

The share-grant scenario mechanically shifts ownership over thirty years: 10% of remaining top claims transferred annually leaves 2.6% with that group. The transfer and grant policies disregard implementation costs, taxes, political constraints and endogenous responses by suppliers. A comparison of year-30 sales alone cannot rank welfare, predict unemployment or estimate sustainable returns. The model omits scarce manufacturing inputs, software delivery costs, trade, other investments, fixed maintenance and price competition. Results are especially sensitive to the saving and spending rules, initial cash, productivity and the fixed-price assumption. No empirical calibration is claimed.

Parameter limits (years 1–60, hardware decline 0–30%, productivity growth 0–20%, life 1–10 years, software rent 0–200 SEK/hour, adoption and other fractions 0–1) are numerical scenario bounds. An outage year of zero disables the disruption. All runs are deterministic and require no sampling seed.

## RE-011 • Cost of capital and robot leasing

### Controlled comparison

Two lessors offer equivalent accepted work. The rival sets a benchmark equal to its own level hourly cost. Hold equipment, service quality, life, resale and annual operating spending fixed. Change each lessor's required return and billed hours independently. An incremental platform fee applies only to the focal lessor. More hours assume both customer demand and physical availability. Neither follows automatically from installing software.

All flows use constant USD per machine before taxes. The annual rates are assumed effective real opportunity costs of capital for the whole project. Financing structure, loan payments, investor distributions and accounting profit lie outside the model. The two rates illustrate a hypothetical difference and have no association with specific institutions.

### Level annual payments

Pay installed cost K at date zero. Receive identical net operating cash flows at each year-end for n years and net resale S at the end of year n. A level annual capital charge A makes discounted receipts including resale equal K.

- For r > 0, A(r) = [K(1+r)^n − S] r / [(1+r)^n − 1].
- At r = 0, A(0) = (K − S)/n.
- Annual cost B = A(r) + F, where F is fixed operating spending including basic software. A replaces the RE-001 renewal provision. Adding depreciation, principal or interest again would double count capital.
- The rival price P = [A(rival rate) + F] / rival hours. The focal floor equals B/H + f for H annual billed hours and incremental fee f per billed hour.

When r and S are zero, the focal floor reproduces RE-001 for the same hours and fee. The tests also discount the implied annual receipts and terminal resale independently.

### Two distinct contracts

1. **Given fee.** At price P the focal lessor has annual economic margin (P − f)H − B. If P > f, the exact threshold is B/(P − f). Round up once for whole hours. If P ≤ f, the threshold and extra hours are null. A finite threshold above the focal capacity is reported even though it cannot be reached. A zero fee represents a baseline with no additional platform payment.
2. **Negotiable fee.** Assume an additional platform can deliver H hours for annual cost C, with zero required surplus above C. The platform needs at least C/H. The lessor can afford at most P − B/H, which may be negative. A nonnegative mutually viable fee exists exactly when PH ≥ B + C. Thus the joint minimum is the ceiling of (B + C)/P, independent of the quoted fee. The platform payment is an internal transfer. This second calculation uses the RE-002 cost assumption and does not determine the negotiated price.

At 4,200 hours the RE-002 $0.60 fee generates $720 above the platform's $1,800 cost. At the RE-011 rival price and 10% focal return, the lessor falls short by $1,103.97. Combined, they lack $383.97. This explains how the same service that creates gains at the RE-002 price can fail to cover both parties' requirements at a competing price.

### Domain and interpretation

Use whole years (1–100), whole annual hours (1–8,760), and a focal capacity limit at least as large as focal hours and at most 8,760. Rates range from 0 to 1. Dollar inputs range from 0 to 10^12, installed cost is positive, resale cannot exceed cost and full resale requires positive fixed spending to keep price floors positive. These are scenario bounds. The calculation uses decimal representations of parsed inputs as rational numbers before rounding up. JSON reports fractional outputs as floating-point values.

The comparison measures the price advantage conditional on the supplied rates. It cannot establish how quickly a new lessor enters, whether a customer receives the full saving, or whether excess returns disappear over time. Changes in wear, idle demand, credit losses, contract duration, switching costs and quality could change the result. Testing market entry would require observations of competing quotes, comparable terms, realised utilisation, residual proceeds and risk-adjusted financing costs over time.

## RE-012 • Institutional capital and market entry

### Question and timing

Is a lower financing hurdle sufficient for an institutional lessor to launch? Compare an announced offer with staying out. Both suppliers deliver identical work for H billed hours per robot per year. Investment opportunities, discount rates and contract performance are deterministic. All prices and cash flows use real USD before tax. The designation “institutional” refers to assumed access to capital. No data from particular firms enter the experiment.

Start with N one-robot customers at the incumbent. Exactly N/T contracts expire at the beginning of each year. Each new agreement runs for T years, equal to hardware life. Old equipment has zero terminal value. The entrant waits D full years, then decides once whether to launch and bid in every remaining tender through year Y. There is no option to defer again. Payments occur at year-end. Capital purchases and switching take place at contract start.

### Price and participation

Use the RE-011 annual capital charge A with installed cost K and zero resale. Operating spending F includes basic software. Defaults match RE-011 ($35,000 installed, $7,250 annual spending, 3,600 billed hours, four years). Each provider has an effective annual real required return. The incumbent quotes I = (F + Aᵢ)/H + markup, including on initial contracts. The entrant's floor E = (F + Aₑ)/H + entrant_fee. Markup and extra fee use USD per billed hour. The default markup and fee are zero, isolating capital costs.

For a positive gap g = I − E the entrant offers P = I − s·g, passing a fixed share s of the gap to customers. The quote remains constant for all vintages. Let a(r) be the sum of (1+r)^(−j) for j from 1 to T. This factor equals T at zero rates.

- A new customer accepts only if s·g·H·a(customer rate) exceeds the one-time switching expense S. Previously won customers renew at the same price without another switching charge.
- Annual equipment budget B buys up to q = min(N/T, floor(B/K)) machines. Unused budget expires. Setup cost L comes from a separate budget. Equal-sized cohorts and constant q imply q new customers per active year for T years. Each subsequent cohort consists of q renewals and all q purchases are replacements. Active fleet in launch year number u is q·min(u,T).
- A signed contract contributes (1−s)·g·H·a(entrant rate) in present value on its award date. Equivalently, discount the annual net operating receipts and subtract K once. This equivalence is tested directly.
- At launch, weight W equals q times the sum of (1+entrant rate)^(−j) from j = 0 through Y−D−1. When customers would switch, the present value before setup is W·(1−s)·g·H·a(entrant rate). The entrant launches only if this exceeds L. The decision includes the entire contracted tail, with no additional awards beyond Y. Values are measured at launch, so different delays change both the valuation date and the available awards.

For positive g and W, a mutually viable offer must satisfy both strict bounds

```text
S / [g H a(customer rate)] < s < 1 − L / [W g H a(entrant rate)].
```

If no such s exists the reported endpoints are null. The program tests the supplied offer even when another offer could work. Exact rational arithmetic on decimal representations of parsed inputs determines ties. Displayed bounds are rounded.

### Measurement and limits

The simulation reports the launch decision, prices, first strict majority, equipment purchases and active market shares. With no entry, realised entrant NPV and customer savings are zero. Potential launch NPV is null if there are no eligible awards. The maximum setup expense at break-even is reported as zero in that case. Annual incumbent economic margin equals markup times retained hours, conditional on the level cost assumption.

The annual average hourly price excludes switching outlays. Customer savings subtract switching expense once per new customer and sum undiscounted flows in years 1 through Y only. The first year can show a cash loss even when discounted full-contract savings are positive. These window totals and launch NPV have different time bases and cannot be added.

Bounds are 1–60 tender years, 0–60 years of delay, 1–20 years per contract, up to 10 million customers evenly divisible into positive cohorts and 1–8,760 billed hours. Rates and pass-through are fractions in [0,1]. Monetary inputs range from zero to 10^12 with installed cost at least $1.

Fixed demand, guaranteed renewals of won contracts, homogeneous customers, constant annual budgets and an incumbent that never changes price drive the projected shares. Neither market entry dates nor financing costs are estimated. A budget increase, customer heterogeneity, further entrants or competitive repricing could change the result. Empirical tests would need contract vintages, matched bids, switching expenses, capital commitments and actual replacement spending.

## RE-013 • Price competition and margin compression

### Controlled experiment

Keep the RE-012 equipment costs, required returns, staggered four-year agreements, hours and budget. The challenger evaluates launch at the beginning of year one. Add a $0.60 per hour incumbent markup to make a positive price response possible. The markup accrues to the incumbent. A separate optional entrant fee raises the entrant's cost. With zero response the results reproduce RE-012 at the same markup and zero delay. With zero markup there is no scope to cut prices under the cost floor rule.

### Tender sequence

Let C and E denote the incumbent and entrant hourly floors from RE-011, inclusive of operating costs, capital recovery and any entrant fee. The starting quote I₀ = C + markup applies to all legacy contracts. All firms know the response rules and future opportunities. First compute a hypothetical path assuming launch.

1. For I₀ > E the entrant quotes Pₜ = R − s(R − E), where s is pass-through and R is the previous incumbent quote. The hold-bid option fixes R at I₀. If I₀ ≤ E there is no cost advantage at the initial price.
2. The incumbent sets Iₜ = max(C, Iₜ₋₁ − d(Iₜ₋₁ − Pₜ)). The response d runs from 0 to 1. This quote applies to all incumbent contracts awarded this year, including customers beyond the entrant's capacity. Quotes can move even if no customer switches in that tender.
3. Each year N/T contracts expire. A departing incumbent customer gains (Iₜ − Pₜ)H times the customer annuity factor from RE-012, less the upfront switching cost. A strictly positive gain fills all entrant slots q = min(N/T, floor(annual budget / installed cost)). Otherwise only expiring entrant customers renew. Because Pₜ ≤ Iₜ under either rule, those customers have no cheaper incumbent offer. Ties keep the current supplier. Replacement units use the same budget as acquisitions.
4. At launch, each year's awards contribute the number won times (Pₜ − E)H times the entrant annuity factor, discounted back by (1 + entrant rate)^(t−1) in the denominator. This includes payments after the final tender year for signed contracts. A first award later than year one is possible. The setup expense is still due at the start of year one. Launch requires a strictly positive net present value after setup.
5. Without launch, all actual prices remain at I₀. No equipment purchases by the challenger, setup payments, switching costs or savings occur. Conditional contract PV retains the value before setup in the hypothetical tender path. A credible response may deter entry without any realised cut. This depends on the assumed commitment and timing.

### Reading the accounts

The active book has T cohorts. Only the expiring cohort changes supplier or price each year. Each row aggregates annual revenue at signed rates. Average hourly price excludes switching outlays. Savings subtract those outlays once for newly acquired customers and compare with continued service at I₀. All annual and window totals use undiscounted real USD. The separate launch calculation discounts complete contracts.

Let M be the incumbent markup, n its retained units, H hours per machine, and V the sum of hourly prices across those units. Starting annual surplus is NHM. Current annual surplus is H(V − nC). The reduction splits exactly into

- Lost volume at original markup = (N − n)HM.
- Price reductions on retained business = H(nI₀ − V).

A zero surplus means that the model covers operating costs and the required return on capital. Margin per billed hour is null for a supplier with no active contracts. Entrant annual surplus excludes the one-time setup cost, which enters the launch decision once. These measures cannot establish an equity return.

In the default path the incumbent quotes its floor in year four. Higher-priced legacy agreements keep total incumbent surplus positive through year six. With a $2,600 switching expense the same price rule retains 850 customers by year twelve, yet the margin per retained hour still reaches zero. The entrant's annual surplus in year twelve is about $104,949 in that case, compared with $419,798 with free switching.

### Limits

The price rules describe conditional strategies. Neither firm solves for an optimal bid. The model fixes quality, aggregate demand, cost of capital and budgets. It omits bid preparation and standby costs, changes in technology, further entrants and customer heterogeneity. Exact ties favour the current supplier, so very small discounts can attract buyers when switching is free. No empirical claim about the speed or inevitability of margin compression follows.

Use the RE-012 input bounds with no delay. Response and pass-through lie in [0,1]. For repeated price updates, rational representations of the parsed decimal inputs must have denominators no larger than 10^12. Calculations compare exact fractions before converting output to JSON numbers.

## RE-014 • Economies of scale in robot fleets

### Research design

Evaluate each fleet as a separate investment opportunity facing the same market. The counterfactuals separate an advantage due to size from an advantage due to funding. Neither firm takes orders from the other in this experiment. The RE-013 bidding process is held outside the model. Demand is an annual ceiling on accepted billed hours at an exogenous price. The operator can leave orders unfilled without penalty, except in the full-service comparison.

### Costs and timing

Use the RE-011 annual end-of-year capital charge A for a single list-price robot, a four-year life and no resale. Apply a discount d only to units after the procurement threshold Q. For a fleet of n units, list-price equivalents are W(n) = n − d·max(0,n − Q). Installed capital equals list price times W(n). The design assumes a single purchase, identical machines and unchanged terms throughout useful life.

At 100 units annual operating costs reproduce the RE-001 and RE-011 baseline. The following split is illustrative. It replaces the $7,250 baseline once.

| Operating cost | Annual cost rule | At 100 units per robot |
|---|---:|---:|
| Routine service, utilities, insurance and basic software | $5,000 per robot | $5,000 |
| Shared management and infrastructure | $150,000 per fleet | $1,500 |
| Service teams | $75,000 per started block of 100 | $750 |

The per-robot component allocates $2,750 to service, $1,250 to utilities and insurance and $1,000 to software. The service team and shared budget account for the remainder of the original service and management totals. At 101 machines the operator adds a second team even if only one machine needs it.

- Annual cost C(n) = A·W(n) + base·n + shared + team_cost·ceil(n/team_size).
- Billed hours B(n) = min(demand, n·hours). Utilisation is B(n)/(n·hours).
- The price floor is C(n)/B(n) when sales are positive. Economic surplus equals price·B(n) − C(n). Capital recovery includes the required return. No additional interest or depreciation is charged.

### Choosing a fleet

Enumerate every integer size from 1 to the search limit. Report the lowest hourly cost, highest strictly positive annual surplus and least annual cost that serves the entire positive demand. Smaller fleets win exact ties. The first feasible size minimises cost for full coverage because installed capital is strictly increasing and operating spending never declines. No launch earns zero and avoids all costs. If no investment improves on that option, the profitable choice is null. A null full-service choice indicates insufficient capacity within the search or zero demand. At zero demand, an installed fleet still incurs costs and all unit prices are undefined.

### Measuring the financing disadvantage

The benchmark uses a reference fleet of r machines at the rival rate. A second comparison gives the rival the selected fleet size n at that same rival rate. Both receive the same operating and procurement terms. The benchmark is a unit price at its own realised volume. It need not serve the full market.

The five components of the hourly price difference sum to the selected floor less the reference rival floor. First compare both designs at full utilisation H per robot. Change the rate at size r, then change size at the focal rate. This order assigns the interaction between finance and purchasing to procurement.

1. Financing equals the difference in annual capital charges per list-price machine times W(r)/(rH).
2. Procurement equals the focal annual charge times [W(n)/n − W(r)/r] divided by H.
3. Shared overhead equals shared·(1/n − 1/r)/H.
4. Staffing equals the change in teams per robot times team cost divided by H.
5. Idle capacity equals the difference between the two fleets' underutilisation penalties. Each penalty equals its actual hourly floor less its own full-use floor. Per-robot operating costs cancel at full utilisation.

At the defaults these terms are +$0.3887, −$0.2760, −$0.3750, $0 and +$0.2196/h, respectively. Their unrounded sum is about −$0.0428/h. The minimum whole hours needed to match the reference price P are ceil(C(n)/P), holding P fixed. If the threshold exceeds capacity, extra demand alone cannot close the gap. The benchmark itself can change when varying demand. Inclusive competitive ranges list every size whose actual hourly cost is at most P. Staffing steps can split the range. With both rates at 4%, the default search returns 100 alone and 124–1,098.

### Domain and limits

Whole-number bounds are 1–20,000 robots for reference and search limit, selected size within the search, 1–20,000 robots per team, a discount threshold of 0–20,000, 1–8,760 hours per robot, 0–10^12 annual demand hours and 1–100 years of life. Rates lie in [0,1] and the discount lies in [0,1). Dollar inputs are nonnegative up to 10^12 with installed list price at least $1. Decimal inputs use rational denominators up to 10^12. The reference fleet can lie outside the search. All rankings apply only to the searched sizes.

The discount, staffing rule, sales ceiling and shared expenses are hypotheses. No endogenous demand, geographic frictions, variable wear, queues, downtime correlation or gradual fleet expansion is modelled. Empirical work would need matched quotes by order size, service staffing and paid utilisation by location. The output cannot establish a lasting competitive advantage.

## RE-015 • Hardware deflation and asset obsolescence

### Scope and timing

An owner pays K at month zero. One robot can work for M = 12 × life months. The market learns of a more efficient machine immediately after the operating payment for month S. Shock month zero means immediately after purchase. The original owner must honour a fixed-price service agreement through month L measured from purchase. Before the shock, even an unprotected owner receives the original hourly price. The first permitted sale is after month R = max(S,L). The first repriced operating receipt would arrive one month later. No original robot is purchased a second time. The successor supplies a competitive cost benchmark. Replacement investment and redeployment are outside this model.

### Price transmission

Measure accepted work in units equal to one hour of the original machine's output. Let h be annual hours divided by 12, g the successor's productivity multiple and r the annual effective real required return. Use month-end discount factors D(t) = (1+r)^(−t/12) and A(m) = sum of D(t) from t = 1 to m, with A(0) = 0. At zero interest A(m) = m. Purchases are up front and all operating receipts and spending settle monthly. Monthly receipts arrive earlier than in RE-011's annual model, so the implied floor differs.

- Original floor U = (K/A(M) + fixed/12)/h.
- Successor floor V = (new_cost/A(M) + new_fixed/12)/(g·h).
- Market rate after release P₁ = P₀ · [1 − pass_through · max(0, 1 − V/U)].

Both cost benchmarks assume a complete new operating life, identical funding terms and zero terminal value. The price rule transfers a fraction of the proportional decline in cost per unit of work. It caps the price at P₀ when the new machine costs more per unit. Full transmission retains the original price-to-cost ratio. The model assumes enough demand to use the extra output. The original machine still supplies h units per month. Quantity losses, changing risk premiums and competitive repricing strategies would require separate scenarios.

### Sale, continuation and capital recovery

Define monthly operating cash C₀ = h·P₀ − fixed/12 and C₁ = h·P₁ − fixed/12. At shock month S the owner receives a hypothetical net resale quote B. The quote declines linearly to zero at retirement. At any permitted exit m < M, sale proceeds are B·(M−m)/(M−S). At M proceeds are zero, including when S = M. Sale and final operating cash occur at the same date. A zero quote permits costless retirement. Resale assumptions are independent of successor costs.

For a contract of length L and exit m from R through M, purchase-date net present value is

```text
NPV(L,m) = −K + C₀ A(R) + C₁ [A(m) − A(R)] + sale(m) D(m).
```

The algorithm scans exit dates backwards. For each release date the relative value of two later exits depends only on cash after release. Retain the best later exit unless immediate sale improves NPV by more than 10^−18 USD. Equal values favour longer service. Compare the selected path with forced operation through M and with an unchanged price through M and zero resale. The loss versus that baseline includes any resale benefit and may be negative. Dividing this loss by D(S) expresses the change in remaining value at the shock date since all prior cash flows coincide. This measures a change in discounted cash flows. Accounting impairment and market resale quotes require separate evidence.

Net cash sums all operating cash and sale proceeds less K without discounting. Capital recovery requires nonnegative net cash on the NPV-maximising path. The return hurdle requires nonnegative NPV. Values within 10^−18 USD of zero are treated as zero for these decisions. No depreciation or reserve is deducted again. The ledger reports the purchase as a positive outlay to subtract. The complete sweep reports the earliest qualifying lock length for each test, or null if none qualifies. These lengths are contract choices at purchase. A value of zero means no protection is needed. Earlier sale options can make longer locks costly, so the model checks each length independently.

### Sensitivity and interpretation

| Combined shock, months protected | Exit month | Sale proceeds | Net cash | NPV |
|---:|---:|---:|---:|---:|
| 0 | 18 | $3,500 | −$9,975 | −$11,989 |
| 24 | 24 | $2,800 | −$3,500 | −$6,659 |
| 28 | 28 | $2,333 | +$817 | −$3,230 |
| 31 | 31 | $1,983 | +$4,054 | −$720 |
| 32 | 32 | $1,867 | +$5,133 | +$105 |
| 36 | 36 | $1,400 | +$9,450 | +$3,346 |
| 48 | 48 | $0 | +$22,400 | +$12,537 |

At 50% pass-through the market rate is $3.92 per unit. With no price protection the old machine operates through month 48 and misses the hurdle by $1,876 in present value. A 22-month lock meets the hurdle under this scenario. The comparison holds the contracted price and volume fixed across durations. A longer contract may require a concession or expose the owner to default. These thresholds have no universal interpretation.

Use whole years from 1 to 50, whole hours from 1 to 8,760 per year, and whole shock and lock dates from 0 to M. Annual discount rates and pass-through are fractions in [0,1]. Installed costs and productivity range from 1 to 10^12, other monetary inputs from 0 to 10^12. Calculations use 50-digit decimal arithmetic before JSON conversion. All assumptions are synthetic and deterministic. Calibration would require evidence on billed output, rental repricing, contract enforcement, successor costs and actual resale offers by age.
