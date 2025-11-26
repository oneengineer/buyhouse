import sys
import argparse
import streamlit as st
import pandas as pd
import numpy as np
from analyzer import run_analysis, HouseDecisionModel, reverse_calculate
from visualizer import (
    plot_wealth_comparison, plot_sensitivity, plot_decision_boundary, 
    plot_beta_decomposition, plot_case_comparison, plot_holding_period_analysis,
    plot_inflation_analysis
)
from visualizer_advanced import plot_custom_heatmap
from visualizer_inverse import plot_inverse_heatmap
from utils import load_config, format_currency, format_percentage, filter_model_params

def is_streamlit():
    """Check if running in Streamlit context."""
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        return get_script_run_ctx() is not None
    except:
        return False


def run_cli():
    """Command-line interface for generating heatmaps."""
    parser = argparse.ArgumentParser(
        description='Buy vs Rent Decision Analysis - CLI Mode',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Forward mode: Generate default heatmap showing β* (phi vs alpha)
  python main.py --cli
  
  # Specify custom axes
  python main.py --cli --x-axis phi --y-axis mortgage_rate
  
  # Inverse mode: Solve for mortgage rate r given β*=1.5 (alpha vs inflation)
  python main.py --cli --mode inverse --x-axis alpha --y-axis inflation_rate --z-axis mortgage_rate --target-beta 1.5
  
  # Save as PNG
  python main.py --cli --output heatmap.png
  
  # Custom parameters
  python main.py --cli --price 5000000 --rent 7000 --mortgage-rate 0.0441
        '''
    )
    
    parser.add_argument('--cli', action='store_true', help='Run in CLI mode (required)')
    parser.add_argument('--mode', choices=['forward', 'inverse'], default='forward',
                       help='Heatmap mode: forward (show β*) or inverse (solve for parameter given β*)')
    parser.add_argument('--x-axis', default='phi', 
                       choices=['phi', 'alpha', 'theta', 'mortgage_rate', 'risk_free_rate', 'inflation_rate'],
                       help='X-axis parameter (default: phi)')
    parser.add_argument('--y-axis', default='alpha',
                       choices=['phi', 'alpha', 'theta', 'mortgage_rate', 'risk_free_rate', 'inflation_rate'],
                       help='Y-axis parameter (default: alpha)')
    parser.add_argument('--z-axis', default='mortgage_rate',
                       choices=['phi', 'alpha', 'theta', 'mortgage_rate', 'risk_free_rate', 'inflation_rate'],
                       help='Z-axis parameter (inverse mode only, default: mortgage_rate)')
    parser.add_argument('--target-beta', type=float, default=1.5,
                       help='Target β* value for inverse mode (default: 1.5)')
    parser.add_argument('--output', '-o', default='heatmap.html',
                       help='Output file path (.html or .png, default: heatmap.html)')
    parser.add_argument('--scenario', default='Shanghai 2016 (Baseline)',
                       help='Scenario name from config (default: Shanghai 2016 (Baseline))')
    parser.add_argument('--show-contour', action='store_true', default=True,
                       help='Show contour lines (default: True)')
    parser.add_argument('--no-contour', action='store_true',
                       help='Hide contour lines')
    
    # Parameter overrides
    parser.add_argument('--price', type=float, help='House price (CNY)')
    parser.add_argument('--rent', type=float, help='Monthly rent (CNY)')
    parser.add_argument('--down-payment', type=float, help='Down payment ratio (0-1)')
    parser.add_argument('--mortgage-rate', type=float, help='Mortgage rate (0-1)')
    parser.add_argument('--risk-free-rate', type=float, help='Risk-free rate (0-1)')
    parser.add_argument('--mortgage-years', type=int, help='Mortgage term in years')
    parser.add_argument('--phi', type=float, help='Holding period ratio (0-1)')
    parser.add_argument('--inflation', type=float, help='Inflation rate (0-1)')
    
    args = parser.parse_args()
    
    if not args.cli:
        print("Error: Use --cli flag to run in CLI mode, or run with streamlit: streamlit run main.py")
        sys.exit(1)
    
    if args.x_axis == args.y_axis:
        print(f"Error: X-axis and Y-axis cannot be the same ({args.x_axis})")
        sys.exit(1)
    
    # Load configuration
    print("📊 Loading configuration...")
    defaults = load_config()
    
    if args.scenario not in defaults:
        print(f"Warning: Scenario '{args.scenario}' not found, using first available scenario")
        args.scenario = list(defaults.keys())[0]
    
    scenario = defaults[args.scenario]
    print(f"✓ Using scenario: {args.scenario}")
    
    # Build parameters
    params = {
        'price': args.price or scenario['price'],
        'rent_monthly': args.rent or scenario['rent_monthly'],
        'down_payment_pct': args.down_payment or scenario['down_payment_pct'],
        'mortgage_rate': args.mortgage_rate or scenario['mortgage_rate'],
        'risk_free_rate': args.risk_free_rate or scenario['risk_free_rate'],
        'mortgage_years': args.mortgage_years or scenario['mortgage_years'],
        'phi': args.phi or scenario.get('phi', 0.33),
        'inflation_rate': args.inflation or scenario.get('inflation_rate', 0.0)
    }
    
    print(f"\n📈 Generating heatmap...")
    print(f"   Mode: {args.mode}")
    print(f"   X-axis: {args.x_axis}")
    print(f"   Y-axis: {args.y_axis}")
    
    # Generate heatmap based on mode
    show_contour = not args.no_contour
    
    if args.mode == 'inverse':
        print(f"   Z-axis (solve for): {args.z_axis}")
        print(f"   Target β*: {args.target_beta}")
        print(f"   Contour: {show_contour}")
        fig = plot_inverse_heatmap(params, args.target_beta, args.z_axis, 
                                   args.x_axis, args.y_axis, show_contour)
    else:  # forward mode
        print(f"   Z-axis: β* (盈亏平衡倍数)")
        print(f"   Contour: {show_contour}")
        fig = plot_custom_heatmap(params, args.x_axis, args.y_axis, show_contour)
    
    # Save output
    output_path = args.output
    print(f"\n💾 Saving to: {output_path}")
    
    if output_path.endswith('.html'):
        fig.write_html(output_path)
        print(f"✅ HTML file saved successfully!")
        print(f"   Open in browser: file://{output_path}")
    elif output_path.endswith('.png'):
        try:
            # Requires kaleido package
            fig.write_image(output_path, width=1200, height=800)
            print(f"✅ PNG file saved successfully!")
        except Exception as e:
            print(f"❌ Error saving PNG: {e}")
            print(f"   Install kaleido: pip install kaleido")
            print(f"   Falling back to HTML...")
            html_path = output_path.replace('.png', '.html')
            fig.write_html(html_path)
            print(f"✅ HTML file saved to: {html_path}")
    else:
        print(f"⚠️  Unknown format, saving as HTML")
        fig.write_html(output_path + '.html')
        print(f"✅ File saved to: {output_path}.html")
    
    # Print summary
    print(f"\n📋 Parameters used:")
    print(f"   Price: ¥{params['price']:,.0f}")
    print(f"   Rent: ¥{params['rent_monthly']:,.0f}/month")
    print(f"   Down payment: {params['down_payment_pct']*100:.0f}%")
    print(f"   Mortgage rate: {params['mortgage_rate']*100:.2f}%")
    print(f"   Risk-free rate: {params['risk_free_rate']*100:.2f}%")
    print(f"   Mortgage years: {params['mortgage_years']}")
    print(f"   Phi (φ): {params['phi']:.2f}")
    print(f"   Inflation: {params['inflation_rate']*100:.2f}%")
    
    print(f"\n✨ Done!")


def create_comparison_table(df_sim, params, model, show_formula, beta_star):
    """Create a unified comparison table for rent vs buy strategies."""
    import pandas as pd
    
    data = []
    
    # Year 0: Initial state
    house_price = params['price']
    down_payment = house_price * params['down_payment_pct']
    initial_loan = house_price * (1 - params['down_payment_pct'])
    
    if show_formula:
        data.append({
            '年份': 0,
            '🏠 收入': f"首付 = {house_price:,.0f} × {params['down_payment_pct']:.1%}",
            '🏠 支出': '0',
            '🏠 净值': f"{down_payment:,.0f}",
            '🏡 资产': f"房价 = {house_price:,.0f}",
            '🏡 负债': f"贷款 = {house_price:,.0f} × {1-params['down_payment_pct']:.1%}",
            '🏡 支出': '0',
            '🏡 净值': f"{down_payment:,.0f}"
        })
    else:
        data.append({
            '年份': 0,
            '🏠 收入': down_payment,
            '🏠 支出': 0,
            '🏠 净值': down_payment,
            '🏡 资产': house_price,
            '🏡 负债': initial_loan,
            '🏡 支出': 0,
            '🏡 净值': down_payment
        })
    
    # Subsequent years
    wealth_rent = down_payment
    wealth_buy = down_payment  # After selling, buy strategy wealth
    monthly_payment = model.calculate_monthly_payment()
    annual_payment = monthly_payment * 12
    n = params['mortgage_years']
    h = params['holding_years']
    current_rent = params['rent_monthly'] * 12
    
    # Years 1 to h (holding period)
    for idx, row in df_sim.iterrows():
        year = int(row['Year'])
        rent_paid = row['Rent_Paid']
        mortgage_paid = row['Mortgage_Paid']
        remaining_loan = row['Remaining_Loan']
        
        # Rent strategy
        wealth_rent = row['Wealth_Rent']
        cash_flow_diff = mortgage_paid - rent_paid
        
        # Buy strategy
        house_value = house_price * (beta_star ** (year / h))
        net_asset_buy = house_value - remaining_loan
        
        # Update current rent for next iteration
        current_rent = rent_paid
        
        if show_formula:
            data.append({
                '年份': year,
                '🏠 收入': f"投资收益 + ({mortgage_paid:,.0f} - {rent_paid:,.0f})",
                '🏠 支出': f"{rent_paid:,.0f}",
                '🏠 净值': f"{wealth_rent:,.0f}",
                '🏡 资产': f"{house_price:,.0f} × {beta_star:.3f}^({year}/{h})",
                '🏡 负债': f"{remaining_loan:,.0f}",
                '🏡 支出': f"{annual_payment:,.0f}",
                '🏡 净值': f"{house_value:,.0f} - {remaining_loan:,.0f}"
            })
        else:
            data.append({
                '年份': year,
                '🏠 收入': wealth_rent * params['risk_free_rate'] + cash_flow_diff,
                '🏠 支出': rent_paid,
                '🏠 净值': wealth_rent,
                '🏡 资产': house_value,
                '🏡 负债': remaining_loan,
                '🏡 支出': annual_payment,
                '🏡 净值': net_asset_buy
            })
        
        # Save the final wealth_buy at year h (proceeds from sale)
        if year == h:
            wealth_buy = net_asset_buy
    
    # Years h+1 to n (after selling house, buy strategy now rents too)
    for year in range(h + 1, n + 1):
        # Update rent with inflation
        current_rent *= (1 + params['inflation_rate'])
        
        # Rent strategy: continues as before
        wealth_rent = wealth_rent * (1 + params['risk_free_rate']) - current_rent
        
        # Buy strategy: now also renting, investing the proceeds
        wealth_buy = wealth_buy * (1 + params['risk_free_rate']) - current_rent
        
        if show_formula:
            data.append({
                '年份': year,
                '🏠 收入': f"投资收益",
                '🏠 支出': f"{current_rent:,.0f}",
                '🏠 净值': f"{wealth_rent:,.0f}",
                '🏡 资产': f"已售房 (投资收益)",
                '🏡 负债': f"0",
                '🏡 支出': f"{current_rent:,.0f}",
                '🏡 净值': f"{wealth_buy:,.0f}"
            })
        else:
            data.append({
                '年份': year,
                '🏠 收入': wealth_rent * params['risk_free_rate'],
                '🏠 支出': current_rent,
                '🏠 净值': wealth_rent,
                '🏡 资产': wealth_buy,  # Invested cash
                '🏡 负债': 0,
                '🏡 支出': current_rent,
                '🏡 净值': wealth_buy
            })
    
    df = pd.DataFrame(data)
    
    # Apply styling
    def style_table(df):
        # Create a styler object
        styles = []
        
        # Style for rent columns (light blue)
        rent_cols = ['🏠 收入', '🏠 支出', '🏠 净值']
        # Style for buy columns (light orange)
        buy_cols = ['🏡 资产', '🏡 负债', '🏡 支出', '🏡 净值']
        
        # Format numbers
        if not show_formula:
            format_dict = {
                '🏠 收入': '{:,.0f}',
                '🏠 支出': '{:,.0f}',
                '🏠 净值': '{:,.0f}',
                '🏡 资产': '{:,.0f}',
                '🏡 负债': '{:,.0f}',
                '🏡 支出': '{:,.0f}',
                '🏡 净值': '{:,.0f}'
            }
            styled = df.style.format(format_dict, na_rep="-")
        else:
            styled = df.style
        
        # Apply background colors
        styled = styled.set_properties(subset=rent_cols, **{
            'background-color': '#e3f2fd',
            'border': '1px solid #90caf9'
        })
        styled = styled.set_properties(subset=buy_cols, **{
            'background-color': '#fff3e0',
            'border': '1px solid #ffb74d'
        })
        styled = styled.set_properties(subset=['年份'], **{
            'background-color': '#f5f5f5',
            'font-weight': 'bold',
            'border': '1px solid #ccc'
        })
        
        # Highlight the row where house is sold (year h)
        def highlight_sale_row(row):
            if row['年份'] == h:
                return ['background-color: #fff9c4; font-weight: bold; border: 2px solid #fbc02d'] * len(row)
            return [''] * len(row)
        
        styled = styled.apply(highlight_sale_row, axis=1)
        
        return styled
    
    return style_table(df)


def run_streamlit():
    """Run Streamlit web interface."""
    st.set_page_config(page_title="买房决策分析工具", layout="wide")
    
    st.title("🏠 买房 vs 租房决策分析工具")
    st.markdown("基于 **Beta* (β*)** 经济学框架")
    
    # --- Sidebar: Configuration ---
    st.sidebar.header("配置参数")
    
    # Calculation Mode
    calc_mode = st.sidebar.radio("计算模式", ["正向计算β*", "反向推算参数"])

    # Load Defaults
    defaults = load_config()
    scenario_name = st.sidebar.selectbox("场景选择", list(defaults.keys()))
    scenario = defaults[scenario_name]

    # Input Parameters
    st.sidebar.subheader("市场参数")
    price = st.sidebar.number_input("购买时房价 (CNY)", value=scenario['price'], step=100000, 
                                    help="买房时的房价")
    current_price = st.sidebar.number_input("当前房价 (CNY)", value=scenario['price'], step=100000,
                                           help="当前市场房价，用于计算实际增值倍数 β")
    rent = st.sidebar.number_input("月租金 (CNY)", value=scenario['rent_monthly'], step=100)
    inflation = st.sidebar.slider("通胀率 π", 0.0, 10.0, scenario.get('inflation_rate', 0.0)*100, 0.01, format="%.2f%%") / 100
    
    st.sidebar.subheader("贷款参数")
    down_payment_pct = st.sidebar.slider("首付比例 θ", 10.0, 80.0, scenario['down_payment_pct']*100, 1.0, format="%.1f%%") / 100
    mortgage_rate = st.sidebar.slider("房贷利率 r", 1.0, 10.0, scenario['mortgage_rate']*100, 0.01, format="%.2f%%") / 100
    mortgage_years = st.sidebar.number_input("贷款年限 n (年)", value=scenario['mortgage_years'], min_value=5, max_value=30)
    
    st.sidebar.subheader("投资参数")
    risk_free_rate = st.sidebar.slider("无风险收益率 rf", 0.0, 10.0, scenario['risk_free_rate']*100, 0.01, format="%.2f%%") / 100
    phi = st.sidebar.slider("持有期比例 φ", 0.10, 1.0, scenario.get('phi', 0.33), 0.01, 
                            help="φ = 实际持有年数 / 贷款年限")
    holding_years = int(phi * mortgage_years)
    st.sidebar.caption(f"📅 实际持有期: {holding_years} 年")

    # Construct Params Dictionary
    params = {
        'price': price,
        'rent_monthly': rent,
        'down_payment_pct': down_payment_pct,
        'mortgage_rate': mortgage_rate,
        'risk_free_rate': risk_free_rate,
        'mortgage_years': mortgage_years,
        'phi': phi,
        'holding_years': holding_years,
        'inflation_rate': inflation
    }

    # --- Main Content Based on Mode ---

    if calc_mode == "正向计算β*":
        # --- Core Analysis ---
        results = run_analysis(params)
        beta_star = results['beta_star_formula']
        beta_star_sim = results['beta_star_sim']
        model = results['model']

        # --- Main Dashboard ---

        # Top Metrics
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.metric("Beta* (盈亏平衡倍数)", f"{beta_star:.3f}", 
                     help="需要的房价增值倍数才能与租房持平")
        with col2:
            actual_beta = current_price / price
            delta_vs_beta_star = actual_beta - beta_star
            st.metric("实际 Beta (当前倍数)", f"{actual_beta:.3f}", 
                     delta=f"{delta_vs_beta_star:+.3f}",
                     delta_color="normal" if delta_vs_beta_star >= 0 else "inverse",
                     help="当前房价相对购买时的增值倍数")
        with col3:
            req_appreciation = (beta_star - 1) * 100
            st.metric("所需总增值", f"{req_appreciation:.1f}%")
        with col4:
            cagr = (beta_star**(1/holding_years) - 1) * 100 if holding_years > 0 else 0
            st.metric("所需年化收益率 (CAGR)", f"{cagr:.2f}%")
        with col5:
            rent_ratio = (rent * 12) / price * 100
            st.metric("租售比 α", f"{rent_ratio:.2f}%")
    
        # Decision Recommendation
        if beta_star < 1.0:
            st.success("✅ **强烈建议买房**: 即使房价下跌也能盈亏平衡！")
        elif beta_star < 1.3:
            st.success("✅ **建议买房**: 需要适度的房价增值。")
        elif beta_star < 1.7:
            st.warning("⚠️ **谨慎考虑**: 需要较大幅度的房价增值。")
        else:
            st.error("❌ **建议租房**: 需要不现实的房价增值。")
    
        # Discrepancy Check
        if abs(beta_star - beta_star_sim) > 0.01:
            st.info(f"ℹ️ 公式计算={beta_star:.3f}, 模拟计算={beta_star_sim:.3f}. 轻微差异可能由于通胀的复杂影响。")
    
        # Tabs
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📊 概览", "📈 分析", "🔍 敏感性", "🌐 热力图", "📚 理论"
        ])
    
        with tab1:
            st.subheader("财富对比")
            st.plotly_chart(plot_wealth_comparison(results['simulation_data'], beta_star, price), 
                           use_container_width=True)
        
            col_a, col_b = st.columns(2)
            with col_a:
                st.subheader("β* 四项分解")
                st.plotly_chart(plot_beta_decomposition(model), use_container_width=True)
        
            with col_b:
                st.subheader("多案例对比")
                st.plotly_chart(plot_case_comparison(), use_container_width=True)

        with tab2:
            st.subheader("持有期影响分析")
            st.plotly_chart(plot_holding_period_analysis(params), use_container_width=True)
        
            st.subheader("通胀影响分析")
            st.plotly_chart(plot_inflation_analysis(params), use_container_width=True)
        
            st.divider()
            with st.expander("📋 详细模拟数据", expanded=False):
                show_formula = st.checkbox("显示计算公式", value=False, 
                                          help="勾选后显示每个数字的计算过程")
                
                st.markdown("""
                <div style="text-align: center; margin-bottom: 10px;">
                    <span style="background-color: #e3f2fd; padding: 8px 40px; border-radius: 5px; 
                                 margin-right: 20px; font-weight: bold; border: 2px solid #90caf9;">
                        🏠 租房策略
                    </span>
                    <span style="background-color: #fff3e0; padding: 8px 40px; border-radius: 5px; 
                                 font-weight: bold; border: 2px solid #ffb74d;">
                        🏡 买房策略
                    </span>
                </div>
                """, unsafe_allow_html=True)
                
                # Enhanced simulation data
                df_sim = results['simulation_data'].copy()
                
                # Create unified comparison table
                styled_table = create_comparison_table(df_sim, params, model, show_formula, beta_star)
                st.dataframe(styled_table, use_container_width=True, height=500)
                
                # Add explanation
                st.markdown(f"""
                **📌 说明:**
                - **年份 0**: 初始状态（购房时）
                - **年份 1-{holding_years}**: 持有期内，买房策略持有房产并支付月供
                - **年份 {holding_years}** (黄色高亮): 🏡 **卖房时刻** - 买房策略在此卖出房产，获得净收益
                - **年份 {holding_years+1}-{mortgage_years}**: 卖房后，两种策略都是租房+投资，比较最终财富
                
                **🎯 盈亏平衡判断:** 如果在年份 {mortgage_years} 时，🏡净值 ≥ 🏠净值，则买房策略胜出
                """)

    
        with tab3:
            st.subheader("参数敏感性分析")
        
            col_s1, col_s2 = st.columns(2)
            with col_s1:
                # Interest Rate Sensitivity
                r_range = np.linspace(0.02, 0.07, 50)
                st.plotly_chart(plot_sensitivity(params, 'mortgage_rate', r_range, 
                               '房贷利率'), use_container_width=True)
            
            with col_s2:
                # Rent Ratio Sensitivity
                alpha_range = np.linspace(0.005, 0.04, 50)
                st.plotly_chart(plot_sensitivity(params, 'rent_to_price_ratio', 
                               alpha_range, '租售比'), use_container_width=True)
            
            col_s3, col_s4 = st.columns(2)
            with col_s3:
                # Down Payment Sensitivity
                theta_range = np.linspace(0.2, 0.6, 50)
                st.plotly_chart(plot_sensitivity(params, 'down_payment_pct', 
                               theta_range, '首付比例'), use_container_width=True)
            
            with col_s4:
                # Risk-free Rate Sensitivity
                rf_range = np.linspace(0.01, 0.06, 50)
                st.plotly_chart(plot_sensitivity(params, 'risk_free_rate', 
                               rf_range, '无风险利率'), use_container_width=True)
    
        with tab4:
            st.subheader("🌐 交互式热力图 - 自定义参数分析")
            st.markdown("**选择X轴和Y轴参数，探索不同参数组合下的β*分布**")
            st.markdown("Z轴固定为 **β*** (盈亏平衡房价倍数)，其他参数使用侧边栏当前设置")
        
            # Parameter selection in columns
            col_c1, col_c2, col_c3 = st.columns([2, 2, 1])
            with col_c1:
                x_var = st.selectbox("X轴参数 (横轴)", 
                                   ["phi", "alpha", "theta", "mortgage_rate", "risk_free_rate", "inflation_rate"],
                                   index=0,
                                   format_func=lambda x: {
                                       'phi': 'φ (持有期比例)',
                                       'alpha': 'α (租售比)',
                                       'theta': 'θ (首付比例)',
                                       'mortgage_rate': 'r (房贷利率)',
                                       'risk_free_rate': 'rf (无风险利率)',
                                       'inflation_rate': 'π (通胀率)'
                                   }[x])
            with col_c2:
                y_var = st.selectbox("Y轴参数 (纵轴)", 
                                   ["alpha", "phi", "mortgage_rate", "theta", "risk_free_rate", "inflation_rate"],
                                   index=0,
                                   format_func=lambda x: {
                                       'phi': 'φ (持有期比例)',
                                       'alpha': 'α (租售比)',
                                       'theta': 'θ (首付比例)',
                                       'mortgage_rate': 'r (房贷利率)',
                                       'risk_free_rate': 'rf (无风险利率)',
                                       'inflation_rate': 'π (通胀率)'
                                   }[x])
            with col_c3:
                show_contour_custom = st.checkbox("显示等高线", value=True, key='custom_contour')
        
            # Generate heatmap automatically
            if x_var != y_var:
                with st.spinner("🔄 生成热力图中..."):
                    fig_custom = plot_custom_heatmap(params, x_var, y_var, show_contour_custom)
                    st.plotly_chart(fig_custom, use_container_width=True)
                
                # Show current parameter values
                with st.expander("📌 当前参数设置 (固定值)", expanded=False):
                    st.markdown(f"""
                    - **房价 P**: ¥{params['price']:,.0f}
                    - **月租金**: ¥{params['rent_monthly']:,.0f}
                    - **首付比例 θ**: {params['down_payment_pct']*100:.0f}%
                    - **房贷利率 r**: {params['mortgage_rate']*100:.2f}%
                    - **无风险利率 rf**: {params['risk_free_rate']*100:.2f}%
                    - **贷款年限 n**: {params['mortgage_years']} 年
                    - **持有期比例 φ**: {params['phi']:.2f}
                    - **通胀率 π**: {params['inflation_rate']*100:.2f}%
                    """)
            else:
                st.error("⚠️ X轴和Y轴参数不能相同！请选择不同的参数。")
        
            st.divider()
        
            # Optional: Quick preset heatmaps
            with st.expander("📊 快速预设组合", expanded=False):
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("持有期 vs 租售比 (φ vs α)"):
                        st.session_state['x_var'] = 'phi'
                        st.session_state['y_var'] = 'alpha'
                        st.rerun()
                with col2:
                    if st.button("房贷利率 vs 持有期 (r vs φ)"):
                        st.session_state['x_var'] = 'mortgage_rate'
                        st.session_state['y_var'] = 'phi'
                        st.rerun()
    
        with tab5:
            st.markdown("""
            ## Beta* (β*) 模型理论
        
            **Beta* (β*)** 代表盈亏平衡房价倍数。
        
            ### 完整公式（4项）
        
            $$ \\beta^* = \\text{Term1} + \\text{Term2} + \\text{Term3} + \\text{Term4} $$
        
            其中：
        
            1. **Term1 (首付机会成本)**: $ \\theta \\cdot (1 + r_f)^h $
               - 首付款如果用于投资的未来价值
        
            2. **Term2 (现金流差额)**: $ (g - \\alpha) \\cdot A_h $
               - 月供与租金差额的累积价值
               - $ g $: 年化月供率, $ \\alpha $: 租售比, $ A_h $: 年金因子
        
            3. **Term3 (剩余贷款)**: $ \\rho $
               - 卖房时需要偿还的贷款余额（占房价比例）
        
            4. **Term4 (后续租房成本)**: $ \\alpha \\cdot A_{n-h} $
               - 卖房后到贷款期满期间的租房成本
        
            ### 关键参数
        
            - **φ (phi)**: 持有期比例 = 实际持有年数 / 贷款年限
            - **α (alpha)**: 租售比 = 年租金 / 房价
            - **θ (theta)**: 首付比例
            - **r**: 房贷年利率
            - **rf**: 无风险投资年收益率
            - **n**: 贷款年限
            - **π (pi)**: 通胀率
        
            ### 决策准则
        
            - **β* < 1.0**: 即使房价不涨也划算，强烈建议买房
            - **1.0 ≤ β* < 1.3**: 需要适度增值，建议买房
            - **1.3 ≤ β* < 1.7**: 需要较大增值，谨慎考虑
            - **β* ≥ 1.7**: 需要不现实的增值，建议租房
        
            ### 通胀的四重效应
        
            1. **固定月供效应**: 月供固定，通胀降低实际负担
            2. **租金上涨效应**: 租金随通胀上涨，租房成本增加
            3. **实际利率效应**: Fisher方程，通胀降低实际利率
            4. **债务贬值效应**: 通胀使债务实际价值下降
        
            通胀总体上**降低β***，对买房有利。
        
            ### 敏感性排序（基准场景）
        
            对β*影响从大到小：
            1. **φ (持有期)**: 持有时间越长，β*越低
            2. **α (租售比)**: 租金越高，租房成本越大，β*越低
            3. **r (房贷利率)**: 利率越高，月供越大，β*越高
            4. **rf (无风险利率)**: 投资收益越高，机会成本越大，β*越高
            5. **θ (首付比例)**: 首付越高，贷款杠杆越小，β*影响复杂
            6. **π (通胀)**: 通胀降低β*，对买房有利
        
            ### 更多信息
        
            详见项目中的 `ILLUSTRATION.md` 和 `design.md` 文件。
            """)

    else:  # Reverse Calculation Mode
        st.subheader("反向参数推算")
        st.markdown("给定目标β*，计算需要的参数值")
    
        col_r1, col_r2 = st.columns(2)
        with col_r1:
            target_beta = st.number_input("目标 β*", value=1.5, min_value=0.5, max_value=3.0, step=0.1)
    
        with col_r2:
            solve_for = st.selectbox("求解参数", 
                                    ["phi", "mortgage_rate", "risk_free_rate", "alpha", "theta", "inflation_rate"],
                                    format_func=lambda x: {
                                        'phi': 'φ (持有期比例)',
                                        'alpha': 'α (租售比)',
                                        'theta': 'θ (首付比例)',
                                        'mortgage_rate': 'r (房贷利率)',
                                        'risk_free_rate': 'rf (无风险利率)',
                                        'inflation_rate': 'π (通胀率)'
                                    }[x])
    
        if st.button("🔍 计算"):
            with st.spinner("计算中..."):
                result = reverse_calculate(target_beta, params, solve_for)
            
                if result is not None:
                    st.success(f"✅ 计算成功！")
                
                    param_names = {
                        'phi': ('持有期比例 φ', ''),
                        'alpha': ('租售比 α', '%'),
                        'theta': ('首付比例 θ', '%'),
                        'mortgage_rate': ('房贷利率 r', '%'),
                        'risk_free_rate': ('无风险利率 rf', '%'),
                        'inflation_rate': ('通胀率 π', '%')
                    }
                
                    name, unit = param_names[solve_for]
                    if unit == '%':
                        display_value = result * 100
                        st.metric(f"所需 {name}", f"{display_value:.2f}%")
                    else:
                        st.metric(f"所需 {name}", f"{result:.3f}")
                
                    # Show verification
                    test_params = params.copy()
                    if solve_for == 'phi':
                        test_params['phi'] = result
                    elif solve_for == 'alpha':
                        test_params['rent_monthly'] = (result * params['price']) / 12
                    elif solve_for in ['theta', 'mortgage_rate', 'risk_free_rate', 'inflation_rate']:
                        if solve_for == 'theta':
                            test_params['down_payment_pct'] = result
                        else:
                            test_params[solve_for] = result
                
                    verify_model = HouseDecisionModel(**filter_model_params(test_params))
                    verify_beta = verify_model.calculate_beta_star()
                
                    st.info(f"验证: 使用计算出的参数，β* = {verify_beta:.3f} (目标: {target_beta:.3f})")
                
                else:
                    st.error("❌ 无法找到满足条件的解。请调整目标β*或其他参数。")

        st.sidebar.divider()
        st.sidebar.markdown("---")
        st.sidebar.caption("© 2024 买房决策分析工具 v2.0")


# Entry point
if __name__ == "__main__":
    # Check if CLI mode requested
    if len(sys.argv) > 1 and '--cli' in sys.argv:
        run_cli()
    else:
        # Streamlit mode
        if not is_streamlit():
            print("Starting Streamlit app...")
            print("If this doesn't work, run: streamlit run main.py")
        run_streamlit()
