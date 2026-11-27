const { test } = require("node:test");
const assert = require("node:assert/strict");
const { BASE, IMPROVED, GROUPS, calculate, visualBreakdown, advertisingSensitivity } = require("./model.js");
const close = (actual, expected) => assert.ok(Math.abs(actual - expected) < 0.000001, `${actual} != ${expected}`);

test("base case reproduces the screenshot without intermediate rounding", () => {
    const r = calculate(BASE);
    close(r.checkout, 75); close(r.retained, 65); close(r.costs[0][1], 25.876755);
    close(r.contribution, -6.751755); close(r.breakEvenCac, 13.248245); close(r.monthly, -1175.1755);
    assert.equal(r.contribution.toFixed(2), "-6.75"); assert.equal(Math.round(r.monthly), -1175);
});
test("zero orders retain fixed costs and minimum billing without division by zero", () => {
    const r = calculate({ ...BASE, orders: 0, fulfilmentMinimum: 800 });
    assert.equal(r.monthly, -1300); assert.equal(r.operatingPerOrder, null); assert.equal(r.fixedPerOrder, null);
});
test("minimum billing adds only a shortfall, not a duplicate fulfilment charge", () => {
    assert.equal(calculate({ ...BASE, fulfilmentMinimum: 1500 }).shortfall, 0);
    const r = calculate({ ...BASE, fulfilmentMinimum: 2500 });
    assert.equal(r.shortfall, 500); close(r.monthly, calculate(BASE).monthly - 500);
});
test("full refunds and recovery remove product loss but leave applicable fees", () => {
    const r = calculate({ ...BASE, refunds: 100, failed: 0, returnRecovery: 100 });
    assert.equal(r.retained, 0); assert.equal(r.costs[0][1], 0); assert.equal(r.margin, null);
    assert.ok(r.contribution < 0);
});
test("discount, customer delivery and advertising flow through the model", () => {
    assert.equal(calculate({ ...BASE, discount: 5, chargedDelivery: 10 }).checkout, 80);
    close(calculate({ ...BASE, cac: 0 }).contribution, calculate(BASE).breakEvenCac);
    assert.ok(calculate(IMPROVED).monthly > calculate(BASE).monthly);
});
test("invalid percentages, counts, amounts and overlapping outcomes are rejected", () => {
    for (const patch of [{ refunds: 80, failed: 30 }, { discount: 76 }, { orders: 0.5 },
        { pieces: 0 }, { cac: -1 }, { price: NaN }, { vat: 101 }, { returnRecovery: 101 }]) {
        assert.throws(() => calculate({ ...BASE, ...patch }));
    }
    assert.doesNotThrow(() => calculate({ ...BASE, price: 0, vat: 0 }));
});
test("visual groups reconcile checkout, expenses and operating gain or loss", () => {
    for (const p of [BASE, IMPROVED, { ...BASE, other: 7, fulfilmentMinimum: 3000 },
        { ...BASE, price: 0, vat: 0 }, { ...BASE, refunds: 100, failed: 0 },
        { ...IMPROVED, taxRate: 15, codShare: 20, bnplShare: 10, codRefusals: 5,
            chargebacks: 1, warrantyRate: 2, replacementCost: 20, tiktokAds: 1, ugc: 1 }]) {
        const r = calculate(p), v = visualBreakdown(r);
        close(v.expenses, r.costs.reduce((sum, [, value]) => sum + value, 0) + r.fixedPerOrder + r.shortfallPerOrder + r.taxPerOrder);
        close(r.checkout - v.deductions - v.expenses, r.afterTaxPerOrder);
        close(v.groups.reduce((sum, group) => sum + group.amount, 0) + v.gain, v.scale);
        close(v.gain - v.loss, r.afterTaxPerOrder);
        assert.ok(v.groups.every(group => group.amount >= 0));
    }
    assert.equal(visualBreakdown(calculate({ ...BASE, orders: 0 })), null);
    assert.ok(visualBreakdown(calculate(BASE)).loss > 0);
    assert.ok(visualBreakdown(calculate(IMPROVED)).gain > 0);
});
test("all checklist fields have one definition and one default", () => {
    const fields = Object.values(GROUPS).flat().map(([key]) => key);
    assert.equal(new Set(fields).size, fields.length);
    assert.deepEqual(fields.sort(), Object.keys(BASE).sort());
});
test("each landed-cost item adds to supplier cost, not to an existing combined total", () => {
    const baseline = calculate(BASE);
    for (const key of ["freight", "customs", "importVat", "inspection", "branding", "defects"]) {
        const r = calculate({ ...BASE, [key]: 1 });
        close(r.landed, BASE.landedCost + 1);
        close(baseline.contribution - r.contribution, 3 * (1 - 0.05 * 0.75 - 0.04 * 0.95));
    }
});
test("monthly and annual fixed expenses are allocated once and remain at zero orders", () => {
    const r = calculate({ ...BASE, shopify: 100, apps: 20, domain: 120, license: 1200,
        accounting: 40, salaries: 200, fixedWarehouse: 50, bank: 10, insurance: 240 });
    close(r.fixedMonthly, 1050); close(r.fixedPerOrder, 10.5);
    close(r.monthly, calculate(BASE).monthly - 550);
    const idle = calculate({ ...BASE, orders: 0, domain: 120, license: 1200, insurance: 240 });
    close(idle.monthly, -630); assert.equal(idle.taxReserve, 0);
});
test("payment method shares replace card fees, rather than stacking full fees", () => {
    const r = calculate({ ...BASE, codShare: 30, bnplShare: 20, codFee: 4, bnplPercent: 6,
        bnplFixed: 2, fxShare: 10, fxPercent: 3 });
    const cost = Object.fromEntries(r.costs);
    close(cost["Card gateway percentage fee"], 75 * 0.029 * 0.5);
    close(cost["Card gateway fixed fee"], 0.5);
    close(cost["COD handling fee"], 1.2);
    close(cost["BNPL fees"], (75 * 0.06 + 2) * 0.2);
    close(cost["Currency conversion"], 75 * 0.1 * 0.03);
    const codOnly = Object.fromEntries(calculate({ ...BASE, codShare: 100 }).costs);
    assert.equal(codOnly["Card gateway percentage fee"], 0);
    assert.equal(codOnly["Card gateway fixed fee"], 0);
    assert.throws(() => calculate({ ...BASE, codShare: 70, bnplShare: 40 }));
});
test("COD refusals, disputes, RTO and warranty costs use their explicit bases", () => {
    const r = calculate({ ...BASE, codShare: 50, codRefusals: 20, chargebacks: 2,
        disputeFee: 100, rto: 10, warrantyRate: 5, replacementCost: 30, warrantyShipping: 10 });
    const cost = Object.fromEntries(r.costs);
    close(r.codLoss, (75 / 1.05) * 0.1);
    close(r.chargebackLoss, (75 / 1.05) * 0.02);
    close(r.retained, (75 / 1.05) * 0.79);
    close(cost["Chargeback dispute fees"], 2);
    close(cost["Expected return-to-origin charges"], 1.4);
    close(cost["Expected replacement products"], 1.5);
    close(cost["Expected replacement shipping"], 0.5);
    assert.throws(() => calculate({ ...BASE, codShare: 100, codRefusals: 95, refunds: 5, failed: 4 }));
});
test("marketing items remain distinct and break-even advertising includes every paid channel", () => {
    const r = calculate({ ...BASE, tiktokAds: 2, googleAds: 3, ugc: 4, samples: 5,
        influencer: 6, affiliate: 7, agency: 8, creative: 9 });
    close(r.advertising, 25);
    close(r.contribution, calculate(BASE).contribution - 44);
    close(r.breakEvenCac, r.contribution + 25);
});
test("optional tax reserve applies only to positive operating results", () => {
    const r = calculate({ ...IMPROVED, taxRate: 15 });
    assert.ok(r.monthly > 0);
    close(r.taxReserve, r.monthly * 0.15);
    close(r.afterTaxMonthly, r.monthly * 0.85);
    close(r.afterTaxPerOrder * IMPROVED.orders, r.afterTaxMonthly);
    assert.equal(calculate({ ...BASE, taxRate: 15 }).taxReserve, 0);
    assert.equal(calculate({ ...IMPROVED, taxRate: 0 }).taxReserve, 0);
});
test("advertising sensitivity preserves current results and includes exact variable-cost break-even", () => {
    const rows = advertisingSensitivity(BASE);
    const current = rows.find(row => row.isCurrent), threshold = rows.find(row => row.isBreakEven);
    close(current.contribution, calculate(BASE).contribution);
    close(current.afterTaxMonthly, calculate(BASE).afterTaxMonthly);
    close(threshold.contribution, 0);
    close(threshold.monthly, -BASE.overhead);
    assert.equal(rows[0].budget, 0);
    assert.ok(rows.every((row, index) => index === 0 || row.budget > rows[index - 1].budget));
});
test("sensitivity changes all paid-ad channels but preserves creator and agency costs", () => {
    const input = { ...IMPROVED, cac: 4, tiktokAds: 3, googleAds: 2, ugc: 2, agency: 1, taxRate: 20 };
    const original = { ...input }, result = calculate(input), rows = advertisingSensitivity(input);
    close(rows.find(row => row.isCurrent).contribution, result.contribution);
    const zero = rows.find(row => row.budget === 0);
    const expected = calculate({ ...input, cac: 0, tiktokAds: 0, googleAds: 0 });
    close(zero.contribution, result.contribution + 9);
    close(zero.afterTaxMonthly, expected.afterTaxMonthly);
    assert.deepEqual(input, original);
});
test("sensitivity handles zero budgets, impossible break-even and zero monthly orders", () => {
    const rows = advertisingSensitivity({ ...BASE, price: 0, cac: 0, orders: 0 });
    assert.equal(rows.filter(row => row.isCurrent).length, 1);
    assert.ok(rows.every(row => !row.isBreakEven && row.budget >= 0));
    assert.ok(rows.every(row => row.afterTaxMonthly === -BASE.overhead));
    assert.throws(() => advertisingSensitivity({ ...BASE, refunds: 101 }));
});
