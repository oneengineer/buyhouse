# Software Design Document

## 1. Architecture Overview
The application follows a modular **Model-View-Controller (MVC)** pattern adapted for Streamlit.

- **Frontend (View/Controller)**: `main.py` (Streamlit)
- **Backend (Model)**: `analyzer.py` (Economic Logic)
- **Visualization**: `visualizer.py` + `visualizer_advanced.py` (Plotly Charts)
- **Configuration**: `config/` & `utils.py`
- **Testing**: `test_analyzer.py` + `test_comprehensive.py`

## 2. Module Responsibilities

### 2.1 `main.py` (The App)
- **Responsibility**: Handles user input and renders the UI.
- **Key Features**:
    - **Sidebar**: Hosts all parameter sliders (Price, Rates, Years, φ)
    - **Calculation Modes**:
        - **正向计算**: Calculate β* given parameters
        - **反向推算**: Reverse calculation to find required parameter value for target β*
    - **6-Tab Layout**:
        1. **概览 (Overview)**: Wealth comparison, β* decomposition, multi-case comparison
        2. **分析 (Analysis)**: Holding period analysis, inflation impact analysis
        3. **敏感性 (Sensitivity)**: 4 parameter sensitivity charts
        4. **热力图集 (Heatmap Grid)**: 10 different parameter combination heatmaps
        5. **自定义 (Custom)**: User-defined heatmaps with X/Y axis selection
        6. **理论 (Theory)**: Mathematical derivation and decision guidelines

### 2.2 `analyzer.py` (The Brain)
- **Responsibility**: Performs all economic calculations.
- **Core Class**: `HouseDecisionModel`
    - `__init__()`: Now accepts **φ (phi)** parameter for holding period ratio
    - `calculate_beta_star()`: Implements the **Complete 4-Term Formula**:
        - Term 1: Opportunity Cost of Down Payment
        - Term 2: Cash Flow Difference (Mortgage - Rent)
        - Term 3: Remaining Loan Balance
        - Term 4: Subsequent Rent Cost (NEW - restored from conversation)
    - `simulate_cash_flows()`: Year-by-year simulation for verification
    - `calculate_g()`: Standardized annual mortgage cost ratio
    - `calculate_monthly_payment()`: Equal payment mortgage calculation
    - `calculate_remaining_loan()`: Loan balance at any time point
- **Additional Functions**:
    - `reverse_calculate()`: **NEW** - Solve for required parameter value given target β*
    - `scenario_analysis()`: **NEW** - Batch analysis across parameter range
    - `run_analysis()`: Main entry point that returns all results

**Key Design Change**: The φ parameter replaces direct `holding_years` input, providing clearer semantics (φ = holding_years / mortgage_years).

### 2.3 `visualizer.py` (The Artist)
- **Responsibility**: Generates core interactive charts using `plotly`.
- **Key Functions**:
    - `plot_wealth_comparison()`: Wealth trajectories over time
    - `plot_sensitivity()`: Single-parameter sensitivity analysis
    - `plot_decision_boundary()`: **UPDATED** - Now supports optional contour lines
    - `plot_beta_decomposition()`: **UPDATED** - Now shows all 4 terms with color coding
    - `plot_case_comparison()`: **NEW** - Horizontal bar chart comparing 6 scenarios
    - `plot_holding_period_analysis()`: **NEW** - Shows β* vs φ with risk thresholds
    - `plot_inflation_analysis()`: **NEW** - Dual-panel: β* vs π, and real payment evolution

### 2.4 `visualizer_advanced.py` (The Advanced Artist) - 320 lines
- **Responsibility**: Complex multi-panel visualizations and parameter space exploration
- **Key Functions**:
    - `plot_heatmap_grid()`: **NEW** - Generates 10 different heatmaps exploring parameter space:
        1. Baseline: r=4.41%, rf=3%, θ=30%, n=30
        2. High Mortgage Rate: r=6%
        3. Low Mortgage Rate: r=3%
        4. High Risk-Free Rate: rf=5%
        5. Low Risk-Free Rate: rf=1%
        6. High Down Payment: θ=50%
        7. Low Down Payment: θ=20%
        8. Short Mortgage Term: n=15
        9. Rate Spread: r=6%, rf=2%
        10. Rate Parity: r≈rf=3.5%
    - `plot_custom_heatmap()`: **NEW** - User-defined X/Y variable selection
        - Supports 6 variables: φ, α, θ, r, rf, π
        - Automatic range determination for each variable
        - 20×20 grid = 400 β* calculations (~5 seconds)
    - `plot_phi_vs_inflation_heatmap()`: **NEW** - Specialized φ vs π analysis
    - All heatmaps include **contour lines** overlaid using `go.Contour(contours_coloring='lines')`

### 2.5 `utils.py` (The Helper)
- **Responsibility**: Utility functions
- **Functions**:
    - `load_config()`: Loads scenario configurations from JSON
    - `format_currency()`: Currency formatting
    - `format_percentage()`: Percentage formatting

## 3. Data Flow

### 3.1 Forward Calculation Flow (正向计算β*)
1. **User Input**: User adjusts sliders in sidebar (price, rent, φ, r, rf, θ, π, n)
2. **Parameter Collection**: `main.py` builds `params` dictionary with all inputs
3. **Analysis**: `analyzer.run_analysis(params)` executes:
   - Creates `HouseDecisionModel` instance with φ parameter
   - Calculates β* using 4-term formula
   - Runs simulation for verification
   - Returns results dict with β*, model, simulation data
4. **Metrics Display**: Top row shows β*, required appreciation, CAGR, rent-to-price ratio
5. **Visualization**: Results passed to multiple chart functions across 6 tabs
6. **Interactive Rendering**: Streamlit displays Plotly figures with hover tooltips

### 3.2 Reverse Calculation Flow (反向推算参数)
1. **User Input**: Target β* value + parameter to solve for
2. **Numerical Solving**: `analyzer.reverse_calculate()` uses:
   - Brent's method (scipy.optimize.brentq) if solution exists in range
   - Newton's method (scipy.optimize.fsolve) as fallback
3. **Verification**: Recalculates β* with found parameter to confirm accuracy
4. **Display**: Shows required parameter value and verification result

### 3.3 Custom Heatmap Flow (自定义图表)
1. **User Selection**: Choose X and Y variables from dropdown menus
2. **Range Determination**: `visualizer_advanced.py` sets appropriate ranges for each variable
3. **Grid Calculation**: Nested loops compute β* for each (x, y) point
4. **Visualization**: Creates heatmap with optional contour overlay
5. **Current Point Marker**: Red star shows user's current parameter settings

## 4. Key Design Decisions

### 4.1 Technology Stack
- **Streamlit**: Rapid development of interactive data apps without complex frontend code
- **Plotly**: Interactive tooltips, zooming, and professional-looking charts
- **NumPy/Pandas**: Efficient numerical operations and data handling
- **SciPy**: Numerical optimization for reverse calculations

### 4.2 Model Architecture
- **φ Parameter Introduction**: 
  - Replaces direct `holding_years` input
  - Provides ratio-based semantics (0.1 to 1.0)
  - Makes holding period analysis more intuitive
- **4-Term Formula Restoration**:
  - Term 4 (subsequent rent cost) restored based on conversation analysis
  - Critical for accurate short-term holding period analysis
- **Inflation Handling**:
  - Fisher Equation for real/nominal rate conversion
  - Year-by-year simulation for complex inflation effects

### 4.3 Visualization Strategy
- **Modular Separation**: Core charts in `visualizer.py`, advanced in `visualizer_advanced.py`
- **Contour Lines**: Added to all heatmaps for better readability
- **Color Coding**: 
  - Green = Low β* (Buy recommended)
  - Orange = Medium β* (Caution)
  - Red = High β* (Rent recommended)
- **Multi-panel Layouts**: Use plotly.subplots for comparison views

### 4.4 Code Organization
- **Separation of Concerns**: 
  - UI (main.py) completely separate from logic (analyzer.py)
  - Enables independent testing and maintenance
- **Configuration Management**: 
  - JSON file for scenario defaults
  - Easy to add new scenarios
- **Test Coverage**:
  - `test_analyzer.py`: Unit tests for individual functions
  - `test_comprehensive.py`: Integration tests for complete scenarios

## 5. Extension Points

### 5.1 Adding New Scenarios
Edit `config/default_params.json`:
```json
{
    "New Scenario Name": {
        "price": 5000000,
        "rent_monthly": 7000,
        "phi": 0.33,
        ...
    }
}
```

### 5.2 Adding New Visualizations
1. Add function to `visualizer.py` or `visualizer_advanced.py`
2. Import in `main.py`
3. Call in appropriate tab with `st.plotly_chart()`

### 5.3 Adding New Parameters
1. Add to `HouseDecisionModel.__init__()` in `analyzer.py`
2. Add slider in `main.py` sidebar
3. Update `calculate_beta_star()` formula if needed
4. Add to `config/default_params.json`

## 6. Performance Considerations
- **Heatmap Grid**: 10 heatmaps × 400 calculations = 4000 β* calculations
  - Executes in ~2-3 seconds on modern hardware
  - Consider caching if performance becomes an issue
- **Streamlit Rerun**: Every slider change triggers full rerun
  - Acceptable for current model complexity
  - Can optimize with `@st.cache_data` if needed

## 7. Future Enhancements
- **Export Functionality**: PDF/HTML report generation
- **Comparison Mode**: Side-by-side parameter set comparison
- **Historical Data**: Integration with real estate price indices
- **Advanced Models**: Tax considerations, maintenance costs, transaction fees
