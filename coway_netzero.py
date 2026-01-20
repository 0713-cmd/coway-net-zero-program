import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# 1. 삼성/SK 스타일 프리미엄 테마 설정
st.set_page_config(page_title="코웨이 넷제로 관리 시스템", layout="wide")

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Pretendard:wght@300;400;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Pretendard', sans-serif; }
    
    .main { background-color: #ffffff; padding-top: 2rem; }
    .title-container { border-bottom: 3px solid #000000; margin-bottom: 3rem; padding-bottom: 1rem; }
    .main-title { font-size: 2.8rem; font-weight: 700; color: #111; letter-spacing: -0.05rem; }
    
    .premium-card {
        background: #f8fafc; padding: 2.5rem; border-radius: 12px;
        border: 1px solid #e2e8f0; min-height: 240px; margin-bottom: 2rem;
    }
    .card-title { font-size: 1.2rem; font-weight: 700; color: #1e293b; margin-bottom: 1.5rem; border-left: 5px solid #1e293b; padding-left: 0.8rem; }
    
    .stDataFrame { background-color: white; border-radius: 8px; border: 1px solid #e2e8f0; }
    </style>
    """, unsafe_allow_html=True)

# 2. 데이터베이스 구축
years = list(range(2023, 2051))
target_emissions = [18000, 17139, 16237, 15335, 14433, 13531, 12629, 11727, 10824, 9922, 9000] + [max(0, 9000 - (9000/17)*i) for i in range(1, 18)]
expected_emissions = [18000, 18000] + [20100] * 26
actual_reductions = [0, 0, 0, 320, 750, 2150, 3550, 4950, 6350, 7750, 7750] + [7750] * 17

invest_costs = [0, 0, 0, 13.6, 10, 5.9, 5.2, 4.6, 3.9, 3.2, 4.5] + [round(4.5 + 0.45*i, 1) for i in range(1, 18)]
save_costs = [0, 0, 0, 1.2, 2.8, 7.1, 11.4, 15.8, 20.1, 24.4, 24.4] + [24.4] * 17

df = pd.DataFrame({
    '연도': years, '넷제로 목표 배출량': target_emissions, '예상 배출량': expected_emissions,
    '실제 감축량': actual_reductions, '투자 비용': invest_costs, '감축 비용': save_costs
})

df['감축 필요량'] = df['예상 배출량'] - df['넷제로 목표 배출량']
df['추가 감축 필요량'] = (df['감축 필요량'] - df['실제 감축량']).apply(lambda x: max(x, 0))
df['연도별 비용'] = df['감축 비용'] - df['투자 비용']

# 상세 텍스트
gas_details = {2026: "003 태양광 발전소 건설 후 연 320톤 감축", 2027: "004 태양광 발전소 건설 후 연 430톤 저감 (누적 750톤)", 2028: "EV 288대 전환시 연 1400톤 저감 (누적 2,150톤)", 2033: "EV 1440대 전환 완료 (누적 7,750톤)"}
for y in range(2034, 2051):
    gap = df.loc[df['연도']==y, '추가 감축 필요량'].values[0]
    gas_details[y] = f"아이템 감축 7,750톤 반영 및 REC {gap:,.0f} 톤 구매 계획"

cost_details = {}
for y in years:
    inv = df.loc[df['연도']==y, '투자 비용'].values[0]
    sav = df.loc[df['연도']==y, '감축 비용'].values[0]
    cost_details[y] = f"투자 : {inv:.1f} 억 원 (REC 구매 및 시설 투자)<br>감축 : {sav:.1f} 억 원 (전력/연료비 절감액)"

# 3. 화면 구성
st.markdown('<div class="title-container"><span class="main-title">코웨이 넷제로 관리 시스템</span></div>', unsafe_allow_html=True)

g_col1, g_col2 = st.columns(2, gap="large")

with g_col1:
    st.markdown("### 📈 온실가스 감축 로드맵 분석")
    fig1 = go.Figure()
    
    ht_gas = "<b>%{x}년 온실가스 현황</b><br><br>" + \
             "예상 배출량: %{customdata[0]:,.0f} 톤<br>" + \
             "실제 감축량: %{customdata[1]:,.0f} 톤<br>" + \
             "추가 감축 필요량: %{customdata[2]:,.0f} 톤<br><br>" + \
             "감축 상세: %{customdata[3]}<extra></extra>"
    
    fig1.add_trace(go.Bar(x=df['연도'], y=df['넷제로 목표 배출량'], name='넷제로 목표 배출량', marker_color='#cbd5e1', 
                          customdata=list(zip(df['예상 배출량'], df['실제 감축량'], df['추가 감축 필요량'], [gas_details.get(y, "기본 계획 유지") for y in years])),
                          hovertemplate=ht_gas))
    fig1.add_trace(go.Bar(x=df['연도'], y=df['실제 감축량'], name='실제 감축량', marker_color='#93c5fd', 
                          customdata=list(zip(df['예상 배출량'], df['실제 감축량'], df['추가 감축 필요량'], [gas_details.get(y, "기본 계획 유지") for y in years])),
                          hovertemplate=ht_gas))
    fig1.add_trace(go.Bar(x=df['연도'], y=df['추가 감축 필요량'], name='추가 감축 필요량', marker_color='#fde68a', 
                          customdata=list(zip(df['예상 배출량'], df['실제 감축량'], df['추가 감축 필요량'], [gas_details.get(y, "기본 계획 유지") for y in years])),
                          hovertemplate=ht_gas))
    fig1.add_trace(go.Scatter(x=df['연도'], y=df['넷제로 목표 배출량'], name='넷제로 목표선', line=dict(color='#ef4444', width=3, dash='dash'), hoverinfo='skip'))
    
    fig1.update_layout(barmode='stack', height=450, margin=dict(t=10, b=10), hoverlabel=dict(bgcolor="white", font_size=14),
                      legend=dict(orientation="h", yanchor="bottom", y=1.05, xanchor="center", x=0.5),
                      xaxis=dict(tickmode='linear', dtick=2, showgrid=False),
                      yaxis=dict(title="단위: 톤", tickformat=',d', showgrid=True, gridcolor='#f1f5f9'))
    st.plotly_chart(fig1, use_container_width=True, config={'displayModeBar': False})

with g_col2:
    st.markdown("### 💰 투자 및 감축비용 분석")
    fig2 = go.Figure()
    ht_cost = "<b>%{x}년 비용 현황</b><br><br>투자 비용: %{customdata[0]:.1f} 억<br>감축 비용: %{customdata[1]:.1f} 억<extra></extra>"
    
    fig2.add_trace(go.Scatter(x=df['연도'], y=df['투자 비용'], name='투자 비용', line=dict(color='#1d4ed8', width=4), 
                              customdata=list(zip(df['투자 비용'], df['감축 비용'])), hovertemplate=ht_cost))
    fig2.add_trace(go.Scatter(x=df['연도'], y=df['감축 비용'], name='감축 비용', line=dict(color='#047857', width=4), 
                              customdata=list(zip(df['투자 비용'], df['감축 비용'])), hovertemplate=ht_cost))
    
    # [색상 수정] 막대 그래프 색상을 연하게 조정 (Indigo 400, Red 400 계열)
    colors = df['연도별 비용'].apply(lambda x: '#818cf8' if x > 0 else '#f87171')
    
    fig2.add_trace(go.Bar(x=df['연도'], y=df['연도별 비용'], name='연도별 비용', marker_color=colors, 
                          customdata=list(zip(df['투자 비용'], df['감축 비용'])), hovertemplate=ht_cost))
    
    fig2.update_layout(height=450, margin=dict(t=10, b=10), hoverlabel=dict(bgcolor="white", font_size=14),
                      legend=dict(orientation="h", yanchor="bottom", y=1.05, xanchor="center", x=0.5),
                      xaxis=dict(tickmode='linear', dtick=2, showgrid=False),
                      yaxis=dict(title="단위: 억 원", showgrid=True, gridcolor='#f1f5f9'))
    st.plotly_chart(fig2, use_container_width=True, config={'displayModeBar': False})

st.markdown('<div style="margin-top: 4rem;"></div>', unsafe_allow_html=True)

selected_year = st.select_slider("📅 분석 연도 선택", options=years, value=2033)
curr = df[df['연도'] == selected_year].iloc[0]
cum = df[df['연도'] <= selected_year].sum()

t_col1, t_col2 = st.columns(2, gap="large")

with t_col1:
    st.markdown(f"#### 🍃 {selected_year}년 온실가스 데이터 세부 현황")
    gas_df = pd.DataFrame({
        "경영 지표 항목": ["넷제로 목표 배출량 (톤)", "예상 배출량 (톤)", "감축 필요량 (톤)", "실제 감축량 (톤)", "추가 감축 필요량 (톤)"],
        "당해 실적": [f"{curr['넷제로 목표 배출량']:,.0f}", f"{curr['예상 배출량']:,.0f}", f"{curr['감축 필요량']:,.0f}", f"{curr['실제 감축량']:,.0f}", f"{curr['추가 감축 필요량']:,.0f}"],
        "2023년부터 누적 합계": ["-", f"{cum['예상 배출량']:,.0f}", f"{cum['감축 필요량']:,.0f}", f"{cum['실제 감축량']:,.0f}", f"{cum['추가 감축 필요량']:,.0f}"]
    })
    st.dataframe(gas_df, use_container_width=True, hide_index=True)

with t_col2:
    st.markdown(f"#### 💰 {selected_year}년 투자 및 손익 데이터 세부 현황")
    cost_df = pd.DataFrame({
        "경영 지표 항목": ["투자 비용 (억 원)", "감축 비용 (억 원)", "연도별 비용 (억 원)"],
        "당해 실적": [f"{curr['투자 비용']:.1f}", f"{curr['감축 비용']:.1f}", f"{curr['연도별 비용']:.1f}"],
        "2023년부터 누적 합계": [f"{cum['투자 비용']:.1f}", f"{cum['감축 비용']:.1f}", f"{(cum['감축 비용']-cum['투자 비용']):.1f}"]
    })
    st.dataframe(cost_df, use_container_width=True, hide_index=True)

st.markdown('<div style="margin-top: 2rem;"></div>', unsafe_allow_html=True)
i_col1, i_col2 = st.columns(2, gap="large")

with i_col1:
    st.markdown(f"""<div class="premium-card">
        <div class="card-title">📉 온실가스 감축 상세 정보</div>
        <div style="font-size: 1.05rem; color: #334155; line-height:1.9;">{gas_details.get(selected_year, '기본 감축 목표 유지')}</div>
    </div>""", unsafe_allow_html=True)

with i_col2:
    st.markdown(f"""<div class="premium-card">
        <div class="card-title">💵 투자 및 비용 상세 정보</div>
        <div style="font-size: 1.05rem; color: #334155; line-height:1.9;">{cost_details.get(selected_year)}</div>
    </div>""", unsafe_allow_html=True)