"""
Advanced Visualization Module for House Decision Analysis.
Generates multi-parameter heatmap grids and custom visualizations.
"""

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from analyzer import run_analysis


def plot_heatmap_grid(base_params):
    """
    Generate 10 different heatmap variations exploring parameter space.
    
    Each heatmap shows φ (holding period ratio) vs α (rent-to-price ratio),
    with different fixed values for r, rf, θ, and n.
    
    Args:
        base_params: Base parameter dictionary
    
    Returns:
        List of Plotly figure objects
    """
    
    # Define 10 interesting parameter combinations
    configs = [
        {
            'title': '基准场景: r=4.41%, rf=3%, θ=30%, n=30',
            'r': 0.0441, 'rf': 0.03, 'theta': 0.30, 'n': 30
        },
        {
            'title': '高房贷利率: r=6%, rf=3%, θ=30%, n=30',
            'r': 0.06, 'rf': 0.03, 'theta': 0.30, 'n': 30
        },
        {
            'title': '低房贷利率: r=3%, rf=3%, θ=30%, n=30',
            'r': 0.03, 'rf': 0.03, 'theta': 0.30, 'n': 30
        },
        {
            'title': '高无风险利率: r=4.41%, rf=5%, θ=30%, n=30',
            'r': 0.0441, 'rf': 0.05, 'theta': 0.30, 'n': 30
        },
        {
            'title': '低无风险利率: r=4.41%, rf=1%, θ=30%, n=30',
            'r': 0.0441, 'rf': 0.01, 'theta': 0.30, 'n': 30
        },
        {
            'title': '高首付: r=4.41%, rf=3%, θ=50%, n=30',
            'r': 0.0441, 'rf': 0.03, 'theta': 0.50, 'n': 30
        },
        {
            'title': '低首付: r=4.41%, rf=3%, θ=20%, n=30',
            'r': 0.0441, 'rf': 0.03, 'theta': 0.20, 'n': 30
        },
        {
            'title': '短贷款期限: r=4.41%, rf=3%, θ=30%, n=15',
            'r': 0.0441, 'rf': 0.03, 'theta': 0.30, 'n': 15
        },
        {
            'title': '利率差 (r>rf): r=6%, rf=2%, θ=30%, n=30',
            'r': 0.06, 'rf': 0.02, 'theta': 0.30, 'n': 30
        },
        {
            'title': '利率相等 (r≈rf): r=3.5%, rf=3.5%, θ=30%, n=30',
            'r': 0.035, 'rf': 0.035, 'theta': 0.30, 'n': 30
        }
    ]
    
    figures = []
    
    for config in configs:
        # Create parameter grid
        phi_values = np.linspace(0.1, 1.0, 25)  # 25 points for φ
        alpha_values = np.linspace(0.005, 0.05, 25)  # 25 points for α (0.5% to 5%)
        
        # Calculate β* for each combination
        z_values = []
        for alpha in alpha_values:
            row = []
            for phi in phi_values:
                params = {
                    'price': base_params.get('price', 5000000),
                    'rent_monthly': alpha * base_params.get('price', 5000000) / 12,
                    'down_payment_pct': config['theta'],
                    'mortgage_rate': config['r'],
                    'risk_free_rate': config['rf'],
                    'mortgage_years': config['n'],
                    'phi': phi,
                    'inflation_rate': base_params.get('inflation_rate', 0.0)
                }
                try:
                    result = run_analysis(params)
                    row.append(result['beta_star_formula'])
                except:
                    row.append(np.nan)
            z_values.append(row)
        
        # Create heatmap with contour
        fig = go.Figure()
        
        # Add heatmap
        fig.add_trace(go.Heatmap(
            z=z_values,
            x=phi_values,
            y=alpha_values * 100,  # Convert to percentage for display
            colorscale='RdYlGn_r',  # Red (high β*) -> Yellow -> Green (low β*)
            colorbar=dict(title='β*'),
            hovertemplate='φ: %{x:.2f}<br>α: %{y:.2f}%<br>β*: %{z:.3f}<extra></extra>',
            name='热力图'
        ))
        
        # Add contour lines
        fig.add_trace(go.Contour(
            z=z_values,
            x=phi_values,
            y=alpha_values * 100,
            contours_coloring='lines',
            line_width=2,
            contours=dict(
                start=0.8,
                end=3.0,
                size=0.2,
                showlabels=True,
                labelfont=dict(size=9, color='white')
            ),
            showscale=False,
            hoverinfo='skip',
            name='等高线'
        ))
        
        fig.update_layout(
            title=config['title'],
            xaxis_title='持有期比例 φ',
            yaxis_title='租售比 α (%)',
            height=500,
            width=700,
            xaxis=dict(tickformat='.2f'),
            yaxis=dict(tickformat='.2f')
        )
        
        figures.append(fig)
    
    return figures


def plot_custom_heatmap(base_params, x_var, y_var, show_contour=True):
    """
    Generate a custom heatmap with user-specified X and Y axes.
    
    Args:
        base_params: Base parameter dictionary
        x_var: Variable for X axis ('phi', 'alpha', 'theta', 'mortgage_rate', 'risk_free_rate', 'inflation_rate')
        y_var: Variable for Y axis
        show_contour: Whether to show contour lines
    
    Returns:
        Plotly figure object
    """
    
    # Define variable ranges and labels
    var_config = {
        'phi': {'range': np.linspace(0.1, 1.0, 20), 'label': '持有期比例 φ', 'format': '{:.2f}'},
        'alpha': {'range': np.linspace(0.005, 0.05, 20), 'label': '租售比 α', 'format': '{:.3f}'},
        'theta': {'range': np.linspace(0.2, 0.7, 20), 'label': '首付比例 θ', 'format': '{:.2f}'},
        'mortgage_rate': {'range': np.linspace(0.02, 0.07, 20), 'label': '房贷利率 r', 'format': '{:.3f}'},
        'risk_free_rate': {'range': np.linspace(0.01, 0.06, 20), 'label': '无风险利率 rf', 'format': '{:.3f}'},
        'inflation_rate': {'range': np.linspace(0.0, 0.08, 20), 'label': '通胀率 π', 'format': '{:.3f}'}
    }
    
    x_values = var_config[x_var]['range']
    y_values = var_config[y_var]['range']
    
    # Calculate β* for each combination
    z_values = []
    for y_val in y_values:
        row = []
        for x_val in x_values:
            # Build params
            params = base_params.copy()
            
            # Map variable names to param keys
            var_map = {
                'phi': 'phi',
                'alpha': None,  # Special handling needed
                'theta': 'down_payment_pct',
                'mortgage_rate': 'mortgage_rate',
                'risk_free_rate': 'risk_free_rate',
                'inflation_rate': 'inflation_rate'
            }
            
            # Set X variable
            if x_var == 'alpha':
                params['rent_monthly'] = x_val * params['price'] / 12
            else:
                params[var_map[x_var]] = x_val
            
            # Set Y variable
            if y_var == 'alpha':
                params['rent_monthly'] = y_val * params['price'] / 12
            else:
                params[var_map[y_var]] = y_val
            
            try:
                result = run_analysis(params)
                row.append(result['beta_star_formula'])
            except:
                row.append(np.nan)
        z_values.append(row)
    
    # Create figure
    fig = go.Figure()
    
    # Add heatmap
    fig.add_trace(go.Heatmap(
        z=z_values,
        x=x_values,
        y=y_values,
        colorscale='RdYlGn_r',
        colorbar=dict(title='β*'),
        hovertemplate=f'{var_config[x_var]["label"]}: %{{x:.3f}}<br>{var_config[y_var]["label"]}: %{{y:.3f}}<br>β*: %{{z:.3f}}<extra></extra>',
        name='Heatmap'
    ))
    
    # Add contour if requested
    if show_contour:
        fig.add_trace(go.Contour(
            z=z_values,
            x=x_values,
            y=y_values,
            contours_coloring='lines',
            line_width=2,
            contours=dict(
                start=0.8,
                end=3.0,
                size=0.3,
                showlabels=True,
                labelfont=dict(size=10, color='white')
            ),
            showscale=False,
            hoverinfo='skip',
            name='等高线'
        ))
    
    fig.update_layout(
        title=f'自定义热力图: {var_config[y_var]["label"]} vs {var_config[x_var]["label"]}',
        xaxis_title=var_config[x_var]['label'],
        yaxis_title=var_config[y_var]['label'],
        height=600,
        width=800,
        xaxis=dict(tickformat='.3f'),
        yaxis=dict(tickformat='.3f')
    )
    
    return fig


def plot_phi_vs_inflation_heatmap(base_params):
    """
    Special heatmap: Holding Period (φ) vs Inflation Rate (π).
    
    Args:
        base_params: Base parameter dictionary
    
    Returns:
        Plotly figure object
    """
    
    phi_values = np.linspace(0.1, 1.0, 30)
    pi_values = np.linspace(0.0, 0.08, 30)
    
    z_values = []
    for pi in pi_values:
        row = []
        for phi in phi_values:
            params = base_params.copy()
            params['phi'] = phi
            params['inflation_rate'] = pi
            try:
                result = run_analysis(params)
                row.append(result['beta_star_formula'])
            except:
                row.append(np.nan)
        z_values.append(row)
    
    fig = go.Figure()
    
    fig.add_trace(go.Heatmap(
        z=z_values,
        x=phi_values,
        y=pi_values * 100,  # Convert to percentage
        colorscale='RdYlGn_r',
        colorbar=dict(title='β*'),
        hovertemplate='φ: %{x:.2f}<br>π: %{y:.1f}%<br>β*: %{z:.3f}<extra></extra>'
    ))
    
    fig.add_trace(go.Contour(
        z=z_values,
        x=phi_values,
        y=pi_values * 100,
        contours_coloring='lines',
        line_width=2,
        contours=dict(
            start=0.8,
            end=2.5,
            size=0.2,
            showlabels=True,
            labelfont=dict(size=10, color='white')
        ),
        showscale=False,
        hoverinfo='skip'
    ))
    
    fig.update_layout(
        title='持有期和通胀对 β* 的影响',
        xaxis_title='持有期比例 φ',
        yaxis_title='通胀率 π (%)',
        height=600,
        xaxis=dict(tickformat='.2f'),
        yaxis=dict(tickformat='.1f')
    )
    
    return fig
