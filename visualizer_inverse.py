"""
Inverse/Reverse Heatmap Visualization
Solves for a target parameter given a fixed beta* value.
"""

import plotly.graph_objects as go
import numpy as np
from analyzer import reverse_calculate
from utils import filter_model_params


def plot_inverse_heatmap(base_params, target_beta, solve_for, x_var, y_var, show_contour=True):
    """
    Generate inverse heatmap: solve for 'solve_for' parameter given target beta*.
    
    Args:
        base_params: Base parameter dictionary
        target_beta: Target β* value (e.g., 1.5)
        solve_for: Parameter to solve for ('mortgage_rate', 'risk_free_rate', 'phi', 'theta')
        x_var: Variable for X axis
        y_var: Variable for Y axis
        show_contour: Whether to show contour lines
    
    Returns:
        Plotly figure object
    """
    
    # Define variable ranges and labels
    var_config = {
        'phi': {'range': np.linspace(0.1, 1.0, 20), 'label': 'φ (持有期比例)', 'format': '{:.2f}'},
        'alpha': {'range': np.linspace(0.005, 0.05, 20), 'label': 'α (租售比)', 'format': '{:.3f}'},
        'theta': {'range': np.linspace(0.2, 0.7, 20), 'label': 'θ (首付比例)', 'format': '{:.2f}'},
        'mortgage_rate': {'range': np.linspace(0.02, 0.07, 20), 'label': 'r (房贷利率)', 'format': '{:.3f}'},
        'risk_free_rate': {'range': np.linspace(0.01, 0.06, 20), 'label': 'rf (无风险利率)', 'format': '{:.3f}'},
        'inflation_rate': {'range': np.linspace(0.0, 0.08, 20), 'label': 'π (通胀率)', 'format': '{:.3f}'}
    }
    
    solve_for_label = {
        'mortgage_rate': 'r (房贷利率)',
        'risk_free_rate': 'rf (无风险利率)',
        'phi': 'φ (持有期比例)',
        'theta': 'θ (首付比例)',
        'alpha': 'α (租售比)',
        'inflation_rate': 'π (通胀率)'
    }
    
    x_values = var_config[x_var]['range']
    y_values = var_config[y_var]['range']
    
    # Calculate solved parameter for each combination
    z_values = []
    print(f"\n🔄 Solving for {solve_for_label[solve_for]} given β* = {target_beta}")
    print(f"   Varying: {var_config[x_var]['label']} × {var_config[y_var]['label']}")
    
    total_points = len(y_values) * len(x_values)
    computed = 0
    
    for y_val in y_values:
        row = []
        for x_val in x_values:
            # Build params with X and Y values
            params = base_params.copy()
            
            # Set X variable
            if x_var == 'alpha':
                params['rent_monthly'] = x_val * params['price'] / 12
            elif x_var == 'inflation_rate':
                params['inflation_rate'] = x_val
            elif x_var == 'phi':
                params['phi'] = x_val
            elif x_var == 'theta':
                params['down_payment_pct'] = x_val
            elif x_var == 'mortgage_rate':
                params['mortgage_rate'] = x_val
            elif x_var == 'risk_free_rate':
                params['risk_free_rate'] = x_val
            
            # Set Y variable
            if y_var == 'alpha':
                params['rent_monthly'] = y_val * params['price'] / 12
            elif y_var == 'inflation_rate':
                params['inflation_rate'] = y_val
            elif y_var == 'phi':
                params['phi'] = y_val
            elif y_var == 'theta':
                params['down_payment_pct'] = y_val
            elif y_var == 'mortgage_rate':
                params['mortgage_rate'] = y_val
            elif y_var == 'risk_free_rate':
                params['risk_free_rate'] = y_val
            
            # Solve for the target parameter
            try:
                result = reverse_calculate(target_beta, params, solve_for)
                if result is not None:
                    row.append(result)
                else:
                    row.append(np.nan)
            except:
                row.append(np.nan)
            
            computed += 1
            if computed % 50 == 0:
                print(f"   Progress: {computed}/{total_points} points ({computed*100//total_points}%)")
        
        z_values.append(row)
    
    print(f"✓ Computation complete: {total_points} points")
    
    # Create figure
    fig = go.Figure()
    
    # Add heatmap
    fig.add_trace(go.Heatmap(
        z=z_values,
        x=x_values,
        y=y_values,
        colorscale='Viridis',
        colorbar=dict(title=solve_for_label[solve_for]),
        hovertemplate=f'{var_config[x_var]["label"]}: %{{x:.3f}}<br>{var_config[y_var]["label"]}: %{{y:.3f}}<br>{solve_for_label[solve_for]}: %{{z:.4f}}<extra></extra>',
        name='热力图'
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
                showlabels=True,
                labelfont=dict(size=10, color='white')
            ),
            showscale=False,
            hoverinfo='skip',
            name='等高线'
        ))
    
    title = f'反向热力图: 求解 {solve_for_label[solve_for]} (β* = {target_beta})<br>' + \
            f'<sub>给定 {var_config[x_var]["label"]} 和 {var_config[y_var]["label"]}</sub>'
    
    fig.update_layout(
        title=title,
        xaxis_title=var_config[x_var]['label'],
        yaxis_title=var_config[y_var]['label'],
        height=600,
        width=800,
        xaxis=dict(tickformat='.3f'),
        yaxis=dict(tickformat='.3f')
    )
    
    return fig

