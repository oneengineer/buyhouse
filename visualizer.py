import plotly.graph_objects as go
import plotly.express as px
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from analyzer import HouseDecisionModel
from utils import filter_model_params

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
    fig.add_trace(go.Scatter(x=years, y=df['Wealth_Rent'], mode='lines+markers', name='租房策略财富'))
    fig.add_trace(go.Scatter(x=years, y=wealth_buy, mode='lines+markers', name='买房策略财富 (在β*)'))

    
    fig.update_layout(title='财富累积对比（在盈亏平衡点）',
                      xaxis_title='年份',
                      yaxis_title='净财富 (CNY)',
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
        
        m = HouseDecisionModel(**filter_model_params(p))
        betas.append(m.calculate_beta_star())
        
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=var_range, y=betas, mode='lines', name='Beta*'))
    
    fig.update_layout(title=f'敏感性分析: Beta* vs {var_name}',
                      xaxis_title=var_name,
                      yaxis_title='Beta* (盈亏平衡倍数)')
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
            m = HouseDecisionModel(**filter_model_params(p))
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
            name='热力图'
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
            name='等高线'
        ))
    
    fig.update_layout(
        title='决策边界图 (Beta*)',
        xaxis_title='租售比',
        yaxis_title='房贷利率'
    )
    return fig

def plot_case_comparison():
    """
    Compare Beta* across multiple predefined scenarios.
    """
    cases = {
        "上海基准\n(φ=1/3)": {
            'price': 5000000, 'rent_monthly': 7000, 'down_payment_pct': 0.30,
            'mortgage_rate': 0.0441, 'risk_free_rate': 0.03, 'mortgage_years': 30,
            'phi': 1/3, 'inflation_rate': 0.0
        },
        "长期持有\n(φ=1.0)": {
            'price': 5000000, 'rent_monthly': 7000, 'down_payment_pct': 0.30,
            'mortgage_rate': 0.0441, 'risk_free_rate': 0.03, 'mortgage_years': 30,
            'phi': 1.0, 'inflation_rate': 0.0
        },
        "短期投机\n(φ=0.1)": {
            'price': 5000000, 'rent_monthly': 7000, 'down_payment_pct': 0.30,
            'mortgage_rate': 0.0441, 'risk_free_rate': 0.03, 'mortgage_years': 30,
            'phi': 0.1, 'inflation_rate': 0.0
        },
        "高通胀\n(π=5%)": {
            'price': 5000000, 'rent_monthly': 7000, 'down_payment_pct': 0.30,
            'mortgage_rate': 0.0441, 'risk_free_rate': 0.03, 'mortgage_years': 30,
            'phi': 1/3, 'inflation_rate': 0.05
        },
        "北京\n(低租金)": {
            'price': 5000000, 'rent_monthly': 4083, 'down_payment_pct': 0.30,
            'mortgage_rate': 0.0441, 'risk_free_rate': 0.03, 'mortgage_years': 30,
            'phi': 1/3, 'inflation_rate': 0.0
        },
        "深圳\n(高租金)": {
            'price': 5000000, 'rent_monthly': 8750, 'down_payment_pct': 0.30,
            'mortgage_rate': 0.0441, 'risk_free_rate': 0.03, 'mortgage_years': 30,
            'phi': 1/3, 'inflation_rate': 0.0
        }
    }
    
    case_names = []
    beta_values = []
    colors = []
    
    for name, params in cases.items():
        model = HouseDecisionModel(**filter_model_params(params))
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
                  annotation_text="盈亏平衡", annotation_position="top")
    fig.add_vline(x=1.3, line_dash="dot", line_color="orange")
    fig.add_vline(x=1.7, line_dash="dot", line_color="red")
    
    fig.update_layout(
        title='不同场景下的 Beta* 对比',
        xaxis_title='Beta* (所需房价倍数)',
        yaxis_title='场景',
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
        model = HouseDecisionModel(**filter_model_params(p))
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
                  annotation_text="盈亏平衡 (无需涨价)")
    fig.add_hline(y=1.3, line_dash="dot", line_color="orange",
                  annotation_text="中等风险阈值")
    fig.add_hline(y=1.7, line_dash="dot", line_color="red",
                  annotation_text="高风险阈值")
    
    # Mark current phi
    current_phi = params.get('phi', 0.33)
    current_beta = [beta for phi, beta in zip(phi_range, betas) if abs(phi - current_phi) < 0.02][0] if any(abs(phi - current_phi) < 0.02 for phi in phi_range) else None
    if current_beta:
        fig.add_trace(go.Scatter(
            x=[current_phi],
            y=[current_beta],
            mode='markers+text',
            marker=dict(size=15, color='red', symbol='star'),
            text=['当前'],
            textposition='top center',
            name='当前设置'
        ))
    
    fig.update_layout(
        title='持有期对 Beta* 的影响',
        xaxis_title='持有期比例 (φ)',
        yaxis_title='Beta* (所需房价倍数)',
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
        model = HouseDecisionModel(**filter_model_params(p))
        betas.append(model.calculate_beta_star())
    
    # Create subplots
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('通胀率 vs Beta*', '实际支付演变 (30年)'),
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
    base_model = HouseDecisionModel(**filter_model_params(params))
    monthly_payment = base_model.calculate_monthly_payment()
    annual_mortgage = monthly_payment * 12
    
    # Three inflation scenarios
    for pi_scenario, name, color in [(0.0, '无通胀', '#888888'),
                                      (0.03, '3%通胀', '#2196F3'),
                                      (0.05, '5%通胀', '#F44336')]:
        real_mortgage = [annual_mortgage / ((1 + pi_scenario)**t) for t in years]
        fig.add_trace(
            go.Scatter(
                x=years,
                y=real_mortgage,
                mode='lines',
                name=f'房贷 ({name})',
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
                name=f'租金 ({name})',
                line=dict(width=2, color=color, dash='dash'),
                showlegend=(pi_scenario == 0.03)  # Only show one rent line in legend
            ),
            row=1, col=2
        )
    
    fig.update_xaxes(title_text="通胀率 (%)", row=1, col=1)
    fig.update_xaxes(title_text="年份", row=1, col=2)
    fig.update_yaxes(title_text="Beta*", row=1, col=1)
    fig.update_yaxes(title_text="实际年度支付 (CNY)", row=1, col=2)
    
    fig.update_layout(
        title_text='通胀影响分析',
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
        "首付机会\n成本": term1,
        "现金流\n差额": term2,
        "剩余\n贷款": term3,
        "后续租房\n成本": term4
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
        title='Beta* 四项分解',
        xaxis_title='对 Beta* 的贡献',
        yaxis_title='组成部分'
    )
    return fig
