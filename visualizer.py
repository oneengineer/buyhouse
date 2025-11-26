import plotly.graph_objects as go
import plotly.express as px
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from analyzer import HouseDecisionModel

def plot_wealth_comparison(simulation_data, beta_star, p0):
    """
    Plot Wealth accumulation over time for Rent vs Buy (at Beta*).
    """
    df = simulation_data.copy()
    years = df['Year']
    
    # Calculate Buy Wealth assuming Beta* appreciation
    # House Value(t) = P0 * (1 + CAGR)^t
    # CAGR = (Beta*)^(1/H) - 1
    h = years.iloc[-1]
    cagr = (beta_star)**(1/h) - 1
    
    house_values = [p0 * (1 + cagr)**t for t in years]
    wealth_buy = [hv - l for hv, l in zip(house_values, df['Remaining_Loan'])]
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=years, y=df['Wealth_Rent'], mode='lines+markers', name='Rent Strategy Wealth'))
    fig.add_trace(go.Scatter(x=years, y=wealth_buy, mode='lines+markers', name='Buy Strategy Wealth (at β*)'))
    
    fig.update_layout(title='Wealth Accumulation Over Time (at Break-even)',
                      xaxis_title='Year',
                      yaxis_title='Net Wealth (CNY)',
                      hovermode="x unified")
    return fig

def plot_sensitivity(model_params, variable, var_range, var_name):
    """
    Plot Beta* sensitivity to a specific variable.
    """
    betas = []
    for v in var_range:
        p = model_params.copy()
        p[variable] = v
        # Special handling for rent ratio which depends on rent_monthly
        if variable == 'rent_to_price_ratio':
             p['rent_monthly'] = (v * p['price']) / 12
        
        m = HouseDecisionModel(**p)
        betas.append(m.calculate_beta_star())
        
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=var_range, y=betas, mode='lines', name='Beta*'))
    
    fig.update_layout(title=f'Sensitivity: Beta* vs {var_name}',
                      xaxis_title=var_name,
                      yaxis_title='Beta* (Break-even Multiple)')
    return fig

def plot_decision_boundary(base_params, show_contour=True):
    """
    Generate a Heatmap of Beta* for Rent Ratio vs Mortgage Rate with optional Contour lines.
    """
    rent_ratios = np.linspace(0.005, 0.05, 20) # 0.5% to 5%
    mortgage_rates = np.linspace(0.02, 0.06, 20) # 2% to 6%
    
    z_values = []
    
    for r in mortgage_rates:
        row = []
        for alpha in rent_ratios:
            p = base_params.copy()
            p['rent_monthly'] = (alpha * p['price']) / 12
            p['mortgage_rate'] = r
            m = HouseDecisionModel(**p)
            row.append(m.calculate_beta_star())
        z_values.append(row)
    
    # Create heatmap
    fig = go.Figure()
    
    fig.add_trace(go.Heatmap(
        z=z_values,
        x=[f"{x*100:.1f}%" for x in rent_ratios],
        y=[f"{y*100:.1f}%" for y in mortgage_rates],
        colorscale='RdYlGn_r', # Red (High Beta) to Green (Low Beta)
        colorbar=dict(title='Beta*'),
        name='Heatmap'
    ))
    
    # Add contour lines if requested
    if show_contour:
        fig.add_trace(go.Contour(
            z=z_values,
            x=[f"{x*100:.1f}%" for x in rent_ratios],
            y=[f"{y*100:.1f}%" for y in mortgage_rates],
            contours_coloring='lines',
            line_width=2,
            contours=dict(
                start=0.5,
                end=3.0,
                size=0.5,
                showlabels=True,
                labelfont=dict(size=10, color='white')
            ),
            showscale=False,
            hoverinfo='skip',
            name='Contour'
        ))
    
    fig.update_layout(
        title='Decision Boundary Map (Beta*)',
        xaxis_title='Rent-to-Price Ratio',
        yaxis_title='Mortgage Rate'
    )
    return fig

def plot_case_comparison():
    """
    Compare Beta* across multiple predefined scenarios.
    """
    cases = {
        "Shanghai Baseline\n(φ=1/3)": {
            'price': 5000000, 'rent_monthly': 7000, 'down_payment_pct': 0.30,
            'mortgage_rate': 0.0441, 'risk_free_rate': 0.03, 'mortgage_years': 30,
            'phi': 1/3, 'inflation_rate': 0.0
        },
        "Long-term\nHolding (φ=1.0)": {
            'price': 5000000, 'rent_monthly': 7000, 'down_payment_pct': 0.30,
            'mortgage_rate': 0.0441, 'risk_free_rate': 0.03, 'mortgage_years': 30,
            'phi': 1.0, 'inflation_rate': 0.0
        },
        "Short-term\nSpeculation (φ=0.1)": {
            'price': 5000000, 'rent_monthly': 7000, 'down_payment_pct': 0.30,
            'mortgage_rate': 0.0441, 'risk_free_rate': 0.03, 'mortgage_years': 30,
            'phi': 0.1, 'inflation_rate': 0.0
        },
        "High Inflation\n(π=5%)": {
            'price': 5000000, 'rent_monthly': 7000, 'down_payment_pct': 0.30,
            'mortgage_rate': 0.0441, 'risk_free_rate': 0.03, 'mortgage_years': 30,
            'phi': 1/3, 'inflation_rate': 0.05
        },
        "Beijing\n(Low Rent)": {
            'price': 5000000, 'rent_monthly': 4083, 'down_payment_pct': 0.30,
            'mortgage_rate': 0.0441, 'risk_free_rate': 0.03, 'mortgage_years': 30,
            'phi': 1/3, 'inflation_rate': 0.0
        },
        "Shenzhen\n(High Rent)": {
            'price': 5000000, 'rent_monthly': 8750, 'down_payment_pct': 0.30,
            'mortgage_rate': 0.0441, 'risk_free_rate': 0.03, 'mortgage_years': 30,
            'phi': 1/3, 'inflation_rate': 0.0
        }
    }
    
    case_names = []
    beta_values = []
    colors = []
    
    for name, params in cases.items():
        model = HouseDecisionModel(**params)
        beta = model.calculate_beta_star()
        case_names.append(name)
        beta_values.append(beta)
        
        # Color code based on beta value
        if beta < 1.3:
            colors.append('#4CAF50')  # Green - Good
        elif beta < 1.7:
            colors.append('#FFA500')  # Orange - Caution
        else:
            colors.append('#F44336')  # Red - High Risk
    
    fig = go.Figure(go.Bar(
        x=beta_values,
        y=case_names,
        orientation='h',
        marker=dict(color=colors),
        text=[f'{v:.2f}' for v in beta_values],
        textposition='outside'
    ))
    
    fig.add_vline(x=1.0, line_dash="dash", line_color="gray", 
                  annotation_text="Break-even", annotation_position="top")
    fig.add_vline(x=1.3, line_dash="dot", line_color="orange")
    fig.add_vline(x=1.7, line_dash="dot", line_color="red")
    
    fig.update_layout(
        title='Beta* Comparison Across Different Scenarios',
        xaxis_title='Beta* (Required Price Multiple)',
        yaxis_title='Scenario',
        height=500
    )
    return fig


def plot_holding_period_analysis(params):
    """
    Analyze how Beta* changes with holding period (phi).
    """
    phi_range = np.linspace(0.1, 1.0, 50)
    betas = []
    
    for phi in phi_range:
        p = params.copy()
        p['phi'] = phi
        model = HouseDecisionModel(**p)
        betas.append(model.calculate_beta_star())
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=phi_range,
        y=betas,
        mode='lines+markers',
        name='Beta*',
        line=dict(width=3, color='#2196F3'),
        marker=dict(size=4)
    ))
    
    fig.add_hline(y=1.0, line_dash="dash", line_color="green", 
                  annotation_text="Break-even (No appreciation needed)")
    fig.add_hline(y=1.3, line_dash="dot", line_color="orange",
                  annotation_text="Moderate risk threshold")
    fig.add_hline(y=1.7, line_dash="dot", line_color="red",
                  annotation_text="High risk threshold")
    
    # Mark current phi
    current_phi = params.get('phi', 0.33)
    current_beta = [beta for phi, beta in zip(phi_range, betas) if abs(phi - current_phi) < 0.02][0] if any(abs(phi - current_phi) < 0.02 for phi in phi_range) else None
    if current_beta:
        fig.add_trace(go.Scatter(
            x=[current_phi],
            y=[current_beta],
            mode='markers+text',
            marker=dict(size=15, color='red', symbol='star'),
            text=['Current'],
            textposition='top center',
            name='Current Setting'
        ))
    
    fig.update_layout(
        title='Holding Period Impact on Beta*',
        xaxis_title='Holding Period Ratio (φ)',
        yaxis_title='Beta* (Required Price Multiple)',
        hovermode="x unified"
    )
    return fig


def plot_inflation_analysis(params):
    """
    Analyze how Beta* changes with inflation rate.
    """
    from plotly.subplots import make_subplots
    
    pi_range = np.linspace(0, 0.06, 50)
    betas = []
    
    for pi in pi_range:
        p = params.copy()
        p['inflation_rate'] = pi
        model = HouseDecisionModel(**p)
        betas.append(model.calculate_beta_star())
    
    # Create subplots
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Inflation Rate vs Beta*', 'Real Payment Evolution (30 years)'),
        column_widths=[0.5, 0.5]
    )
    
    # Left plot: Inflation vs Beta*
    fig.add_trace(
        go.Scatter(
            x=[p*100 for p in pi_range],
            y=betas,
            mode='lines+markers',
            name='Beta*',
            line=dict(width=3, color='#FF5722'),
            marker=dict(size=4)
        ),
        row=1, col=1
    )
    
    # Right plot: Real payment evolution
    years = np.arange(1, 31)
    base_model = HouseDecisionModel(**params)
    monthly_payment = base_model.calculate_monthly_payment()
    annual_mortgage = monthly_payment * 12
    
    # Three inflation scenarios
    for pi_scenario, name, color in [(0.0, 'No Inflation', '#888888'),
                                      (0.03, '3% Inflation', '#2196F3'),
                                      (0.05, '5% Inflation', '#F44336')]:
        real_mortgage = [annual_mortgage / ((1 + pi_scenario)**t) for t in years]
        fig.add_trace(
            go.Scatter(
                x=years,
                y=real_mortgage,
                mode='lines',
                name=f'Mortgage ({name})',
                line=dict(width=2, color=color, dash='solid')
            ),
            row=1, col=2
        )
        
        # Rent (grows with inflation, so real value constant)
        rent_real = [params['rent_monthly'] * 12] * len(years)
        fig.add_trace(
            go.Scatter(
                x=years,
                y=rent_real,
                mode='lines',
                name=f'Rent ({name})',
                line=dict(width=2, color=color, dash='dash'),
                showlegend=(pi_scenario == 0.03)  # Only show one rent line in legend
            ),
            row=1, col=2
        )
    
    fig.update_xaxes(title_text="Inflation Rate (%)", row=1, col=1)
    fig.update_xaxes(title_text="Year", row=1, col=2)
    fig.update_yaxes(title_text="Beta*", row=1, col=1)
    fig.update_yaxes(title_text="Real Annual Payment (CNY)", row=1, col=2)
    
    fig.update_layout(
        title_text='Inflation Impact Analysis',
        height=500,
        hovermode="x unified"
    )
    
    return fig


def plot_beta_decomposition(model):
    """
    Bar chart showing the 4 components of Beta*.
    """
    # Recalculate components manually for visualization
    rf_real = model.rf_real
    
    # Term 1: Opportunity Cost
    term1 = model.theta * (1 + rf_real)**model.h
    
    # Term 2: Cash Flow Diff
    # Simplified for visualization (using the formula logic)
    g = model.calculate_g()
    term2 = (g - model.alpha) * ((1 + rf_real)**model.h - 1) / rf_real if rf_real != 0 else (g - model.alpha) * model.h
    
    # Term 3: Remaining Loan
    remaining_loan = model.calculate_remaining_loan(model.h)
    term3 = (remaining_loan / ((1 + model.inflation)**model.h)) / model.P0 if model.inflation > 0 else remaining_loan / model.P0
    
    # Term 4: Subsequent Rent Cost
    remaining_years = model.n - model.h
    if remaining_years > 0:
        if rf_real == 0:
            A_remaining = remaining_years
        else:
            A_remaining = ((1 + rf_real)**remaining_years - 1) / (rf_real * (1 + rf_real)**remaining_years)
        term4 = model.alpha * A_remaining
    else:
        term4 = 0
    
    components = {
        "Opportunity Cost\n(Down Payment)": term1,
        "Cash Flow\nDifference": term2,
        "Remaining\nLoan": term3,
        "Subsequent\nRent Cost": term4
    }
    
    # Color code: positive (cost) in red/orange, negative (benefit) in green
    colors = ['#FF6B6B', '#FFA500', '#FFD700', '#87CEEB']
    
    fig = go.Figure(go.Bar(
        x=list(components.values()),
        y=list(components.keys()),
        orientation='h',
        marker=dict(color=colors),
        text=[f'{v:.3f}' for v in components.values()],
        textposition='outside'
    ))
    
    beta_star = sum(components.values())
    fig.add_vline(x=beta_star, line_dash="dash", line_color="red", 
                  annotation_text=f"β*={beta_star:.3f}", annotation_position="top")
    
    fig.update_layout(
        title='Components of Beta* (4 Terms)',
        xaxis_title='Contribution to Beta*',
        yaxis_title='Component'
    )
    return fig
