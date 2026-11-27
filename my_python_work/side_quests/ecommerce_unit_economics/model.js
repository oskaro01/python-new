(function (root) {
    "use strict";
    // key, label, unit, base value, slider maximum, step (optional).
    const GROUPS = {
        a: [
            ["pieces", "Pieces per order", "", 3, 10, 1],
            ["price", "Bundle selling price", "AED", 75, 250],
            ["discount", "Customer discount / order", "AED", 0, 100],
            ["chargedDelivery", "Delivery charged to customer", "AED", 0, 50],
            ["vat", "Output VAT allowance", "%", 5, 15, 0.1],
            ["landedCost", "Supplier purchase price / piece", "AED", 9.33, 35],
            ["freight", "International freight + insurance / piece", "AED", 0, 30],
            ["customs", "Customs duty + clearance / piece", "AED", 0, 20],
            ["importVat", "Non-recoverable import VAT / piece", "AED", 0, 10],
            ["inspection", "Product inspection / piece", "AED", 0, 10],
            ["branding", "Branding, labels + product packaging / piece", "AED", 0, 15],
            ["defects", "Damaged stock + manufacturing defect allowance / piece", "AED", 0, 15],
        ],
        b: [
            ["delivery", "Local outbound delivery / order", "AED", 17, 50],
            ["packing", "Picking + packing labour / order", "AED", 3, 15],
            ["shippingMaterials", "Shipping cartons + materials / order", "AED", 0, 20],
            ["storage", "Variable warehouse storage / order", "AED", 0, 20],
            ["remote", "Remote-area surcharge allowance / order", "AED", 0, 30],
            ["oversized", "Oversized-parcel allowance / order", "AED", 0, 30],
            ["surcharge", "Other delivery surcharge / order", "AED", 0, 25],
            ["fulfilmentMinimum", "Minimum fulfilment billing / month", "AED", 0, 10000, 1],
        ],
        c: [
            ["cac", "Meta advertising / dispatched order", "AED", 20, 75],
            ["tiktokAds", "TikTok advertising / dispatched order", "AED", 0, 75],
            ["googleAds", "Google advertising / dispatched order", "AED", 0, 75],
            ["ugc", "UGC creator payments / dispatched order", "AED", 0, 40],
            ["samples", "Creator product samples + shipping / dispatched order", "AED", 0, 40],
            ["influencer", "Influencer commission allowance / dispatched order", "AED", 0, 40],
            ["affiliate", "Affiliate commission allowance / dispatched order", "AED", 0, 40],
            ["agency", "Agency fee allowance / dispatched order", "AED", 0, 40],
            ["creative", "Creative production / dispatched order", "AED", 0, 40],
        ],
        d: [
            ["codShare", "COD share of dispatched orders", "%", 0, 100, 1],
            ["bnplShare", "BNPL share of dispatched orders", "%", 0, 100, 1],
            ["paymentPercent", "Card gateway percentage fee", "%", 2.9, 10, 0.1],
            ["paymentFixed", "Card gateway fixed fee / card order", "AED", 1, 10],
            ["platformPercent", "Platform transaction fee (effective blended rate)", "%", 2, 5, 0.1],
            ["codFee", "COD handling fee / COD dispatch", "AED", 0, 20],
            ["bnplPercent", "BNPL percentage fee", "%", 0, 15, 0.1],
            ["bnplFixed", "BNPL fixed fee / BNPL order", "AED", 0, 10],
            ["fxShare", "Share of checkout value requiring conversion", "%", 0, 100, 1],
            ["fxPercent", "Currency conversion fee", "%", 0, 10, 0.1],
            ["chargebacks", "Chargebacks (% of dispatched orders)", "%", 0, 10, 0.1],
            ["disputeFee", "Dispute fee / chargeback", "AED", 0, 150],
        ],
        e: [
            ["refunds", "Refunded orders (% of dispatched orders)", "%", 5, 30, 0.1],
            ["failed", "Other failed deliveries (% of dispatched orders)", "%", 4, 40, 0.1],
            ["codRefusals", "Refusals (% of COD dispatched orders only)", "%", 0, 50, 0.1],
            ["returnShipping", "Return shipping / refunded order", "AED", 20, 50],
            ["failedShipping", "Other logistics cost / failed delivery", "AED", 5, 50],
            ["codRefusalFee", "Other handling cost / COD refusal", "AED", 0, 30],
            ["rto", "RTO charge / failure or COD refusal", "AED", 0, 50],
            ["returnRecovery", "Refunded inventory value recovered", "%", 75, 100, 1],
            ["failedRecovery", "Failed-delivery inventory value recovered", "%", 95, 100, 1],
            ["codRecovery", "COD-refusal inventory value recovered", "%", 95, 100, 1],
            ["warrantyRate", "Replacement / warranty claims (% of dispatched orders)", "%", 0, 20, 0.1],
            ["replacementCost", "Replacement product cost / claim", "AED", 0, 100],
            ["warrantyShipping", "Replacement shipping + handling / claim", "AED", 0, 50],
        ],
        f: [
            ["orders", "Dispatched orders per month", "", 100, 2000, 1],
            ["shopify", "Shopify subscription / month", "AED", 0, 1000],
            ["apps", "Apps + software / month", "AED", 0, 2000],
            ["domain", "Domain / year", "AED", 0, 500],
            ["license", "Business license / year", "AED", 0, 20000],
            ["accounting", "Accounting + bookkeeping / month", "AED", 0, 3000],
            ["salaries", "Salaries + customer support / month", "AED", 0, 20000],
            ["fixedWarehouse", "Fixed warehouse expenses / month", "AED", 0, 10000],
            ["bank", "Fixed bank charges / month", "AED", 0, 1000],
            ["insurance", "Business insurance / year", "AED", 0, 10000],
            ["overhead", "Other fixed expenses / month", "AED", 500, 10000],
            ["other", "Other variable expenses / dispatched order", "AED", 0, 50],
        ],
        g: [["taxRate", "Assumed effective tax reserve on positive monthly result", "%", 0, 40, 0.1]],
    };
    const FIELDS = Object.values(GROUPS).flat();
    const BASE = Object.freeze(Object.fromEntries(FIELDS.map(([key, , , value]) => [key, value])));
    const IMPROVED = Object.freeze({ ...BASE, price: 89, delivery: 14, refunds: 3, failed: 2, cac: 15 });

    function calculate(input) {
        const p = { ...input };
        for (const [key, , unit] of FIELDS) {
            if (!Number.isFinite(p[key]) || p[key] < 0) throw new Error("Enter a non-negative number for every field.");
            if (unit === "%" && p[key] > 100) throw new Error("Percentages must be between 0 and 100.");
        }
        if (!Number.isInteger(p.pieces) || p.pieces < 1 || !Number.isInteger(p.orders)) {
            throw new Error("Pieces must be a positive whole number; monthly orders must be a whole number.");
        }
        if (p.codShare + p.bnplShare > 100) throw new Error("COD and BNPL shares cannot total more than 100%.");
        if (p.discount > p.price) throw new Error("Customer discount cannot exceed the bundle selling price.");
        const codRate = p.codShare / 100, bnplRate = p.bnplShare / 100;
        const cardRate = Math.max(0, 1 - codRate - bnplRate);
        const refusalRate = codRate * p.codRefusals / 100;
        const lossRate = (p.refunds + p.failed + p.chargebacks) / 100 + refusalRate;
        if (lossRate > 1 + 1e-12) throw new Error("Refunds, failures, COD refusals and chargebacks cannot total more than 100% of dispatched orders.");

        const checkout = p.price - p.discount + p.chargedDelivery;
        const net = checkout / (1 + p.vat / 100);
        const refundLoss = net * p.refunds / 100, failedLoss = net * p.failed / 100;
        const codLoss = net * refusalRate, chargebackLoss = net * p.chargebacks / 100;
        const retained = net * Math.max(0, 1 - lossRate);
        const landed = [p.landedCost, p.freight, p.customs, p.importVat, p.inspection, p.branding, p.defects].reduce((sum, value) => sum + value, 0);
        // Unrecovered returned stock already represents damaged/unsellable inventory.
        const product = p.pieces * landed * Math.max(0, 1 - p.refunds * p.returnRecovery / 10000 - p.failed * p.failedRecovery / 10000 - refusalRate * p.codRecovery / 100);
        const costs = [
            ["Product cost after inventory recovery", product, "product"],
            ["Outbound delivery", p.delivery, "fulfilment"], ["Picking and packing labour", p.packing, "fulfilment"],
            ["Shipping cartons and materials", p.shippingMaterials, "fulfilment"],
            ["Variable warehouse storage", p.storage, "fulfilment"],
            ["Remote-area allowance", p.remote, "fulfilment"], ["Oversized-parcel allowance", p.oversized, "fulfilment"],
            ["Other delivery surcharges", p.surcharge, "fulfilment"],
            ["Card gateway percentage fee", checkout * p.paymentPercent / 100 * cardRate, "fees"],
            ["Card gateway fixed fee", p.paymentFixed * cardRate, "fees"],
            ["Platform transaction fee", checkout * p.platformPercent / 100, "fees"],
            ["COD handling fee", p.codFee * codRate, "fees"],
            ["BNPL fees", (checkout * p.bnplPercent / 100 + p.bnplFixed) * bnplRate, "fees"],
            ["Currency conversion", checkout * p.fxShare / 100 * p.fxPercent / 100, "fees"],
            ["Chargeback dispute fees", p.disputeFee * p.chargebacks / 100, "fees"],
            ["Expected return shipping", p.refunds / 100 * p.returnShipping, "logistics"],
            ["Expected failed-delivery handling", p.failed / 100 * p.failedShipping, "logistics"],
            ["Expected COD-refusal handling", refusalRate * p.codRefusalFee, "logistics"],
            ["Expected return-to-origin charges", (p.failed / 100 + refusalRate) * p.rto, "logistics"],
            ["Expected replacement products", p.warrantyRate / 100 * p.replacementCost, "warranty"],
            ["Expected replacement shipping", p.warrantyRate / 100 * p.warrantyShipping, "warranty"],
            ["Meta advertising", p.cac, "ads"], ["TikTok advertising", p.tiktokAds, "ads"],
            ["Google advertising", p.googleAds, "ads"], ["UGC creators", p.ugc, "marketing"],
            ["Creator samples and shipping", p.samples, "marketing"],
            ["Influencer commissions", p.influencer, "marketing"], ["Affiliate commissions", p.affiliate, "marketing"],
            ["Agency fees", p.agency, "marketing"], ["Creative production", p.creative, "marketing"],
            ["Other variable expenses", p.other, "other"],
        ];
        const fixedCosts = [
            ["Shopify subscription", p.shopify], ["Apps and software", p.apps], ["Domain (annual / 12)", p.domain / 12],
            ["Business license (annual / 12)", p.license / 12], ["Accounting and bookkeeping", p.accounting],
            ["Salaries and support", p.salaries], ["Fixed warehouse expenses", p.fixedWarehouse],
            ["Bank charges", p.bank], ["Business insurance (annual / 12)", p.insurance / 12], ["Other fixed expenses", p.overhead],
        ];
        const fixedMonthly = fixedCosts.reduce((sum, [, value]) => sum + value, 0);
        const contribution = retained - costs.reduce((sum, [, amount]) => sum + amount, 0);
        const eligibleFulfilment = p.delivery + p.packing + p.shippingMaterials + p.remote + p.oversized + p.surcharge;
        const shortfall = Math.max(0, p.fulfilmentMinimum - p.orders * eligibleFulfilment);
        const monthly = contribution * p.orders - fixedMonthly - shortfall;
        const advertising = p.cac + p.tiktokAds + p.googleAds;
        const taxReserve = Math.max(0, monthly) * p.taxRate / 100;
        return {
            checkout, vatAllowance: checkout - net, refundLoss, failedLoss, codLoss, chargebackLoss,
            retained, landed, costs, fixedCosts, fixedMonthly, contribution,
            breakEvenCac: contribution + advertising, advertising,
            margin: retained > 0 ? contribution / retained * 100 : null,
            fixedPerOrder: p.orders ? fixedMonthly / p.orders : null,
            shortfallPerOrder: p.orders ? shortfall / p.orders : null,
            operatingPerOrder: p.orders ? monthly / p.orders : null,
            taxPerOrder: p.orders ? taxReserve / p.orders : null,
            afterTaxPerOrder: p.orders ? (monthly - taxReserve) / p.orders : null,
            shortfall, monthly, taxReserve, afterTaxMonthly: monthly - taxReserve,
        };
    }
    function visualBreakdown(result) {
        if (result.operatingPerOrder === null) return null;
        const categories = {
            product: "Product", fulfilment: "Fulfilment", logistics: "Return / failure logistics",
            warranty: "Replacements / warranty", fees: "Payment + platform fees", ads: "Advertising",
            marketing: "Creators + other marketing", other: "Other variable costs",
        };
        const groups = [
            { key: "vat", label: "VAT allowance", amount: result.vatAllowance },
            { key: "refunds", label: "Refunded revenue", amount: result.refundLoss },
            { key: "failed", label: "Failed-delivery revenue", amount: result.failedLoss },
            { key: "cod", label: "COD-refusal revenue", amount: result.codLoss },
            { key: "chargebacks", label: "Chargeback revenue", amount: result.chargebackLoss },
            ...Object.entries(categories).map(([key, label]) => ({ key, label,
                amount: result.costs.filter(([, , category]) => category === key).reduce((sum, [, value]) => sum + value, 0),
            })),
            { key: "fixed", label: "Fixed overhead", amount: result.fixedPerOrder },
            { key: "minimum", label: "Fulfilment minimum shortfall", amount: result.shortfallPerOrder },
            { key: "tax", label: "Illustrative tax reserve", amount: result.taxPerOrder },
        ];
        const deductions = result.vatAllowance + result.refundLoss + result.failedLoss + result.codLoss + result.chargebackLoss;
        const total = groups.reduce((sum, group) => sum + group.amount, 0);
        const gain = Math.max(0, result.afterTaxPerOrder), loss = Math.max(0, -result.afterTaxPerOrder);
        return { groups, deductions, expenses: total - deductions, gain, loss, scale: Math.max(result.checkout, total) };
    }
    function advertisingSensitivity(input) {
        const current = calculate(input);
        const budgets = [0, 5, 10, 15, 20, 30, current.advertising];
        if (current.breakEvenCac >= 0) budgets.push(current.breakEvenCac);
        return budgets.sort((a, b) => a - b)
            .filter((value, index, sorted) => index === 0 || Math.abs(value - sorted[index - 1]) > 1e-9)
            .map((budget) => {
                // Substitute only the combined paid-ad budget; keep other marketing costs.
                const scenario = calculate({ ...input, cac: budget, tiktokAds: 0, googleAds: 0 });
                return {
                    budget, isCurrent: Math.abs(budget - current.advertising) < 1e-9,
                    isBreakEven: Math.abs(budget - current.breakEvenCac) < 1e-9,
                    contribution: scenario.contribution, monthly: scenario.monthly,
                    afterTaxMonthly: scenario.afterTaxMonthly,
                };
            });
    }
    const api = { BASE, IMPROVED, GROUPS, calculate, visualBreakdown, advertisingSensitivity };
    root.UnitEconomics = api;
    if (typeof module !== "undefined" && module.exports) module.exports = api;
})(globalThis);
