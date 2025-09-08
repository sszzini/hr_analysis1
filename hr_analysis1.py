import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns




# 1) 데이터 로드
@st.cache_data
def load_df(path:str ="HR Data.csv") -> pd.DataFrame:
    try:
        df = pd.read_csv(path, encoding="utf-8")
    except: 
        return df 
    df["퇴직"] = df["퇴직여부"].map({"Yes":1, "No":0}).astype("int8")
    df.drop(['직원수', '18세이상'], axis=1, inplace=True)
    return df

df = load_df()
if df.empty:
    st.error("데이터가 없습니다. 'HR Data.csv' 파일을 확인하세요.")
    st.stop()

# ===== KPI  =====
# 1) 헤더 & KPI
st.title("퇴직율 분석 및 인사이트")
n = len(df); quit_n = int(df["퇴직"].sum())
quit_rate = df["퇴직"].mean()*100
stay_rate = 100 - quit_rate
k1,k2,k3,k4 = st.columns(4)
k1.metric("전체 직원 수", f"{n:,}명")
k2.metric("퇴직자 수", f"{quit_n:,}명")
k3.metric("유지율", f"{stay_rate:.1f}%")
k4.metric("퇴직율", f"{quit_rate:.1f}%")

# 3) 그래프 1: 인구통계 요인 기준 퇴직율
df['연령대'] = pd.cut(df['나이'], bins=[18,29,39,49,59,69],labels=['20대','30대','40대','50대','60대'])

for col in ['연령대', '성별', '결혼여부']:
    st.subheader(f"📊 {col}별 퇴직율")
    
    fig, ax = plt.subplots()
    sns.barplot(x=col, y='퇴직', data=df, ax=ax)
    ax.set_title(f"{col}별 퇴직율(%)")
    ax.set_ylabel("퇴직율 (%)")
    
    st.pyplot(fig)

# 4) 그래프 2/3를 두 칼럼으로
c1, c2 = st.columns(2)

# (좌) 급여인상율과 퇴직율 (정수%로 라운딩 후 라인)
if "급여증가분백분율" in df.columns:
#    tmp = df[["급여증가분백분율","퇴직"]].dropna().copy()
#    tmp["인상률(%)"] = tmp["급여증가분백분율"].round().astype(int)
#    sal = tmp.groupby("인상률(%)")["퇴직"].mean()*100
    df["인상률(%)"] = df["급여증가분백분율"].round().astype(int)
    sal = df.groupby("인상률(%)")["퇴직"].mean()*100
    with c1:
        st.subheader("💰 급여인상율과 퇴직율")
        fig2, ax2 = plt.subplots(figsize=(6.5,3.5))
        sns.lineplot(x=sal.index, y=sal.values, marker="o", ax=ax2)
        ax2.set_xlabel("급여인상율(%)"); 
        ax2.set_ylabel("퇴직율(%)")
        st.pyplot(fig2)

# (우) 야근정도별 퇴직율 (Yes/No 막대)
df['퇴직여부'].value_counts(normalize=True).plot.pie(autopct="%1.1f%%")

with c2:
    st.subheader("🌓 야근여부별 퇴직율")
    fig3, ax3 = plt.subplots()
    df['퇴직여부'].value_counts(normalize=True).plot.pie(
        autopct="%.1f%%", ax=ax3, startangle=90
    )
    ax3.set_ylabel("")  # 보기 좋게
    st.pyplot(fig3)