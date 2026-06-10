import streamlit as st
import streamlit.components.v1 as components
import time

st.set_page_config(page_title="Songo Pro - Anna", layout="centered")

# --- 1. LOGIQUE ET ÉTAT DU JEU PYTHON ---
if "board" not in st.session_state:
    st.session_state.board = [7] * 14
    st.session_state.scores = [0, 0]
    st.session_state.tour = 0  # 0 = Joueur 1 (bas), 1 = Joueur 2 (haut)
    st.session_state.message = "Au tour du Joueur 1"
    st.session_state.game_over = False

def jouer_coup(pit):
    if st.session_state.game_over:
        return
        
    board = st.session_state.board
    tour = st.session_state.tour
    
    if (tour == 0 and pit > 6) or (tour == 1 and pit < 7):
        st.session_state.message = "❌ Ce n'est pas votre camp !"
        return
    if board[pit] == 0:
        st.session_state.message = "❌ Cette case est vide !"
        return
        
    seeds = board[pit]
    board[pit] = 0
    current = pit
    while seeds > 0:
        current = (current + 1) % 14
        if current == pit:
            current = (current + 1) % 14
        board[current] += 1
        seeds -= 1
        
    captured = 0
    while True:
        in_adversary_camp = (tour == 0 and 7 <= current <= 13) or (tour == 1 and 0 <= current <= 6)
        if in_adversary_camp and (board[current] in [2, 3, 4]):
            captured += board[current]
            board[current] = 0
            current = (current - 1 + 14) % 14
        else:
            break
            
    st.session_state.scores[tour] += captured
    st.session_state.tour = 1 - tour
    st.session_state.message = f"Au tour du Joueur {st.session_state.tour + 1}"

# --- Traitement de la fin du Chrono (Appelé via JS) ---
if st.query_params.get("time_up") == "true" and not st.session_state.game_over:
    st.session_state.game_over = True
    s1, s2 = st.session_state.scores[0], st.session_state.scores[1]
    if s1 > s2:
        st.session_state.message = f"⏱️ Temps écoulé ! 🎉 Joueur 1 GAGNE ({s1} vs {s2}) !"
    elif s2 > s1:
        st.session_state.message = f"⏱️ Temps écoulé ! 🎉 Joueur 2 GAGNE ({s2} vs {s1}) !"
    else:
        st.session_state.message = f"⏱️ Temps écoulé ! 🤝 Égalité parfaite ({s1} partout) !"

# --- 2. STYLE CSS NETTOYÉ (FOND BLEU & DESIGN DE L'IMAGE YT) ---
st.markdown("""
<style>
    .stApp {
        background-color: #0b0f19 !important;
    }
    
    [data-testid="stHeader"], footer {
        visibility: hidden !important;
    }
    
    /* Boîte principale bleue de l'image 1 */
    .main-box {
        text-align: center;
        background: linear-gradient(135deg, #091e3a 0%, #1d0f54 50%, #0a1128 100%) !important;
        padding: 25px 35px;
        border-radius: 16px;
        box-shadow: 0 20px 40px rgba(0,0,0,0.8);
        border: 1px solid rgba(99, 102, 241, 0.2);
        max-width: 650px;
        margin: 10px auto;
    }
    
    .header-area {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 20px;
    }
    
    .game-title {
        color: #ffffff;
        margin: 0;
        font-size: 1.8rem;
        font-weight: bold;
    }
    
    .timer-box {
        background: #0d1527;
        padding: 5px 15px;
        border-radius: 20px;
        color: #818cf8;
        font-weight: bold;
        font-family: monospace;
        font-size: 1.1rem;
        border: 1px solid #4f46e5;
    }
    
    .score-container {
        display: flex;
        justify-content: space-between;
        gap: 20px;
        margin-bottom: 20px;
    }
    
    .score-card {
        flex: 1;
        background: rgba(0, 0, 0, 0.4);
        padding: 8px 15px;
        border-radius: 8px;
        font-size: 1rem;
        color: #e2e8f0;
        text-align: left;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    .score-card.active {
        border: 1.5px solid #6366f1;
        box-shadow: 0 0 10px rgba(99, 102, 241, 0.4);
    }
    
    .score-card span {
        color: #fbbf24;
        font-weight: bold;
        font-size: 1.1rem;
        float: right;
    }
    
    .status-msg {
        color: #ffffff;
        font-size: 1.3rem;
        font-weight: bold;
        margin: 20px 0;
    }
    
    /* Plateau en bois marron */
    .wood-board-block {
        background: #5c3a21;
        border: 8px solid #362213;
        border-radius: 24px;
        padding: 30px 20px;
        box-shadow: inset 0 0 30px rgba(0,0,0,0.95), 0 8px 16px rgba(0,0,0,0.6);
        margin: 20px 0;
    }
    
    /* Grille stricte pour éviter les débordements et boutons fantômes */
    .holes-grid {
        display: grid;
        grid-template-columns: repeat(7, 1fr);
        gap: 15px;
        justify-items: center;
    }
    
    /* Boutons ronds du Songo */
    .holes-grid div.stButton > button {
        background: #1c0d04 !important;
        color: #fbbf24 !important;
        font-size: 1.4rem !important;
        font-weight: bold !important;
        border: 3px solid #2b160a !important;
        border-radius: 50% !important;
        width: 60px !important;
        height: 60px !important;
        margin: 0 auto !important;
        display: flex !important;
        justify-content: center !important;
        align-items: center !important;
        box-shadow: inset 0 6px 12px rgba(0,0,0,0.95) !important;
        transition: all 0.15s ease !important;
    }
    
    .holes-grid div.stButton > button:hover:not([disabled]) {
        background: #2b160a !important;
        border-color: #6366f1 !important;
        transform: scale(1.05) !important;
    }
    
    .holes-grid div.stButton > button:disabled {
        opacity: 0.5 !important;
        border-color: #2b160a !important;
    }

    /* Bouton Réinitialiser extérieur, rectangulaire et gris */
    .reset-zone-exterior {
        display: flex;
        justify-content: center;
        margin-top: 25px;
    }
    
    .reset-zone-exterior div.stButton > button {
        background: #1e293b !important;
        color: #cbd5e1 !important;
        font-size: 0.95rem !important;
        font-weight: normal !important;
        border-radius: 6px !important;
        width: 250px !important;
        height: 38px !important;
        border: 1px solid #334155 !important;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3) !important;
    }
</style>
""", unsafe_allow_html=True)

# --- 3. CONSTRUIRE L'INTERFACE EN BLEU ---
with st.container():
    st.markdown('<div class="main-box">', unsafe_allow_html=True)
    
    # En-tête
    st.markdown(f"""
    <div class="header-area">
        <div class="game-title">🎴 Songo Master</div>
        <div class="timer-box">⏱️ <span id="custom-timer">02:00</span></div>
    </div>
    """, unsafe_allow_html=True)
    
    # Zone des scores
    is_p1_turn = (st.session_state.tour == 0 and not st.session_state.game_over)
    is_p2_turn = (st.session_state.tour == 1 and not st.session_state.game_over)
    
    st.markdown(f"""
    <div class="score-container">
        <div class="score-card {'active' if is_p2_turn else ''}">Joueur 2 (Haut) : <span>{st.session_state.scores[1]}</span></div>
        <div class="score-card {'active' if is_p1_turn else ''}">Joueur 1 (Bas) : <span>{st.session_state.scores[0]}</span></div>
    </div>
    """, unsafe_allow_html=True)
    
    # Message d'état / Vainqueur
    st.markdown(f'<div class="status-msg">{st.session_state.message}</div>', unsafe_allow_html=True)
    
    # PLATEAU EN BOIS
    st.markdown('<div class="wood-board-block">', unsafe_allow_html=True)
    
    # Rangée du Haut (Joueur 2, indices 13 à 7)
    st.markdown('<div class="holes-grid">', unsafe_allow_html=True)
    cols_top = st.columns(7)
    for i, idx in enumerate(range(13, 6, -1)):
        with cols_top[i]:
            if st.button(str(st.session_state.board[idx]), key=f"hole_{idx}", disabled=(st.session_state.tour == 0 or st.session_state.game_over)):
                jouer_coup(idx)
                st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
                
    st.markdown('<div style="height: 25px;"></div>', unsafe_allow_html=True)
    
    # Rangée du Bas (Joueur 1, indices 0 à 6)
    st.markdown('<div class="holes-grid">', unsafe_allow_html=True)
    cols_bottom = st.columns(7)
    for idx in range(0, 7):
        with cols_bottom[idx]:
            if st.button(str(st.session_state.board[idx]), key=f"hole_{idx}", disabled=(st.session_state.tour == 1 or st.session_state.game_over)):
                jouer_coup(idx)
                st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
                
    st.markdown('</div>', unsafe_allow_html=True) 
    st.markdown('</div>', unsafe_allow_html=True) 

# --- 4. BOUTON RÉINITIALISER EXTERIEUR ---
st.markdown('<div class="reset-zone-exterior">', unsafe_allow_html=True)
if st.button("🔄 Réinitialiser la partie", key="btn_reset_global"):
    st.session_state.board = [7] * 14
    st.session_state.scores = [0, 0]
    st.session_state.tour = 0
    st.session_state.message = "Au tour du Joueur 1"
    st.session_state.game_over = False
    st.query_params.clear()
    st.markdown("<script>window.parent.songoEndTime = Date.now() + 120000;</script>", unsafe_allow_html=True)
    st.rerun()
st.markdown('</div>', unsafe_allow_html=True)

# --- 5. COMPOSANT JAVASCRIPT POUR LE CHRONO ET LE VERDICT ---
# Durée définie ici à 120 secondes (2 minutes) pour le match
components.html("""
<script>
    const duration = 120000; // 2 minutes en millisecondes
    if (!window.parent.songoEndTime || window.parent.location.search.indexOf('time_up') === -1) {
        if (!window.parent.songoEndTime) window.parent.songoEndTime = Date.now() + duration;
    }

    const timerInterval = setInterval(() => {
        const remaining = window.parent.songoEndTime - Date.now();
        const display = window.parent.document.getElementById('custom-timer');
        
        if (remaining <= 0) {
            clearInterval(timerInterval);
            if (display) display.innerText = "00:00";
            
            // Vérifie si on a déjà notifié Streamlit pour éviter la boucle infinie
            const urlParams = new URLSearchParams(window.parent.location.search);
            if (urlParams.get('time_up') !== 'true') {
                window.parent.location.href = window.parent.location.origin + window.parent.location.pathname + '?time_up=true';
            }
        } else {
            const totalSeconds = Math.floor(remaining / 1000);
            const minutes = String(Math.floor(totalSeconds / 60)).padStart(2, '0');
            const seconds = String(totalSeconds % 60).padStart(2, '0');
            if (display) display.innerText = minutes + ':' + seconds;
        }
    }, 200);
</script>
""", height=0)