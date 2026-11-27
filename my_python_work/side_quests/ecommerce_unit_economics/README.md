# Ecommerce Unit Economics

A browser-only side quest based on the supplied UAE ecommerce calculator
screenshots. The existing Python `ecommerce_profit_calculator` is unchanged.

## Open

Open [index.html](index.html). No install, server, API key or database is needed.
Use the A-G menu to select an expense group. Sliders and numeric fields both
update the financial summary and complete breakdown immediately. Reset restores
the screenshot's base case; Improved scenario loads an illustrative alternative,
not an optimized or recommended business plan. Values reset when the page reloads.

The base case rounds to **AED -6.75 contribution per order**, **AED -1,175
monthly operating result**, **AED 13.25 break-even CAC**, and **-10.4% margin**.
The supplier price starts at 9.33 per piece; other landed items start at zero.
The original AED 20 CAC is now the Meta allowance, AED 3 packing is labour,
and AED 500 overhead is other fixed expenses. These are components, not extra
aggregate totals added on top of the itemized inputs. Calculation uses full precision;
displayed breakdown lines are rounded and may differ by a cent when summed.

## Complete Cost Checklist

| Group | Itemized inputs |
| --- | --- |
| A - Product | Supplier purchase price, international freight/insurance, customs/clearance, non-recoverable import VAT, inspection, branding/labels/product packaging, damaged stock/defect allowance. All are per piece. Selling price, discount and customer delivery remain per order. |
| B - Fulfilment | Delivery, picking/packing labour, shipping materials, variable storage, remote-area and oversized allowances, other surcharges, monthly fulfilment minimum. |
| C - Marketing | Meta, TikTok, Google, UGC creators, creator samples/shipping, influencer commissions, affiliate commissions, agency fees and creative production. Each is an expected AED allowance per dispatched order. Customer discount is entered once in A. |
| D - Payments | COD/BNPL order shares; card percentage/fixed fees; blended platform fee; COD fee; BNPL percentage/fixed fees; conversion share/rate; chargeback rate and dispute fee. |
| E - Returns | Refunds, other failed deliveries, COD refusal rate, return shipping, failure/refusal handling, RTO charges, inventory recovery for each return outcome, warranty/replacement rate, replacement products and shipping. |
| F - Fixed | Monthly orders, Shopify, apps/software, domain, business license, accounting, salaries/support, fixed warehouse, bank charges, insurance, other fixed and variable expenses. Domain/license/insurance are annual amounts divided by 12. |
| G - Tax reserve | Optional assumed effective percentage on positive monthly operating result. Default zero; not an actual corporate-tax calculation. |

Itemized cost totals show landed cost per piece, total paid advertising per order,
and monthly fixed expenses. Expand the monthly breakdown to inspect each fixed
component. Existing per-order results and the chart use these same inputs.

Enter each underlying cost only once: product packaging is distinct from a
shipping carton; variable storage is distinct from a fixed warehouse retainer.
Avoid entering a monthly creator/agency expense again in fixed overhead if you
already included its per-order allowance. Recoverable import VAT is not a cost
input here; the import field is a manually entered non-recoverable allowance.

## Visual Breakdown

The live stacked bar includes VAT allowance, refunded/failed/COD-refusal/chargeback
revenue, product, fulfilment, return logistics, warranty, payment fees, paid ads,
other marketing, other variable costs, fixed overhead, minimum shortfall, tax
reserve, and any gain after the reserve.
The legend gives exact rounded AED amounts per dispatched order, including zero
categories. Hover a segment for its amount. The summary separately reports the
monthly pre-reserve result, tax reserve, and result after reserve.

For a profitable case the bar totals checkout revenue, including the gain. For
a loss-making case it totals deductions plus expenses; a dark marker shows where
checkout revenue ends, and the shortfall is listed separately. Loss is not added
as another expense. Revenue deductions are separated from operating expenses;
the visual's result includes fixed allocations and tax reserve and therefore differs
from contribution per order. At zero monthly orders, per-order allocations are
undefined, so this chart is hidden. Invalid inputs also hide it until corrected.

## Understand the Numbers

The collapsible **Understand the numbers** section updates with the current
inputs. It traces checkout to retained revenue, variable expenses, contribution,
fixed allocations, and result after the optional tax reserve. The monthly
explanation uses the selected order volume, not a fixed 100-order example.
Invalid inputs hide this section rather than leaving an outdated explanation.

The sensitivity table substitutes combined Meta/TikTok/Google spend of AED
0, 5, 10, 15, 20 and 30 per dispatched order, plus the current budget and exact
variable-cost break-even budget when non-negative. Rows are sorted and duplicate
budgets removed. It does not change the inputs. All other costs stay in place,
including creators, samples, commissions, agency and creative allowances.
Each row recalculates contribution, monthly fixed costs, minimum shortfall,
and the optional tax reserve. It is a comparison, not an achievable-CAC forecast.

### Reading the Results

- **Contribution** is what remains after variable expenses. Positive contribution
  can still produce a monthly loss when fixed expenses are not covered.
- **Operating result** also deducts fixed expenses and any minimum-billing
  shortfall. **Result after reserve** deducts only the illustrative tax allowance;
  it is not a statutory after-tax profit calculation.
- **Variable-cost break-even advertising** makes contribution zero. In the base
  case that still leaves the AED 500 monthly fixed expense uncovered. A negative
  threshold means no non-negative paid-ad budget can reach variable-cost break-even.
- A zero paid-ad budget does not remove creator/agency costs or make organic
  acquisition free. Actual acquisition rates are not predicted by this model.
- Amounts are displayed rounded, while threshold scenarios use full precision.
  At zero monthly orders, per-order fixed allocations are N/A and monthly fixed
  charges still apply; changing the hypothetical ad budget does not change them.
- Economic profit is not cash on hand. Stock purchases, supplier credit, payment
  settlements and tax/payment timing need a separate cash-flow model.

## Model Assumptions

These are explicit modelling choices inferred from the screenshots, not a claim
to have their original source code or a provider's actual billing rules.
All amounts are AED and rates are editable assumptions, not verified tax rates.

```text
checkout = bundle price - discount + customer delivery charge
net before losses = checkout / (1 + VAT allowance rate)
COD refusal rate across all dispatches = COD order share * COD refusal rate
retained revenue = net before losses *
    (1 - refund rate - failed rate - COD refusal rate - chargeback rate)
landed cost = supplier + freight + customs + import VAT + inspection + branding + defects
product cost = pieces * landed cost *
    (1 - refund rate * returned recovery - failed rate * failed recovery
       - COD refusal rate * COD inventory recovery)
contribution = retained revenue - all variable expenses, including marketing
break-even paid advertising = contribution + Meta + TikTok + Google
contribution margin = contribution / retained revenue
monthly result = contribution * dispatched orders - fixed overhead - minimum shortfall
tax reserve = max(0, monthly result) * assumed effective rate
after-reserve result = monthly result - tax reserve
```

- Bundle price and customer delivery are VAT-inclusive in this simplified model.
  The VAT line is an allowance, not a tax return: input VAT, credit notes,
  jurisdiction rules and actual provider taxes are not modelled. Import VAT is
  a manually supplied cost allowance, not an automated customs calculation.
  Do not use this as a compliance calculator.
- Refunds, other failures, COD refusals and chargebacks are mutually exclusive
  revenue-loss outcomes. Their combined share of all dispatches cannot exceed
  100%. Each loses full net checkout revenue, including customer delivery.
  COD refusals are a subset of COD dispatches, not another all-order percentage.
  Do not count them again under other failures. Warranty rates are independent
  incremental claims and do not deduct revenue a second time.
- Recovered inventory reduces expected product cost; it is not extra cash revenue.
  Unrecovered returned value already includes damaged/unsellable returned products;
  do not add that same loss again to the upstream stock-defect allowance.
- COD and BNPL shares cannot exceed 100% together. Card share is the remainder.
  Gateway fees apply only to card dispatches, BNPL fees only to BNPL dispatches,
  and COD handling only to COD dispatches. Fee bases are original VAT-inclusive
  checkout amounts, with fees assumed non-refundable. This dispatch-based fee
  allowance does not model collection/success-only billing; adapt it to your
  contract. Platform fees are an effective blended rate on every checkout.
- FX cost = checkout * conversion share * conversion rate. Chargeback revenue
  loss is separate from its expected dispute fee; original fees remain charged.
- Advertising and creator/commission/agency allowances apply per dispatched order.
  If a quoted cost is monthly or per referred sale, convert it to an expected
  per-dispatched-order allowance first. There is no automatic attribution or
  multi-month campaign cash-flow model.
- Return and failed-delivery costs are incremental: each outcome rate multiplies
  its additional logistics charge. Original outbound delivery is already counted.
- RTO charges apply to other failed deliveries and COD refusals, not to refunded
  delivered orders (whose reverse shipping is entered separately). Replacement
  product and shipping costs each multiply the warranty/claim rate.
- Minimum fulfilment billing covers delivery + picking/packing + shipping materials
  + remote/oversized/other delivery allowances. Storage is excluded.
  Only `max(0, minimum - orders * eligible costs)` is charged as a shortfall.
  Actual contracts may cover different charges; confirm before relying on it.
- Break-even paid advertising excludes fixed overhead, minimum shortfall and tax.
  It is the available combined Meta/TikTok/Google budget; creator/agency and
  commission allowances remain expenses. Negative means zero paid ads cannot break even.
- Zero orders still incur overhead and any monthly minimum. Per-order allocations
  are N/A then. Margin is N/A if retained revenue is zero. Per-order contribution
  remains a hypothetical result at the entered price/cost assumptions.
- Zero additional expenses mean no allowance entered, not verified free services.
- The optional tax reserve is only a scenario allowance. Real taxable profits,
  thresholds, exemptions, deductions, annual assessment and country-specific rules
  are not implemented. No statutory UAE/GCC rate is prefilled. A reserve is not a
  calculated tax liability, even though it reduces the displayed after-reserve result.

## Files and Checks

- `model.js`: itemized field definitions, defaults, calculations and validation,
  shared with UI and Node tests so input units/defaults are defined once.
- `app.js`: group selection, synchronized controls and results.
- `styles.css`, `index.html`: responsive screenshot-inspired UI.

From the repository root:

```powershell
node --check my_python_work/side_quests/ecommerce_unit_economics/app.js
node --check my_python_work/side_quests/ecommerce_unit_economics/model.js
node --test my_python_work/side_quests/ecommerce_unit_economics/model.test.cjs
```

## Optional Render Static Site

Use root directory `my_python_work/side_quests/ecommerce_unit_economics`, build
command `echo "No build required"`, and publish directory `.`. No environment
variables or backend are required. Nothing has been deployed automatically.

Suggested commit: `Itemize ecommerce costs and update financial visualization`.
