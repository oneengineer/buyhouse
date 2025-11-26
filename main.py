import streamlit as st
import pandas as pd
import numpy as np
from analyzer import run_analysis, HouseDecisionModel, reverse_calculate
from visualizer import (
    plot_wealth_comparison, plot_sensitivity, plot_decision_boundary, 
    plot_beta_decomposition, plot_case_comparison, plot_holding_period_analysis,
    plot_inflation_analysis
)
from visualizer_advanced import plot_heatmap_grid, plot_custom_heatmap
from utils import load_config, format_currency, format_percentage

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
price = st.sidebar.number_input("房价 (CNY)", value=scenario['price'], step=100000)
rent = st.sidebar.number_input("月租金 (CNY)", value=scenario['rent_monthly'], step=100)
inflation = st.sidebar.slider("通胀率 π", 0.0, 0.10, scenario.get('inflation_rate', 0.0), 0.005, format="%.1f%%")

st.sidebar.subheader("贷款参数")
down_payment_pct = st.sidebar.slider("首付比例 θ", 0.1, 0.8, scenario['down_payment_pct'], 0.05)
mortgage_rate = st.sidebar.slider("房贷利率 r", 0.01, 0.07, scenario['mortgage_rate'], 0.001, format="%.2f%%")
mortgage_years = st.sidebar.number_input("贷款年限 n (年)", value=scenario['mortgage_years'], min_value=5, max_value=30)

st.sidebar.subheader("投资参数")
risk_free_rate = st.sidebar.slider("无风险收益率 rf", 0.0, 0.08, scenario['risk_free_rate'], 0.001, format="%.2f%%")
phi = st.sidebar.slider("持有期比例 φ", 0.1, 1.0, scenario.get('phi', 0.33), 0.01, 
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
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Beta* (盈亏平衡倍数)", f"{beta_star:.3f}", 
                 help="需要的房价增值倍数才能与租房持平")
    with col2:
        req_appreciation = (beta_star - 1) * 100
        st.metric("所需总增值", f"{req_appreciation:.1f}%")
    with col3:
        cagr = (beta_star**(1/holding_years) - 1) * 100 if holding_years > 0 else 0
        st.metric("所需年化收益率 (CAGR)", f"{cagr:.2f}%")
    with col4:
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
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📊 概览", "📈 分析", "🔍 敏感性", "🌐 热力图集", "⚙️ 自定义", "📚 理论"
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
    
    with tab3:
        st.subheader("参数敏感性分析")
        
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            # Interest Rate Sensitivity
            r_range = np.linspace(0.02, 0.07, 50)
            st.plotly_chart(plot_sensitivity(params, 'mortgage_rate', r_range, 
                           'Mortgage Rate'), use_container_width=True)
        
        with col_s2:
            # Rent Ratio Sensitivity
            alpha_range = np.linspace(0.005, 0.04, 50)
            st.plotly_chart(plot_sensitivity(params, 'rent_to_price_ratio', 
                           alpha_range, 'Rent-to-Price Ratio'), use_container_width=True)
        
        col_s3, col_s4 = st.columns(2)
        with col_s3:
            # Down Payment Sensitivity
            theta_range = np.linspace(0.2, 0.6, 50)
            st.plotly_chart(plot_sensitivity(params, 'down_payment_pct', 
                           theta_range, 'Down Payment %'), use_container_width=True)
        
        with col_s4:
            # Risk-free Rate Sensitivity
            rf_range = np.linspace(0.01, 0.06, 50)
            st.plotly_chart(plot_sensitivity(params, 'risk_free_rate', 
                           rf_range, 'Risk-Free Rate'), use_container_width=True)
    
    with tab4:
        st.subheader("10种参数组合热力图")
        st.markdown("展示不同参数组合下的β*分布（φ vs α）")
        
        with st.spinner("生成热力图中..."):
            fig_list = plot_heatmap_grid(params)
            # Display each heatmap
            for i, fig in enumerate(fig_list, 1):
                with st.expander(f"📊 热力图 {i}", expanded=(i==1)):
                    st.plotly_chart(fig, use_container_width=True)
        
        st.subheader("决策边界图 (基础)")
        show_contour = st.checkbox("显示等高线", value=True)
        st.plotly_chart(plot_decision_boundary(params, show_contour), use_container_width=True)
    
    with tab5:
        st.subheader("自定义热力图")
        st.markdown("选择X轴和Y轴参数，生成自定义热力图")
        
        col_c1, col_c2, col_c3 = st.columns(3)
        with col_c1:
            x_var = st.selectbox("X轴参数", 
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
            y_var = st.selectbox("Y轴参数", 
                               ["alpha", "phi", "mortgage_rate", "theta", "risk_free_rate"],
                               index=0,
                               format_func=lambda x: {
                                   'phi': 'φ (持有期比例)',
                                   'alpha': 'α (租售比)',
                                   'theta': 'θ (首付比例)',
                                   'mortgage_rate': 'r (房贷利率)',
                                   'risk_free_rate': 'rf (无风险利率)'
                               }[x])
        with col_c3:
            show_contour_custom = st.checkbox("显示Contour线", value=True, key='custom_contour')
        
        if x_var != y_var:
            if st.button("🎨 生成图表"):
                with st.spinner("生成中..."):
                    fig_custom = plot_custom_heatmap(params, x_var, y_var, show_contour_custom)
                    st.plotly_chart(fig_custom, use_container_width=True)
        else:
            st.error("⚠️ X轴和Y轴参数不能相同！")
        
        st.divider()
        st.subheader("详细模拟数据")
        st.dataframe(results['simulation_data'], use_container_width=True)
    
    with tab6:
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
                
                verify_model = HouseDecisionModel(**test_params)
                verify_beta = verify_model.calculate_beta_star()
                
                st.info(f"验证: 使用计算出的参数，β* = {verify_beta:.3f} (目标: {target_beta:.3f})")
                
            else:
                st.error("❌ 无法找到满足条件的解。请调整目标β*或其他参数。")

st.sidebar.divider()
st.sidebar.markdown("---")
st.sidebar.caption("© 2024 买房决策分析工具 v2.0")
