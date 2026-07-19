import streamlit as st


# ---------------------------------------------------------
# PAGE SETUP
# ---------------------------------------------------------
st.set_page_config(
    page_title="PV and FV Calculator",
    page_icon="💰",
    layout="wide",
)

st.title("Present Value and Future Value Calculator")

st.write(
    """
    This dashboard values discrete forecast cash flows and up to three
    additional growth phases. The final phase may be either a finite
    annuity or a growing perpetuity.
    """
)


# ---------------------------------------------------------
# GENERAL INPUTS
# ---------------------------------------------------------
calculation_type = st.selectbox(
    "Select the calculation type:",
    ["Present Value", "Future Value"],
)

base_cash_flow = st.number_input(
    "Enter the starting cash flow, CF₀:",
    min_value=0.0,
    value=1000.0,
    step=100.0,
    help=(
        "CF₀ is used as the starting point for growth calculations. "
        "It is not included in the calculated value because it occurs today."
    ),
)

discount_rate_percent = st.number_input(
    "Enter the discount or required return rate (%):",
    min_value=0.0,
    value=12.0,
    step=0.25,
)

discount_rate = discount_rate_percent / 100


# ---------------------------------------------------------
# DISCRETE FORECAST INPUTS
# ---------------------------------------------------------
st.header("1. Discrete Forecast Period")

number_discrete_periods = st.number_input(
    "Number of discrete forecast periods:",
    min_value=0,
    max_value=20,
    value=0,
    step=1,
)

discrete_cash_flows = []

if number_discrete_periods > 0:
    st.write("Enter the cash flow for each discrete forecast period.")

    for period in range(1, number_discrete_periods + 1):
        cash_flow = st.number_input(
            f"Cash flow in period {period}:",
            value=0.0,
            step=100.0,
            key=f"discrete_cf_{period}",
        )

        discrete_cash_flows.append(cash_flow)
else:
    st.info(
        "No discrete forecast cash flows have been selected. "
        "The growth phases will begin with CF₀ as the base cash flow."
    )


# ---------------------------------------------------------
# GROWTH PHASE INPUTS
# ---------------------------------------------------------
st.header("2. Growth Phases")

number_growth_phases = st.number_input(
    "Number of distinct growth phases:",
    min_value=0,
    max_value=3,
    value=2,
    step=1,
)

growth_phases = []

for phase_number in range(1, number_growth_phases + 1):
    st.subheader(f"Growth Phase {phase_number}")

    growth_rate_percent = st.number_input(
        f"Growth rate for Phase {phase_number} (%):",
        value=10.0 if phase_number == 1 else 4.0,
        step=0.25,
        key=f"growth_rate_{phase_number}",
    )

    growth_rate = growth_rate_percent / 100

    is_last_phase = phase_number == number_growth_phases

    if is_last_phase:
        phase_type = st.selectbox(
            f"Type of Phase {phase_number}:",
            ["Annuity", "Perpetuity"],
            key=f"phase_type_{phase_number}",
        )
    else:
        phase_type = "Annuity"
        st.caption("Only the final growth phase can be a perpetuity.")

    if phase_type == "Annuity":
        phase_length = st.number_input(
            f"Length of Phase {phase_number} in periods:",
            min_value=1,
            max_value=50,
            value=5,
            step=1,
            key=f"phase_length_{phase_number}",
        )
    else:
        phase_length = None

    growth_phases.append(
        {
            "phase_number": phase_number,
            "growth_rate": growth_rate,
            "growth_rate_percent": growth_rate_percent,
            "phase_type": phase_type,
            "length": phase_length,
        }
    )


# ---------------------------------------------------------
# CALCULATION BUTTON
# ---------------------------------------------------------
st.header("3. Results")

calculate = st.button("Calculate", type="primary")

if calculate:

    # Basic validation
    perpetuity_selected = any(
        phase["phase_type"] == "Perpetuity"
        for phase in growth_phases
    )

    if calculation_type == "Future Value" and perpetuity_selected:
        st.error(
            "A perpetuity has no finite ending date, so a single future value "
            "cannot be calculated. Select Present Value or change the final "
            "phase to an annuity."
        )

    else:
        cash_flow_records = []
        breakdown = []

        current_period = 0
        current_cash_flow = base_cash_flow

        # -------------------------------------------------
        # DISCRETE CASH FLOWS
        # -------------------------------------------------
        for period, cash_flow in enumerate(
            discrete_cash_flows,
            start=1,
        ):
            cash_flow_records.append(
                {
                    "period": period,
                    "cash_flow": cash_flow,
                    "category": "Discrete Forecast",
                }
            )

            current_period = period
            current_cash_flow = cash_flow

        # -------------------------------------------------
        # GROWTH PHASES
        # -------------------------------------------------
        perpetuity_pv = 0.0
        perpetuity_description = None

        for phase in growth_phases:
            phase_number = phase["phase_number"]
            growth_rate = phase["growth_rate"]
            phase_type = phase["phase_type"]

            if phase_type == "Annuity":
                for _ in range(phase["length"]):
                    current_period += 1
                    current_cash_flow *= 1 + growth_rate

                    cash_flow_records.append(
                        {
                            "period": current_period,
                            "cash_flow": current_cash_flow,
                            "category": f"Phase {phase_number} Annuity",
                        }
                    )

            else:
                # The first perpetuity payment occurs one period
                # after the final finite forecast cash flow.
                first_perpetuity_cash_flow = (
                    current_cash_flow * (1 + growth_rate)
                )

                if discount_rate <= growth_rate:
                    st.error(
                        "For a growing perpetuity, the discount rate must be "
                        "greater than the perpetual growth rate."
                    )
                    st.stop()

                terminal_value = (
                    first_perpetuity_cash_flow
                    / (discount_rate - growth_rate)
                )

                perpetuity_pv = (
                    terminal_value
                    / (1 + discount_rate) ** current_period
                )

                perpetuity_description = {
                    "phase_number": phase_number,
                    "first_cash_flow": first_perpetuity_cash_flow,
                    "terminal_period": current_period,
                    "terminal_value": terminal_value,
                    "present_value": perpetuity_pv,
                }

        # -------------------------------------------------
        # PRESENT VALUE CALCULATION
        # -------------------------------------------------
        if calculation_type == "Present Value":
            total_value = 0.0
            category_totals = {}

            for record in cash_flow_records:
                period = record["period"]
                cash_flow = record["cash_flow"]
                category = record["category"]

                present_value = (
                    cash_flow
                    / (1 + discount_rate) ** period
                )

                record["calculated_value"] = present_value
                total_value += present_value

                category_totals[category] = (
                    category_totals.get(category, 0.0)
                    + present_value
                )

            total_value += perpetuity_pv

            for category, value in category_totals.items():
                breakdown.append(
                    {
                        "Component": f"PV {category}",
                        "Value": value,
                    }
                )

            if perpetuity_description is not None:
                breakdown.append(
                    {
                        "Component": (
                            f"PV Phase "
                            f"{perpetuity_description['phase_number']} "
                            f"Perpetuity"
                        ),
                        "Value": perpetuity_pv,
                    }
                )

        # -------------------------------------------------
        # FUTURE VALUE CALCULATION
        # -------------------------------------------------
        else:
            if len(cash_flow_records) == 0:
                st.error(
                    "At least one finite cash flow is required "
                    "for a future value calculation."
                )
                st.stop()

            ending_period = max(
                record["period"]
                for record in cash_flow_records
            )

            total_value = 0.0
            category_totals = {}

            for record in cash_flow_records:
                period = record["period"]
                cash_flow = record["cash_flow"]
                category = record["category"]

                future_value = (
                    cash_flow
                    * (1 + discount_rate)
                    ** (ending_period - period)
                )

                record["calculated_value"] = future_value
                total_value += future_value

                category_totals[category] = (
                    category_totals.get(category, 0.0)
                    + future_value
                )

            for category, value in category_totals.items():
                breakdown.append(
                    {
                        "Component": f"FV {category}",
                        "Value": value,
                    }
                )

        # -------------------------------------------------
        # DISPLAY SUMMARY
        # -------------------------------------------------
        st.success("Calculation completed successfully.")

        result_label = (
            "Total Present Value"
            if calculation_type == "Present Value"
            else "Total Future Value"
        )

        st.metric(
            result_label,
            f"${total_value:,.2f}",
        )

        st.subheader("Calculation Breakdown")

        for item in breakdown:
            st.write(
                f"**{item['Component']}:** "
                f"${item['Value']:,.2f}"
            )

        st.write("---")
        st.write(
            f"### {result_label.upper()} = "
            f"${total_value:,.2f}"
        )

        # -------------------------------------------------
        # DETAILED CASH FLOW TABLE
        # -------------------------------------------------
        if cash_flow_records:
            st.subheader("Detailed Cash Flow Calculations")

            table_data = []

            for record in cash_flow_records:
                table_data.append(
                    {
                        "Period": record["period"],
                        "Category": record["category"],
                        "Cash Flow": (
                            f"${record['cash_flow']:,.2f}"
                        ),
                        calculation_type: (
                            f"${record['calculated_value']:,.2f}"
                        ),
                    }
                )

            st.dataframe(
                table_data,
                use_container_width=True,
                hide_index=True,
            )

        # -------------------------------------------------
        # PERPETUITY DETAILS
        # -------------------------------------------------
        if perpetuity_description is not None:
            st.subheader("Perpetuity Calculation")

            st.write(
                "**First perpetual cash flow:** "
                f"${perpetuity_description['first_cash_flow']:,.2f}"
            )

            st.write(
                "**Terminal value at the end of Period "
                f"{perpetuity_description['terminal_period']}:** "
                f"${perpetuity_description['terminal_value']:,.2f}"
            )

            st.write(
                "**Present value of the perpetuity:** "
                f"${perpetuity_description['present_value']:,.2f}"
            )

        st.caption(
            "CF₀ is treated as the base cash flow and is not included "
            "in the total because it occurs at the present date."
        )