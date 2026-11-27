(function () {
    "use strict";
    const { BASE, IMPROVED, GROUPS: groups, calculate, visualBreakdown, advertisingSensitivity } = window.UnitEconomics;
    const $ = id => document.getElementById(id);
    let state = { ...BASE };
    const amount = value => value === null ? "N/A" : (Math.abs(value) < 0.005 ? 0 : value).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    function sign(element, value) {
        element.classList.toggle("negative", value !== null && value < -0.005);
        element.classList.toggle("positive", value !== null && value > 0.005);
    }
    function line(container, label, value, style = "", color = false) {
        const row = document.createElement("div"); row.className = `line ${style}`;
        const term = document.createElement("dt"); term.textContent = label;
        const number = document.createElement("dd"); number.textContent = amount(value);
        if (color) sign(number, value);
        row.append(term, number); $(container).append(row);
    }
    function renderVisual(result) {
        const chart = visualBreakdown(result);
        $("cost-visual").hidden = !chart;
        $("cost-bar").replaceChildren(); $("cost-legend").replaceChildren();
        if (!chart) return;
        const colors = {
            vat: "#a2acb8", refunds: "#d58b99", failed: "#a66a78", product: "#537eaa",
            fulfilment: "#d49a42", logistics: "#b46f37", fees: "#348e92", ads: "#8c78b6",
            other: "#727b87", fixed: "#425770", minimum: "#b78b28", gain: "#26935e",
            cod: "#bd795e", chargebacks: "#994a58", warranty: "#736c47", marketing: "#bc7caa", tax: "#6c808c",
        };
        for (const [id, value] of [["visual-deductions", chart.deductions], ["visual-expenses", chart.expenses], ["visual-result", result.afterTaxPerOrder]]) {
            $(id).textContent = `${amount(value)} AED`;
        }
        sign($("visual-result"), result.afterTaxPerOrder);
        $("visual-checkout").textContent = `Checkout: ${amount(result.checkout)} AED`;
        $("visual-coverage").textContent = `Deductions + expenses: ${amount(chart.deductions + chart.expenses)} AED`;
        $("checkout-marker").hidden = chart.loss < 0.005 || !chart.scale;
        $("checkout-marker").style.left = `${chart.scale ? result.checkout / chart.scale * 100 : 0}%`;
        const balance = $("visual-balance");
        balance.textContent = chart.loss >= 0.005 ? `Shortfall beyond checkout: ${amount(chart.loss)} AED` : `Gain after tax reserve: ${amount(chart.gain)} AED`;
        sign(balance, result.afterTaxPerOrder);
        const groups = [...chart.groups, { key: "gain", label: "Gain after tax reserve", amount: chart.gain }];
        for (const group of groups) {
            const label = `${group.label}: ${amount(group.amount)} AED`;
            if (group.amount > 0 && chart.scale > 0) {
                const segment = document.createElement("span"); segment.className = "cost-segment";
                segment.style.width = `${group.amount / chart.scale * 100}%`;
                segment.style.setProperty("--segment-color", colors[group.key]);
                segment.title = label; segment.setAttribute("aria-hidden", "true");
                $("cost-bar").append(segment);
            }
            const item = document.createElement("li"); item.className = "legend-item";
            item.style.setProperty("--segment-color", colors[group.key]);
            const swatch = document.createElement("span"); swatch.className = "legend-swatch"; swatch.setAttribute("aria-hidden", "true");
            const name = document.createElement("span"); name.textContent = group.label;
            const value = document.createElement("span"); value.className = "legend-amount"; value.textContent = amount(group.amount);
            item.append(swatch, name, value); $("cost-legend").append(item);
        }
        $("cost-bar").setAttribute("aria-label", `Per dispatched order, AED. ${groups.map(group => `${group.label}: ${amount(group.amount)}`).join("; ")}. Loss after tax reserve: ${amount(chart.loss)}.`);
    }
    function renderUnderstanding(result) {
        $("understanding-section").hidden = false;
        const deductions = result.checkout - result.retained;
        const variableCosts = result.costs.reduce((sum, [, value]) => sum + value, 0);
        $("money-story").textContent = `The AED ${amount(result.checkout)} checkout price becomes AED ${amount(result.retained)} expected retained revenue after AED ${amount(deductions)} in VAT allowance and revenue losses. Variable expenses, including all marketing, use AED ${amount(variableCosts)} per dispatched order.`;
        $("profit-stages").replaceChildren();
        line("profit-stages", "Contribution after variable costs", result.contribution, "emphasis", true);
        line("profit-stages", "Operating result after fixed allocations", result.operatingPerOrder, "emphasis", true);
        line("profit-stages", "Result after optional tax reserve", result.afterTaxPerOrder, "emphasis", true);
        $("monthly-story").textContent = state.orders
            ? `At ${state.orders.toLocaleString("en-US")} dispatched orders per month, contributions total AED ${amount(result.contribution * state.orders)}. After AED ${amount(result.fixedMonthly)} fixed expenses and AED ${amount(result.shortfall)} fulfilment minimum shortfall, the operating result is AED ${amount(result.monthly)}. The illustrative tax reserve is AED ${amount(result.taxReserve)}, leaving AED ${amount(result.afterTaxMonthly)}.`
            : `With zero monthly dispatches, per-order contribution is hypothetical and fixed allocations per order are N/A. Monthly fixed expenses of AED ${amount(result.fixedMonthly)} and fulfilment minimum shortfall of AED ${amount(result.shortfall)} still apply. The monthly result after reserve is AED ${amount(result.afterTaxMonthly)}.`;
        $("advertising-threshold").textContent = result.breakEvenCac < 0
            ? `Even zero paid advertising leaves a variable-cost loss of AED ${amount(-result.breakEvenCac)} per order. There is no non-negative variable-cost break-even advertising budget.`
            : `Approximately AED ${amount(result.breakEvenCac)} of combined Meta, TikTok and Google spend per dispatched order makes contribution zero. This covers variable costs only, not fixed expenses or the fulfilment minimum.`;
        $("advertising-rows").replaceChildren();
        for (const scenario of advertisingSensitivity(state)) {
            const row = document.createElement("tr"); row.classList.toggle("current", scenario.isCurrent);
            const budget = document.createElement("td"); budget.textContent = amount(scenario.budget);
            const labels = [];
            if (scenario.isCurrent) labels.push("Current budget");
            if (scenario.isBreakEven) labels.push("Variable-cost break-even");
            if (labels.length) {
                const label = document.createElement("span"); label.className = "scenario-label";
                label.textContent = labels.join("; "); budget.append(label);
            }
            row.append(budget);
            for (const value of [scenario.contribution, scenario.afterTaxMonthly]) {
                const cell = document.createElement("td"); cell.textContent = amount(value); sign(cell, value); row.append(cell);
            }
            $("advertising-rows").append(row);
        }
    }
    function renderResults() {
        for (const id of ["revenue", "costs", "totals", "rollups", "fixed-costs"]) $(id).replaceChildren();
        $("validation").hidden = true; $("notice").hidden = true;
        let result;
        try { result = calculate(state); }
        catch (error) {
            $("cost-visual").hidden = true;
            $("understanding-section").hidden = true;
            $("validation").textContent = error.message; $("validation").hidden = false;
            for (const id of ["contribution", "monthly", "break-even", "margin", "tax-reserve", "after-tax"]) { $(id).textContent = "N/A"; sign($(id), null); }
            return;
        }
        renderVisual(result);
        renderUnderstanding(result);
        for (const [id, value, prefix, suffix] of [
            ["contribution", result.contribution, "", ""], ["monthly", result.monthly, "", ""],
            ["break-even", result.breakEvenCac, "AED ", ""], ["margin", result.margin, "", "%"],
            ["tax-reserve", result.taxReserve, "AED ", ""], ["after-tax", result.afterTaxMonthly, "AED ", ""],
        ]) {
            $(id).textContent = value === null ? "N/A" : prefix + (id === "monthly" ? Math.round(value).toLocaleString("en-US") : id === "margin" ? value.toFixed(1) : amount(value)) + suffix;
            sign($(id), id === "tax-reserve" ? -value : value);
        }
        line("rollups", "Landed cost per piece", result.landed, "emphasis");
        line("rollups", "Paid advertising per dispatched order", result.advertising);
        line("rollups", "Fixed expenses per month", result.fixedMonthly);
        result.fixedCosts.forEach(([label, value]) => line("fixed-costs", label, value));
        line("fixed-costs", "Total monthly fixed expenses", result.fixedMonthly, "emphasis");
        line("revenue", "Customer checkout amount", result.checkout);
        line("revenue", "VAT allowance", -result.vatAllowance, "muted", true);
        line("revenue", "Lost revenue - refunds", -result.refundLoss, "muted", true);
        line("revenue", "Lost revenue - failed deliveries", -result.failedLoss, "muted", true);
        line("revenue", "Lost revenue - COD refusals", -result.codLoss, "muted", true);
        line("revenue", "Lost revenue - chargebacks", -result.chargebackLoss, "muted", true);
        line("revenue", "Expected retained revenue", result.retained, "emphasis");
        result.costs.forEach(([label, value]) => line("costs", label, -value));
        line("totals", "Contribution per order", result.contribution, "emphasis", true);
        line("totals", "Allocated fixed expenses", result.fixedPerOrder === null ? null : -result.fixedPerOrder, "muted");
        line("totals", "Allocated fulfilment minimum shortfall", result.shortfallPerOrder === null ? null : -result.shortfallPerOrder, "muted");
        line("totals", "Operating result per order", result.operatingPerOrder, "emphasis result", true);
        line("totals", "Illustrative tax reserve per order", result.taxPerOrder === null ? null : -result.taxPerOrder, "muted");
        line("totals", "Result after tax reserve per order", result.afterTaxPerOrder, "emphasis result", true);
        const messages = [];
        if (result.breakEvenCac < 0) messages.push("This case loses money even with zero paid advertising cost.");
        if (!state.orders) messages.push("No monthly orders: fixed expenses and any fulfilment minimum still apply; per-order allocations are N/A.");
        if (messages.length) { $("notice").hidden = false; $("notice").textContent = messages.join(" "); }
    }
    function renderControls() {
        $("controls").replaceChildren();
        for (const [key, label, unit, , max, step = 0.01] of groups[$("expense-group").value]) {
            const min = key === "pieces" ? 1 : 0;
            const field = document.createElement("div"); field.className = "field";
            const heading = document.createElement("div"); heading.className = "field-heading";
            const name = document.createElement("label"); name.htmlFor = `number-${key}`; name.textContent = label;
            const wrap = document.createElement("div"); wrap.className = "number-wrap";
            const unitLabel = document.createElement("span"); unitLabel.textContent = unit;
            const number = document.createElement("input");
            number.type = "number"; number.id = `number-${key}`; number.min = min; number.step = step; number.value = state[key];
            if (unit === "%") number.max = 100;
            const range = document.createElement("input"); range.type = "range"; range.min = min; range.max = Math.max(max, state[key]); range.step = step; range.value = state[key];
            range.setAttribute("aria-label", label); range.setAttribute("aria-controls", number.id);
            if (unit === "%") wrap.append(number, unitLabel); else wrap.append(unitLabel, number);
            heading.append(name, wrap); field.append(heading, range); $("controls").append(field);
            range.addEventListener("input", () => { state[key] = Number(range.value); number.value = range.value; renderResults(); });
            number.addEventListener("input", () => {
                state[key] = number.value === "" ? NaN : Number(number.value);
                if (Number.isFinite(state[key])) { range.max = Math.max(max, state[key]); range.value = state[key]; }
                renderResults();
            });
        }
    }
    $("expense-group").addEventListener("change", renderControls);
    $("reset").addEventListener("click", () => { state = { ...BASE }; renderControls(); renderResults(); });
    $("improved").addEventListener("click", () => { state = { ...IMPROVED }; renderControls(); renderResults(); });
    renderControls(); renderResults();
})();
