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
            'title': 'Baseline: r=4.41%, rf=3%, θ=30%, n=30',
            'r': 0.0441, 'rf': 0.03, 'theta': 0.30, 'n': 30
        },
        {
            'title': 'High Mortgage Rate: r=6%, rf=3%, θ=30%, n=30',
            'r': 0.06, 'rf': 0.03, 'theta': 0.30, 'n': 30
        },
        {
            'title': 'Low Mortgage Rate: r=3%, rf=3%, θ=30%, n=30',
            'r': 0.03, 'rf': 0.03, 'theta': 0.30, 'n': 30
        },
        {
            'title': 'High Risk-Free Rate: r=4.41%, rf=5%, θ=30%, n=30',
            'r': 0.0441, 'rf': 0.05, 'theta': 0.30, 'n': 30
        },
        {
            'title': 'Low Risk-Free Rate: r=4.41%, rf=1%, θ=30%, n=30',
            'r': 0.0441, 'rf': 0.01, 'theta': 0.30, 'n': 30
        },
        {
            'title': 'High Down Payment: r=4.41%, rf=3%, θ=50%, n=30',
            'r': 0.0441, 'rf': 0.03, 'theta': 0.50, 'n': 30
        },
        {
            'title': 'Low Down Payment: r=4.41%, rf=3%, θ=20%, n=30',
            'r': 0.0441, 'rf': 0.03, 'theta': 0.20, 'n': 30
        },
        {
            'title': 'Short Mortgage Term: r=4.41%, rf=3%, θ=30%, n=15',
            'r': 0.0441, 'rf': 0.03, 'theta': 0.30, 'n': 15
        },
        {
            'title': 'Rate Spread (r>rf): r=6%, rf=2%, θ=30%, n=30',
            'r': 0.06, 'rf': 0.02, 'theta': 0.30, 'n': 30
        },
        {
            'title': 'Rate Parity (r≈rf): r=3.5%, rf=3.5%, θ=30%, n=30',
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
                    row.append(result['beta_star'])
                except:
                    row.append(np.nan)
            z_values.append(row)
        
        # Create heatmap with contour
        fig = go.Figure()
        
        # Add heatmap
        fig.add_trace(go.Heatmap(
            z=z_values,
            x=[f"{phi:.2f}" for phi in phi_values],
            y=[f"{alpha*100:.2f}%" for alpha in alpha_values],
            colorscale='RdYlGn_r',
            colorbar=dict(title='β*'),
            name='Heatmap'
        ))
        
        # Add contour lines
        fig.add_trace(go.Contour(
            z=z_values,
            x=[f"{phi:.2f}" for phi in phi_values],
            y=[f"{alpha*100:.2f}%" for alpha in alpha_values],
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
            name='Contour'
        ))
        
        # Add decision boundary at β*=1.5
        fig.add_hline(
            y=2.5,  # Approximate index for α≈1.68%
            line_dash="dash",
            line_color="yellow",
            annotation_text="Typical α≈1.68%",
            annotation_position="right"
        )
        
        fig.update_layout(
            title=config['title'],
            xaxis_title='Holding Period Ratio φ',
            yaxis_title='Rent-to-Price Ratio α',
            height=500,
            width=700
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
        'phi': {'range': np.linspace(0.1, 1.0, 20), 'label': 'Holding Period Ratio φ', 'format': '{:.2f}'},
        'alpha': {'range': np.linspace(0.005, 0.05, 20), 'label': 'Rent-to-Price Ratio α', 'format': '{:.3f}'},
        'theta': {'range': np.linspace(0.2, 0.7, 20), 'label': 'Down Payment Ratio θ', 'format': '{:.2f}'},
        'mortgage_rate': {'range': np.linspace(0.02, 0.07, 20), 'label': 'Mortgage Rate r', 'format': '{:.3f}'},
        'risk_free_rate': {'range': np.linspace(0.01, 0.06, 20), 'label': 'Risk-Free Rate rf', 'format': '{:.3f}'},
        'inflation_rate': {'range': np.linspace(0.0, 0.08, 20), 'label': 'Inflation Rate π', 'format': '{:.3f}'}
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
                row.append(result['beta_star'])
            except:
                row.append(np.nan)
        z_values.append(row)
    
    # Create figure
    fig = go.Figure()
    
    # Add heatmap
    x_labels = [var_config[x_var]['format'].format(x) for x in x_values]
    y_labels = [var_config[y_var]['format'].format(y) for y in y_values]
    
    fig.add_trace(go.Heatmap(
        z=z_values,
        x=x_labels,
        y=y_labels,
        colorscale='RdYlGn_r',
        colorbar=dict(title='β*'),
        name='Heatmap'
    ))
    
    # Add contour if requested
    if show_contour:
        fig.add_trace(go.Contour(
            z=z_values,
            x=x_labels,
            y=y_labels,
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
            name='Contour'
        ))
    
    fig.update_layout(
        title=f'Custom Heatmap: {var_config[y_var]["label"]} vs {var_config[x_var]["label"]}',
        xaxis_title=var_config[x_var]['label'],
        yaxis_title=var_config[y_var]['label'],
        height=600,
        width=800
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
                row.append(result['beta_star'])
            except:
                row.append(np.nan)
        z_values.append(row)
    
    fig = go.Figure()
    
    fig.add_trace(go.Heatmap(
        z=z_values,
        x=[f"{phi:.2f}" for phi in phi_values],
        y=[f"{pi*100:.1f}%" for pi in pi_values],
        colorscale='RdYlGn_r',
        colorbar=dict(title='β*')
    ))
    
    fig.add_trace(go.Contour(
        z=z_values,
        x=[f"{phi:.2f}" for phi in phi_values],
        y=[f"{pi*100:.1f}%" for pi in pi_values],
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
        title='Impact of Holding Period and Inflation on β*',
        xaxis_title='Holding Period Ratio φ',
        yaxis_title='Inflation Rate π',
        height=600
    )
    
    return fig
