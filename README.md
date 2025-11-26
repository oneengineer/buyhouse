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

2.  **Create Virtual Environment** (Recommended):
    ```bash
    # Linux/Mac
    python3 -m venv venv
    source venv/bin/activate
    
    # Windows PowerShell
    python -m venv venv
    .\venv\Scripts\Activate.ps1
    ```

3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## How to Run

1.  **Activate Virtual Environment** (if not already activated):
    ```bash
    # Linux/Mac
    source venv/bin/activate
    
    # Windows PowerShell
    .\venv\Scripts\Activate.ps1
    ```

2.  **Start the application**:
    ```bash
    streamlit run main.py
    ```

3.  The app will open in your default web browser (usually at `http://localhost:8501`).

## Command-Line Interface (CLI)

Generate heatmaps directly from the command line without using the web UI:

```bash
# Activate virtual environment first
source venv/bin/activate  # Linux/Mac
# .\venv\Scripts\Activate.ps1  # Windows PowerShell

# Forward mode: Generate heatmap showing β* values
python main.py --cli  # Default: phi vs alpha

# Custom axes
python main.py --cli --x-axis phi --y-axis mortgage_rate --output my_heatmap.html

# Inverse mode: Solve for parameter given target β*
# Example: What mortgage rate r gives β*=1.5 for different α and π?
python main.py --cli --mode inverse --x-axis alpha --y-axis inflation_rate \
  --z-axis mortgage_rate --target-beta 1.5 --output inverse_r.png

# Save as PNG (requires kaleido: pip install kaleido)
python main.py --cli --output heatmap.png

# Override parameters
python main.py --cli --price 6000000 --rent 8000 --mortgage-rate 0.05

# See all options
python main.py --help
```

**Benefits of CLI mode:**
- ✅ Fast testing without browser
- ✅ Batch generation of multiple heatmaps
- ✅ Easier debugging
- ✅ Scriptable and automatable

## Stopping the App

To stop the Streamlit app:
- Press `Ctrl+C` in the terminal where it's running

To deactivate the virtual environment:
```bash
deactivate
```

## Quick Start
1.  Select a **Scenario** (e.g., "Shanghai Baseline") from the sidebar.
2.  Adjust the **Mortgage Rate** and **Rent** sliders to match your local market.
3.  Look at the **Beta*** value:
    - **< 1.0**: Strong Buy (You win even if prices drop).
    - **1.0 - 1.3**: Buy (Requires moderate appreciation).
    - **> 1.5**: Rent (Buying is risky).
4.  Switch to the **"Advanced"** tab to see the Decision Boundary Heatmap.
