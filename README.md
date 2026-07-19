# Financial Valuation Dashboard

An interactive Streamlit dashboard for calculating the present value and
future value of multi-stage cash-flow streams.

The application supports discrete forecast periods, multiple growth phases,
finite annuities, and a terminal growing perpetuity.

## Project Overview

This project demonstrates financial valuation techniques by converting multi-stage discounted cash flow analysis into an interactive Streamlit dashboard.

## Features

- Present value and future value calculations
- User-defined starting cash flow
- Discrete forecast cash flows
- Up to three growth phases
- Finite annuity phases
- Growing perpetuity as the final phase
- Component-level valuation breakdown
- Detailed cash-flow table
- Validation for invalid perpetuity assumptions

## Example: Multi-Stage Cash-Flow Valuation

The dashboard was tested using the following assumptions:

- Starting cash flow: $1,000
- Growth rate for Years 1–5: 10%
- Perpetual growth rate after Year 5: 4%
- Discount rate: 12%
- Initial cash flow excluded from present value because it occurs at Time 0

The resulting valuation was:

- Present value of Years 1–5: approximately $4,738.44
- Present value of the growing perpetuity: approximately $11,880.01
- Total present value: approximately $16,618.44


## Valuation Methodology

For each finite cash flow, the dashboard applies:

```text
PV = CF_t / (1 + r)^t

## Skills Demonstrated

- Financial Modeling
- Discounted Cash Flow (DCF) Analysis
- Present Value & Future Value Calculations
- Growing Perpetuity Valuation
- Python
- Streamlit
- Interactive Dashboard Development