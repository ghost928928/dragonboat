import streamlit as st

st.title("🎈 My new app")
st.write(
    "Let's start building! For help and inspiration, head over to [docs.streamlit.io](https://docs.streamlit.io/)."
)

# -*- coding: utf-8 -*-
"""
Created on Wed May 13 09:57:26 2026

@author: 103076
"""

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import platform

# 設定網頁標題與排版
st.set_page_config(page_title="龍舟運動力學模擬器", layout="wide")
st.title("🚣 20人制龍舟賽物理建模與賽道配速網頁模擬器")

# 設定中文字型
#plt.rcParams['font.family'] = ['Microsoft JhengHei', 'Arial Unicode MS', 'sans-serif']

plt.rcParams['font.family'] = [
    'Microsoft JhengHei',   # Windows 首選：微軟正黑體
    'PingFang TC',          # Mac 首選：蘋方-繁
    'Heiti TC',             # Mac 次選：黑體-繁
    'Heiti SC',             # 簡體黑體 (多數 Linux 與雲端主機內建)
    'DejaVu Sans',          # 英文預設後備
    'sans-serif'            # 無襯線通用族群
]
plt.rcParams['axes.unicode_minus'] = False # 防止坐標軸負號顯示為框框

# ==========================================
# 核心物理計算引擎
# ==========================================
def run_simulation(M_boat, num_paddlers, m_person, F_single_kg, eta, k_water, k_air, k_wave, spm, t_drive_ratio, T_total, target_distance):
    F_single_n = F_single_kg * 9.81
    M_total = M_boat + (num_paddlers + 2) * m_person  
    dt = 0.002  
    steps = int(T_total / dt)
    T_cycle = 60.0 / spm  
    
    t_arr = np.linspace(0, T_total, steps)
    v_arr = np.zeros(steps)
    p_arr = np.zeros(steps)
    f_prop_arr = np.zeros(steps)
    f_drag_arr = np.zeros(steps)
    
    v, distance, finish_time = 0.0, 0.0, None
    
    for i in range(1, steps):
        t = t_arr[i]
        if (t % T_cycle) < (t_drive_ratio * T_cycle):
            F_prop = eta * (num_paddlers * F_single_n)
        else:
            F_prop = 0.0
            
        F_drag_total = k_water*(v**2) + k_air*(v**2) + k_wave*(v**4)
        v += ((F_prop - F_drag_total) / M_total) * dt
        if v < 0: v = 0.0  
        
        distance += v * dt
        if finish_time is None and distance >= target_distance:
            finish_time = t
        
        v_arr[i] = v
        p_arr[i] = M_total * v
        f_prop_arr[i] = F_prop
        f_drag_arr[i] = F_drag_total
        
    return t_arr, v_arr, p_arr, f_prop_arr, f_drag_arr, finish_time

# ==========================================
# 網頁側邊欄：參數設定區 (改用滑桿與輸入框，極度適合 iPad 觸控)
# ==========================================
st.sidebar.header("⚙️ 物理與賽道參數設定")
M_boat = st.sidebar.number_input("空船總重量 (kg)", value=300)
num_paddlers = st.sidebar.slider("船上槳手人數 (人)", 10, 20, 20)
m_person = st.sidebar.number_input("人員平均體重 (kg)", value=75)
F_single_kg = st.sidebar.slider("單人單槳力道 (kg)", 10, 50, 25)
eta = st.sidebar.slider("全隊動作同步率 η", 0.5, 1.0, 0.85, 0.05)
spm = st.sidebar.slider("全隊劃槳頻率 (SPM)", 50, 100, 75)
target_distance = st.sidebar.number_input("🎯 設定賽道長度 (米)", value=500)
T_total = st.sidebar.number_input("模擬總時間 (秒)", value=130)

# 固定隱藏的高階流體常數
k_water, k_air, k_wave, t_drive_ratio = 15.0, 0.576, 0.12, 0.45

# ==========================================
# 運算與網頁結果呈現
# ==========================================
t, v, p, f_prop, f_drag, finish_time = run_simulation(
    M_boat, num_paddlers, m_person, F_single_kg, eta, k_water, k_air, k_wave, spm, t_drive_ratio, T_total, target_distance
)

# 使用 Streamlit 的資訊方塊呈現結果
col1, col2, col3 = st.columns(3)
if finish_time:
    col1.metric("🏁 預估完成時間", f"{finish_time:.2f} 秒")
    col2.metric("📈 完賽平均時速", f"{(target_distance / finish_time) * 3.6:.2f} km/h")
    col3.metric("🚀 巡航最高速度", f"{v[-1]*3.6:.1f} km/h")
else:
    st.error(f"⚠️ 在 {T_total} 秒內未划完 {target_distance} 米！請在左側拉長『模擬總時間』。")

# 繪製圖表
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
ax1_twin = ax1.twinx()

ax1.plot(t, v, color='blue', linewidth=2, label='船速')
ax1.set_ylabel('船速 v (m/s)', color='blue')
ax1.grid(True, linestyle='--', alpha=0.5)

ax1_twin.plot(t, p, color='orange', linestyle=':', linewidth=2, label='動量')
ax1_twin.set_ylabel('動量 p (kg·m/s)', color='orange')
if finish_time:
    ax1.axvline(x=finish_time, color='purple', linestyle='--', alpha=0.7, label='通過終點')

ax2.plot(t, f_prop, color='green', alpha=0.6, label='實際推進力')
ax2.plot(t, f_drag, color='red', linewidth=1.5, label='總流體阻力')
ax2.set_xlabel('時間 t (秒)')
ax2.set_ylabel('受力大小 (牛頓 N)')
ax2.grid(True, linestyle='--', alpha=0.5)
ax2.legend(loc='upper right')

st.pyplot(fig)
