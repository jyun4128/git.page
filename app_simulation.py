
import streamlit as st
import numpy as np
import plotly.graph_objects as go
from cassegrain_design import CassegrainDesigner

# 페이지 설정
st.set_page_config(
    page_title="카세그레인 안테나 시뮬레이터",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 스타일 설정
st.markdown("""
<style>
    .stApp {
        background-color: #0e1117;
        color: #fafafa;
    }
    .metric-card {
        background-color: #262730;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #41424b;
        text-align: center;
        margin-bottom: 10px;
    }
    h1, h2, h3 {
        color: #00bcd4;
    }
</style>
""", unsafe_allow_html=True)

st.title("📡 실시간 카세그레인 안테나 시뮬레이터")
st.markdown("좌측 사이드바에서 설계 변수와 오차를 조절하여 전파 경로와 집속 효율을 실시간으로 확인하세요.")

# 사이드바 컨트롤
with st.sidebar:
    st.header("⚙️ 설계 파라미터 (Design)")
    
    st.subheader("주 반사판 (Main Reflector)")
    freq_ghz = st.number_input("주파수 (GHz)", min_value=1.0, max_value=100.0, value=14.5, step=0.1)
    dm = st.slider("직경 (Diameter) [m]", 0.5, 5.0, 1.2, 0.1)
    fd_ratio = st.slider("곡률 비율 (F/D Ratio)", 0.25, 1.0, 0.4, 0.05, help="값이 작을수록 그릇이 깊어짐 (곡률 큼)")
    
    st.subheader("부 반사판 (Sub Reflector)")
    sub_ratio = st.slider("크기 비율 (Ds/Dm)", 0.05, 0.3, 0.15, 0.01)
    
    st.divider()
    
    st.header("⚠️ 오차 시뮬레이션 (Defocusing)")
    st.markdown("부품의 위치가 설계와 다를 때를 가정합니다.")
    
    dz_sub = st.slider("부 반사판 앞뒤 이동 (cm)", -10.0, 10.0, 0.0, 0.1) / 100.0
    dy_sub = st.slider("부 반사판 위아래 이동 (cm)", -10.0, 10.0, 0.0, 0.1) / 100.0
    
    st.markdown("---")
    dz_feed = st.slider("피드(수신기) 앞뒤 이동 (cm)", -10.0, 10.0, 0.0, 0.1) / 100.0
    dy_feed = st.slider("피드(수신기) 위아래 이동 (cm)", -10.0, 10.0, 0.0, 0.1) / 100.0
    
    num_rays = st.slider("시뮬레이션 광선 수", 5, 100, 21)

# 설계 객체 생성
design = CassegrainDesigner(freq_ghz * 1e9, dm, fd_ratio, sub_ratio)

# --- 광선 추적 및 RMS 계산 로직 ---
def calculate_rays_and_rms(design, dz_sub, dy_sub, dz_feed, dy_feed, num_rays):
    rays = []
    errors = [] 
    
    # 부 반사판 위치 파라미터
    Z_offset = design.hyperbola_center_z + dz_sub
    Y_offset = dy_sub
    
    r_rays_top = np.linspace(0.01, design.Dm/2, num_rays)
    r_rays_bottom = np.linspace(-0.01, -design.Dm/2, num_rays)
    all_r_rays = np.concatenate([r_rays_top, r_rays_bottom])
    
    blocked_count = 0
    total_count = len(all_r_rays)
    
    for r in all_r_rays:
        start_z = design.Fm * 1.2
        
        # 0. 블로킹 및 후면 반사 (Back Reflection) 체크
        sub_top = Y_offset + design.Ds/2
        sub_bottom = Y_offset - design.Ds/2
        
        if sub_bottom < r < sub_top:
            blocked_count += 1
            
            # 부 반사판 표면(후면) 좌표 계산
            y_local = r - Y_offset
            # 쌍곡면 방정식 (Right Opening Branch): z = Z_offset + a * sqrt(1 + y^2/b^2)
            z_surface = Z_offset + design.a_hyp * np.sqrt(1 + y_local**2 / design.b_hyp**2)
            P_hit = np.array([z_surface, r])
            
            # 법선 벡터 계산 (Normal)
            # Gradient F(z,y) = (z-Z_off)^2/a^2 - (y-Y_off)^2/b^2 - 1 = 0
            # Grad = (2(z-Z_off)/a^2, -2(y-Y_off)/b^2)
            # 이 벡터는 +Z 방향(오른쪽)을 향함 -> 즉, 오목면 안쪽으로 향하는 법선(Incoming Ray 반대)
            n_sub = np.array([
                2 * (P_hit[0] - Z_offset) / design.a_hyp**2,
                -2 * (P_hit[1] - Y_offset) / design.b_hyp**2
            ])
            n_sub = n_sub / np.linalg.norm(n_sub)
            
            # 입사광: (-1, 0)
            V_in = np.array([-1.0, 0.0])
            
            # 반사: V_out = V_in - 2(V_in . n)n
            V_reflect = V_in - 2 * np.dot(V_in, n_sub) * n_sub
            
            rays.append({
                'start': (start_z, r),
                'main': (P_hit[0], P_hit[1]), # 부 반사판 후면
                'sub': None,
                'feed': None,
                'end': (P_hit[0] + V_reflect[0], P_hit[1] + V_reflect[1]), # 반사되어 튕겨 나감
                'status': 'blocked_reflect'
            })
            continue 
            
        # 1. 주 반사판 반사 (물리 엔진 적용)
        z_m = r**2 / (4 * design.Fm)
        V_in = np.array([-1.0, 0.0])
        n_main = np.array([1.0, -r / (2 * design.Fm)])
        n_main = n_main / np.linalg.norm(n_main)
        V = V_in - 2 * np.dot(V_in, n_main) * n_main
        
        # 2. 부 반사판 교차점 계산
        dz_0 = z_m - Z_offset
        dy_0 = r - Y_offset
        Coeff_A = (V[0]**2 / design.a_hyp**2) - (V[1]**2 / design.b_hyp**2)
        Coeff_B = 2 * ( (dz_0 * V[0] / design.a_hyp**2) - (dy_0 * V[1] / design.b_hyp**2) )
        Coeff_C = (dz_0**2 / design.a_hyp**2) - (dy_0**2 / design.b_hyp**2) - 1
        
        roots = np.roots([Coeff_A, Coeff_B, Coeff_C])
        # [수정] 유효한 교차점 필터링: 반사판이 있는 쪽(Right Branch)만 인정
        # 쌍곡선은 두 개의 곡면(좌/우)을 가지며, 실제 부 반사판은 Right Branch에 있음
        # 따라서 교차점의 Z좌표가 중심(Z_offset)보다 커야 함
        
        valid_t = []
        for t in roots:
            if t <= 0: continue
            
            P_check = np.array([z_m, r]) + V * t
            # Right Branch 조건: Z > Z_offset (부 반사판은 Focus 쪽으로 볼록)
            if P_check[0] > Z_offset:
                valid_t.append(t)
        
        if not valid_t:
            continue
            
        t_int = min(valid_t)
        P_int = np.array([z_m, r]) + V * t_int
        
        # [Spillover Check]
        local_y = P_int[1] - dy_sub
        if abs(local_y) > design.Ds / 2:
            rays.append({
                'start': (start_z, r),
                'main': (z_m, r),
                'sub': (P_int[0], P_int[1]), 
                'feed': None,
                'end': (P_int[0] + V[0]*2, P_int[1] + V[1]*2),
                'status': 'spillover',
                'error': None
            })
            continue

        # 3. 법선 벡터 및 반사 (부 반사판 전면)
        n = np.array([
            2 * (P_int[0] - Z_offset) / design.a_hyp**2,
            -2 * (P_int[1] - Y_offset) / design.b_hyp**2
        ])
        n = n / np.linalg.norm(n)
        
        V_dir = V / np.linalg.norm(V)
        if np.dot(V_dir, n) > 0:
            n = -n
            
        R = V_dir - 2 * np.dot(V_dir, n) * n 
        
        # 4. 피드 평면 도달
        if abs(R[0]) > 1e-6:
            s_feed = (dz_feed - P_int[0]) / R[0]
            P_feed = P_int + R * s_feed
            error_dist = P_feed[1] - dy_feed
            errors.append(error_dist)
        else:
            P_feed = P_int
            error_dist = 999.0
            errors.append(999.0)

        extension_length = design.Fm * 0.5 
        P_end = P_feed + R * extension_length
            
        rays.append({
            'start': (start_z, r), 
            'main': (z_m, r),
            'sub': (P_int[0], P_int[1]),
            'feed_plane': (P_feed[0], P_feed[1]),
            'end': (P_end[0], P_end[1]),
            'error': abs(error_dist),
            'status': 'ok'
        })
        
    # 효율 계산
    spillover_count = sum(1 for r in rays if r['status'] == 'spillover')
    spillover_efficiency = (1 - spillover_count / total_count) * 100
    
    valid_errors = [e for e in errors if abs(e) < 500]
    if valid_errors:
        rms_error_mm = np.sqrt(np.mean(np.array(valid_errors)**2)) * 1000 
    else:
        rms_error_mm = 0.0 if not errors else 999.9
        
    blockage_efficiency = (1 - blocked_count / total_count) * 100
        
    return rays, rms_error_mm, valid_errors, blockage_efficiency, spillover_efficiency

rays, rms_val, spot_errors, block_eff, spill_eff = calculate_rays_and_rms(design, dz_sub, dy_sub, dz_feed, dy_feed, num_rays)

# --- Plotly 시각화 ---
fig = go.Figure()

# 1. 주 반사판
decision_z = np.linspace(0, design.depth_main, 100)
decision_r = np.sqrt(4 * design.Fm * decision_z)
fig.add_trace(go.Scatter(x=decision_z, y=decision_r, mode='lines', line=dict(color='cyan', width=4), name='주 반사판'))
fig.add_trace(go.Scatter(x=decision_z, y=-decision_r, mode='lines', line=dict(color='cyan', width=4), showlegend=False))

# 2. 부 반사판 (Shifted)
y_sub = np.linspace(-design.Ds/2, design.Ds/2, 100)
z_base = design.hyperbola_center_z + design.a_hyp * np.sqrt(1 + y_sub**2 / design.b_hyp**2)
fig.add_trace(go.Scatter(x=z_base + dz_sub, y=y_sub + dy_sub, mode='lines', line=dict(color='orange', width=4), name='부 반사판'))

# 3. 광선 그리기
for ray in rays:
    if ray['status'] == 'blocked_reflect':
        # [NEW] 후면에서 반사된 차단 광선 (빨간색 실선)
        # 경로: Start -> Main(Sub Back) -> End(Reflected Space)
        fig.add_trace(go.Scatter(
            x=[ray['start'][0], ray['main'][0], ray['end'][0]], 
            y=[ray['start'][1], ray['main'][1], ray['end'][1]],
            mode='lines',
            line=dict(color='#ff4b4b', width=2), # Solid Red
            opacity=0.6,
            name='차단 후 반사(Blocked Refl)',
            showlegend=False,
            hoverinfo='skip'
        ))
    elif ray['status'] == 'spillover':
        fig.add_trace(go.Scatter(
            x=[ray['start'][0], ray['main'][0], ray['end'][0]], 
            y=[ray['start'][1], ray['main'][1], ray['end'][1]],
            mode='lines',
            line=dict(color='skyblue', width=1),
            opacity=0.4,
            name='누설(Spillover)',
            showlegend=False,
            hoverinfo='skip'
        ))
    else:
        is_good = (ray['error'] is not None and ray['error'] < 0.05)
        color = '#00ff00' if is_good else '#ff00ff' 
        width = 1 if is_good else 2
        
        fi_x = [ray['start'][0], ray['main'][0], ray['sub'][0], ray['end'][0]]
        fi_y = [ray['start'][1], ray['main'][1], ray['sub'][1], ray['end'][1]]
        
        fig.add_trace(go.Scatter(
            x=fi_x, y=fi_y,
            mode='lines',
            line=dict(color=color, width=width),
            opacity=0.6,
            showlegend=False,
            hoverinfo='skip'
        ))

# 4. 중요 지점
fig.add_trace(go.Scatter(x=[design.Fm], y=[0], mode='markers', marker=dict(color='white', size=8, symbol='x'), name='설계 초점 (F1)'))
fig.add_trace(go.Scatter(x=[dz_feed], y=[dy_feed], mode='markers', marker=dict(color='yellow', size=15, symbol='star'), name='피드 (수신기)'))

# 피드 평면 표시
ymin, ymax = -design.Dm/4, design.Dm/4
fig.add_trace(go.Scatter(
    x=[dz_feed, dz_feed], y=[ymin, ymax],
    mode='lines', line=dict(color='yellow', width=1, dash='dot'),
    name='피드 평면'
))

fig.update_layout(
    title="📡 전파 경로 추적 (Fully Physics Based)",
    xaxis_title="Z축 (광축) [m]",
    yaxis_title="Y축 (개구면) [m]",
    yaxis=dict(scaleanchor="x", scaleratio=1),
    plot_bgcolor='#0e1117',
    paper_bgcolor='#0e1117',
    font=dict(color='#fafafa'),
    height=600,
    margin=dict(l=20, r=20, t=50, b=20),
    xaxis=dict(range=[-0.5, design.Fm * 1.5]) 
)

# --- Spot Diagram ---
fig_spot = go.Figure()

spot_y = np.array(spot_errors) * 1000 
spot_x = np.random.normal(0, 0.5, size=len(spot_y)) 

fig_spot.add_trace(go.Scatter(
    x=spot_x, y=spot_y,
    mode='markers',
    marker=dict(color=spot_y, colorscale='RdBu', showscale=False, size=10, line=dict(color='white', width=1)),
    name='도달 위치'
))

fig_spot.add_trace(go.Scatter(
    x=[0], y=[0], mode='markers', 
    marker=dict(color='yellow', size=15, symbol='cross'),
    name='목표 중심'
))

fig_spot.update_layout(
    title="🎯 스팟 다이어그램 (피드 평면 탄착군)",
    xaxis_title="가로 확산 [idx]",
    yaxis_title="세로 오차 [mm]",
    plot_bgcolor='#1e1e2e',
    paper_bgcolor='#1e1e2e',
    font=dict(color='#fafafa'),
    height=300,
    margin=dict(l=20, r=20, t=40, b=20),
    xaxis=dict(showgrid=False, showticklabels=False),
    yaxis=dict(zeroline=True, zerolinecolor='white')
)


# --- 화면 배치 ---
col1, col2 = st.columns([3, 1])

with col1:
    st.plotly_chart(fig, use_container_width=True)
    st.plotly_chart(fig_spot, use_container_width=True)

with col2:
    st.markdown("### 📊 집속 효율 (Focus Analysis)")
    
    if rms_val < 1.0:
        status_text = "매우 좋음"
        color = "#00ff00"
    elif rms_val > 500:
        status_text = "집속 실패"
        color = "#ff0000"
    else:
        status_text = "보통"
        color = "#ffff00"

    st.markdown(f"""
    <div class="metric-card" style="border: 2px solid {color};">
        <h2 style="color: {color};">{rms_val:.2f} mm</h2>
        <small>RMS 오차 ({status_text})</small>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown(f"""
    <div class="metric-card" style="margin-top: 10px;">
        <h3 style="color: #4da6ff;">{block_eff:.1f}%</h3>
        <small>차폐 효율 (Blockage)</small>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div class="metric-card" style="margin-top: 10px;">
        <h3 style="color: skyblue;">{spill_eff:.1f}%</h3>
        <small>누설 효율 (Spillover)</small>
        <p style="font-size: 0.8em; color: #aaa;">부 반사판 미도달: {100-spill_eff:.1f}%</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("### 📝 설계 사양")
    st.write(f"**이득:** {design.Gain_dBi:.2f} dBi")
    st.write(f"**초점거리(Fe):** {design.Fe:.2f} m")
