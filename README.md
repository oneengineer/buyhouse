# Buy vs Rent Decision Model (Streamlit App)

A professional economic decision tool based on the **Beta* (β*)** framework. It helps you decide whether to buy or rent a property by calculating the break-even house price appreciation.

## Features
- **Real-time Analysis**: Adjust parameters (Price, Rent, Interest Rates) via interactive sliders and see results instantly.
- **Visualizations**:
    - **Wealth Comparison**: Track Net Worth over 30 years for both strategies.
    - **Decision Boundary**: Heatmap showing the "Buy Zone" vs "Rent Zone" based on Rent Ratio and Mortgage Rates.
    - **Sensitivity Analysis**: Understand how changes in interest rates or rent affect your decision.
- **Scientific Accuracy**: Uses a corrected economic model verified against cash flow simulations.

## Installation

1.  **Prerequisites**: Python 3.8+
2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## How to Run

1.  Start the application:
    ```bash
    streamlit run main.py
    ```
2.  The app will open in your default web browser (usually at `http://localhost:8501`).

## Quick Start
1.  Select a **Scenario** (e.g., "Shanghai Baseline") from the sidebar.
2.  Adjust the **Mortgage Rate** and **Rent** sliders to match your local market.
3.  Look at the **Beta*** value:
    - **< 1.0**: Strong Buy (You win even if prices drop).
    - **1.0 - 1.3**: Buy (Requires moderate appreciation).
    - **> 1.5**: Rent (Buying is risky).
4.  Switch to the **"Advanced"** tab to see the Decision Boundary Heatmap.
