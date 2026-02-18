import streamlit as st
import pyautogui as pg
import cv2
import numpy as np
import time
import threading
import logging
import keyboard

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration de la page
st.set_page_config(
    page_title="Auto Loot - Albion Online",
    page_icon="💰",
    layout="wide"
)

# Style CSS
st.markdown("""
    <style>
    .main {background-color: #0e1117;}
    .stButton>button {
        width: 100%;
        height: 60px;
        font-size: 18px;
        font-weight: bold;
        border-radius: 10px;
    }
    .success-box {
        background-color: #1e4620;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #4CAF50;
        margin: 5px 0;
    }
    .warning-box {
        background-color: #4a3c0a;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #FF9800;
        margin: 5px 0;
    }
    .info-box {
        background-color: #0a2540;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #2196F3;
        margin: 10px 0;
    }
    </style>
""", unsafe_allow_html=True)

# Initialisation session state
if 'loot_running' not in st.session_state:
    st.session_state.loot_running = False
if 'loot_stop_requested' not in st.session_state:
    st.session_state.loot_stop_requested = False
if 'items_looted' not in st.session_state:
    st.session_state.items_looted = 0
if 'loot_grid_coords' not in st.session_state:
    st.session_state.loot_grid_coords = {
        'top_left': None,
        'bottom_right': None
    }
if 'loot_stop_key' not in st.session_state:
    st.session_state.loot_stop_key = 'q'


def save_loot_coords():
    """Sauvegarde les coordonnées de la grille"""
    import json
    with open('loot_coordinates.json', 'w') as f:
        json.dump(st.session_state.loot_grid_coords, f, indent=2)
    logger.info("Coordonnées de grille sauvegardées")


def load_loot_coords():
    """Charge les coordonnées de la grille"""
    import json
    from pathlib import Path
    if Path('loot_coordinates.json').exists():
        with open('loot_coordinates.json', 'r') as f:
            coords = json.load(f)
            st.session_state.loot_grid_coords = {
                'top_left': tuple(coords['top_left']) if coords['top_left'] else None,
                'bottom_right': tuple(coords['bottom_right']) if coords['bottom_right'] else None
            }
        logger.info("Coordonnées de grille chargées")
        return True
    return False


def detect_loot_window():
    """Détecte si la fenêtre de loot est ouverte au centre de l'écran"""
    try:
        # Capturer le centre de l'écran
        screen_width, screen_height = pg.size()
        center_x, center_y = screen_width // 2, screen_height // 2
        
        # Zone de recherche autour du centre (ajustable)
        search_width, search_height = 400, 300
        region = (
            center_x - search_width // 2,
            center_y - search_height // 2,
            search_width,
            search_height
        )
        
        screenshot = pg.screenshot(region=region)
        img = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        
        # Détection basique: chercher des pixels spécifiques de la fenêtre de loot
        # Albion utilise des couleurs brunes/orange pour les fenêtres
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        
        # Plage de couleur pour la fenêtre de loot (ajuster selon besoin)
        lower_brown = np.array([10, 50, 50])
        upper_brown = np.array([30, 255, 255])
        
        mask = cv2.inRange(hsv, lower_brown, upper_brown)
        brown_pixels = cv2.countNonZero(mask)
        
        # Si assez de pixels marrons, fenêtre probablement présente
        threshold = 5000  # Ajustable
        return brown_pixels > threshold
    
    except Exception as e:
        logger.error(f"Erreur détection fenêtre: {e}")
        return False


def is_trash_item(img_region):
    """
    Détecte si un item est un déchet (croix rouge au milieu)
    """
    try:
        # Convertir en HSV pour détecter le rouge
        hsv = cv2.cvtColor(img_region, cv2.COLOR_BGR2HSV)
        
        # Plages pour le rouge (la croix)
        # Rouge peut être en deux zones en HSV
        lower_red1 = np.array([0, 100, 100])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([160, 100, 100])
        upper_red2 = np.array([180, 255, 255])
        
        mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        mask = cv2.bitwise_or(mask1, mask2)
        
        red_pixels = cv2.countNonZero(mask)
        
        # Si assez de pixels rouges au centre, c'est un déchet
        return red_pixels > 50
    except:
        return False


def is_empty_slot(img_region):
    """
    Détecte si une case est vide (fond brun/beige uniforme)
    """
    try:
        # Calculer la variance de couleur
        gray = cv2.cvtColor(img_region, cv2.COLOR_BGR2GRAY)
        variance = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        # Si très peu de variance, la case est probablement vide
        return variance < 20
    except:
        return True


def find_loot_items():
    """
    Trouve les coordonnées des objets à looter
    Détecte la grille d'items et filtre les cases vides et déchets
    """
    try:
        screen_width, screen_height = pg.size()
        center_x, center_y = screen_width // 2, screen_height // 2
        
        # Zone des objets de loot (gauche de la fenêtre)
        loot_region = (
            center_x - 250,  # Plus large pour capturer toute la grille
            center_y - 200,  # Plus haut
            200,             # Largeur zone de loot
            400              # Hauteur zone de loot
        )
        
        screenshot = pg.screenshot(region=loot_region)
        img = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        
        # Détecter les contours des cases
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Appliquer un seuil pour détecter les bordures des cases
        _, thresh = cv2.threshold(gray, 40, 255, cv2.THRESH_BINARY)
        
        # Trouver les contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        items = []
        for contour in contours:
            area = cv2.contourArea(contour)
            
            # Filtrer par taille (cases d'items sont ~2000-3500 pixels carrés)
            if 1800 < area < 4500:
                x, y, w, h = cv2.boundingRect(contour)
                
                # Vérifier le ratio (cases sont carrées)
                ratio = w / h if h > 0 else 0
                if 0.8 < ratio < 1.2:
                    # Extraire la région de l'item
                    item_region = img[y:y+h, x:x+w]
                    
                    # Vérifier si c'est une case vide
                    if is_empty_slot(item_region):
                        continue
                    
                    # Vérifier si c'est un déchet
                    if is_trash_item(item_region):
                        logger.info(f"Déchet détecté à ({x}, {y}) - ignoré")
                        continue
                    
                    # Convertir en coordonnées absolues (centre de la case)
                    abs_x = loot_region[0] + x + w // 2
                    abs_y = loot_region[1] + y + h // 2
                    
                    items.append((abs_x, abs_y))
                    logger.info(f"Item valide trouvé à ({abs_x}, {abs_y})")
        
        return items
    
    except Exception as e:
        logger.error(f"Erreur recherche objets: {e}")
        return []


def shift_click_item(x, y):
    """Shift+clic gauche sur un objet"""
    try:
        # Déplacer la souris
        pg.moveTo(x, y, duration=0.05)
        time.sleep(0.05)
        
        # Méthode manuelle avec pyautogui
        pg.keyDown('shift')
        pg.click()
        pg.keyUp('shift')
        
        logger.info(f"Shift+clic sur ({x}, {y})")
        time.sleep(0.05)
        return True
    except Exception as e:
        logger.error(f"Erreur shift+clic: {e}")
        return False


def get_loot_grid_positions(top_left, bottom_right):
    """
    Retourne les positions de la grille de loot basées sur la calibration
    Grille 3 colonnes × 4 lignes
    """
    if not top_left or not bottom_right:
        logger.error("Grille non calibrée!")
        return []
    
    # Calculer l'espacement
    width = bottom_right[0] - top_left[0]
    height = bottom_right[1] - top_left[1]
    
    # 3 colonnes, 4 lignes
    cols = 3
    rows = 4
    
    # Espacement entre cases
    col_spacing = width / (cols - 1) if cols > 1 else 0
    row_spacing = height / (rows - 1) if rows > 1 else 0
    
    positions = []
    for row in range(rows):
        for col in range(cols):
            x = int(top_left[0] + (col * col_spacing))
            y = int(top_left[1] + (row * row_spacing))
            positions.append((x, y))
    
    logger.info(f"Grille calculée: {len(positions)} positions (3×4)")
    return positions


def shift_click_all_slots(top_left, bottom_right, use_detection=False, stop_check_callback=None):
    """
    Clique sur toutes les cases de loot
    
    Args:
        top_left: Coordonnées coin haut-gauche
        bottom_right: Coordonnées coin bas-droite
        use_detection: Si True, filtre les cases vides et déchets
        stop_check_callback: Fonction pour vérifier si arrêt demandé
    """
    positions = get_loot_grid_positions(top_left, bottom_right)
    
    if not positions:
        logger.error("Impossible de générer la grille")
        return 0
    
    clicked_count = 0
    
    for x, y in positions:
        # Vérifier si arrêt demandé
        if stop_check_callback and stop_check_callback():
            logger.info("Arrêt demandé dans shift_click_all_slots")
            break
        
        # Si détection activée, vérifier la case
        if use_detection:
            try:
                slot_region = pg.screenshot(region=(x-25, y-25, 50, 50))
                slot_img = cv2.cvtColor(np.array(slot_region), cv2.COLOR_RGB2BGR)
                
                if is_empty_slot(slot_img):
                    logger.debug(f"Case vide ignorée à ({x}, {y})")
                    continue
                
                if is_trash_item(slot_img):
                    logger.info(f"Déchet ignoré à ({x}, {y})")
                    continue
            except Exception as e:
                logger.error(f"Erreur détection case: {e}")
        
        # Shift+Clic sur la case
        if shift_click_item(x, y):
            clicked_count += 1
    
    logger.info(f"Cliqué sur {clicked_count} cases")
    return clicked_count


def scroll_loot_window(top_left, bottom_right):
    """Scroll vers le bas dans la fenêtre de loot"""
    try:
        # Utiliser le centre de la grille pour scroller
        if top_left and bottom_right:
            scroll_x = (top_left[0] + bottom_right[0]) // 2
            scroll_y = (top_left[1] + bottom_right[1]) // 2
        else:
            screen_width, screen_height = pg.size()
            scroll_x = screen_width // 2
            scroll_y = screen_height // 2
        
        pg.moveTo(scroll_x, scroll_y, duration=0.05)
        time.sleep(0.05)
        
        # Scroll vers le bas
        for _ in range(3):
            pg.scroll(-5)
            time.sleep(0.05)
        
        logger.info("Scroll vers le bas")
        time.sleep(0.3)
        
        return True
    except Exception as e:
        logger.error(f"Erreur scroll: {e}")
        return False


def auto_loot_cycle(top_left, bottom_right, use_detection=False, stop_check_callback=None):
    """
    Exécute un cycle complet d'auto-loot
    """
    if not detect_loot_window():
        logger.info("Fenêtre de loot non détectée")
        return False
    
    logger.info("Fenêtre de loot détectée!")
    
    max_scroll_attempts = 5
    
    for scroll_attempt in range(max_scroll_attempts):
        if stop_check_callback and stop_check_callback():
            logger.info("Arrêt demandé")
            break
        
        logger.info(f"Passage {scroll_attempt + 1}/{max_scroll_attempts}")
        
        # Cliquer sur toutes les cases de la page actuelle
        clicked = shift_click_all_slots(top_left, bottom_right, use_detection, stop_check_callback)
        
        # Si aucune case cliquée, on a probablement fini
        if clicked == 0:
            logger.info("Aucune case cliquée, loot terminé")
            break
        
        # Scroll pour voir plus d'objets
        if scroll_attempt < max_scroll_attempts - 1:
            scroll_loot_window(top_left, bottom_right)
    
    # Fermer la fenêtre
    close_loot_window()
    logger.info("Cycle de loot terminé")
    return True


def close_loot_window():
    """Ferme la fenêtre de loot avec ESC"""
    try:
        pg.press('esc')
        logger.info("Fenêtre de loot fermée (ESC)")
        time.sleep(0.2)
        return True
    except Exception as e:
        logger.error(f"Erreur fermeture: {e}")
        return False


def run_auto_loot(check_interval=1.0, stop_key='q', use_detection=False, top_left=None, bottom_right=None):
    """
    Boucle principale: surveille l'apparition de fenêtres de loot
    """
    # Variable locale pour contrôle d'arrêt
    stop_requested = [False]  # Utiliser liste pour mutabilité dans nested function
    items_looted = 0
    
    # Callback pour vérifier l'arrêt
    def check_stop():
        return stop_requested[0]
    
    # Configurer le listener de la touche d'arrêt
    def on_stop_key_press(event):
        if event.name.lower() == stop_key.lower():
            stop_requested[0] = True
            logger.info(f"Touche {stop_key.upper()} pressée - Arrêt demandé")
    
    keyboard.on_press(on_stop_key_press)
    
    mode_text = "avec détection" if use_detection else "mode grille simple"
    logger.info(f"Auto-loot démarré ({mode_text})")
    logger.info(f"Appuyez sur {stop_key.upper()} pour arrêter")
    
    try:
        while not stop_requested[0]:
            # Vérifier si une fenêtre de loot est présente
            if detect_loot_window():
                logger.info("Fenêtre de loot détectée! Démarrage du loot...")
                auto_loot_cycle(top_left, bottom_right, use_detection, check_stop)
            
            # Vérifier à nouveau l'arrêt
            if stop_requested[0]:
                break
            
            # Attendre avant la prochaine vérification
            time.sleep(check_interval)
    
    finally:
        keyboard.unhook_all()
        logger.info(f"Auto-loot arrêté")


# Interface
st.title("💰 Auto Loot - Albion Online")
st.markdown("### Loot automatique des corps")

# Sidebar
with st.sidebar:
    st.header("⚙️ Configuration")
    
    check_interval = st.slider(
        "Intervalle de vérification (secondes)",
        min_value=0.5,
        max_value=5.0,
        value=1.0,
        step=0.5,
        help="Temps entre chaque vérification de fenêtre de loot"
    )
    
    use_detection = st.checkbox(
        "Filtrer cases vides/déchets",
        value=False,
        help="Mode avancé: ignore les cases vides et les déchets (expérimental)"
    )
    
    stop_key = st.text_input(
        "Touche d'arrêt",
        value=st.session_state.loot_stop_key,
        max_chars=1,
        help="Touche pour arrêter le programme (une seule lettre)",
        key="stop_key_input"
    ).lower()
    
    # Sauvegarder la touche dans session_state
    if stop_key and len(stop_key) == 1:
        st.session_state.loot_stop_key = stop_key
    else:
        st.warning("⚠️ Entrez une seule lettre")
        stop_key = st.session_state.loot_stop_key
    
    st.divider()
    
    st.subheader("📊 Statistiques")
    st.metric("Objets lootés", st.session_state.items_looted)
    
    if st.session_state.loot_running:
        st.success("🔄 En cours")
        if use_detection:
            st.info("Mode: Détection activée")
        else:
            st.info("Mode: Grille simple")
    else:
        st.info("✅ Prêt")
    
    st.divider()
    
    if st.button("🔄 Réinitialiser stats"):
        st.session_state.items_looted = 0
        st.rerun()

# Colonnes principales
col1, col2 = st.columns([2, 1])

with col1:
    st.header("🎯 Contrôle")
    
    # Bouton principal
    if not st.session_state.loot_running:
        # Vérifier si calibré
        is_calibrated = (st.session_state.loot_grid_coords['top_left'] is not None and 
                        st.session_state.loot_grid_coords['bottom_right'] is not None)
        
        if st.button("🚀 DÉMARRER AUTO-LOOT", type="primary", use_container_width=True, disabled=not is_calibrated):
            if is_calibrated:
                st.session_state.loot_running = True
                st.session_state.loot_stop_requested = False
                st.session_state.items_looted = 0
                
                top_left = st.session_state.loot_grid_coords['top_left']
                bottom_right = st.session_state.loot_grid_coords['bottom_right']
                
                thread = threading.Thread(
                    target=run_auto_loot, 
                    args=(check_interval, stop_key, use_detection, top_left, bottom_right)
                )
                thread.daemon = True
                thread.start()
                st.rerun()
            else:
                st.error("❌ Veuillez d'abord calibrer la grille!")
        
        if not is_calibrated:
            st.warning("⚠️ Calibration requise avant de démarrer")
    else:
        if st.button("🛑 ARRÊTER", type="secondary", use_container_width=True):
            st.session_state.loot_stop_requested = True
            st.session_state.loot_running = False
            st.rerun()
        
        st.info(f"💡 Appuyez sur **{stop_key.upper()}** pour arrêter à tout moment")
    
    st.divider()
    
    # Section calibration
    st.header("🎯 Calibration de la grille")
    
    st.markdown("""
    <div class="info-box">
    <h4>📋 Instructions de calibration</h4>
    <p>Ouvrez une fenêtre de loot dans le jeu, puis:</p>
    <ol>
        <li>Calibrez le <strong>coin haut-gauche</strong> (première case en haut à gauche)</li>
        <li>Calibrez le <strong>coin bas-droite</strong> (dernière case en bas à droite)</li>
        <li>Le script calculera automatiquement la grille 3×4</li>
    </ol>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Boutons de calibration
    cal_col1, cal_col2 = st.columns(2)
    
    with cal_col1:
        if st.button("1️⃣ Calibrer HAUT-GAUCHE", use_container_width=True):
            st.info("⏱️ Positionnez votre souris sur la première case (haut-gauche) - 5 secondes...")
            time.sleep(5)
            x, y = pg.position()
            st.session_state.loot_grid_coords['top_left'] = (x, y)
            save_loot_coords()
            st.success(f"✅ Haut-gauche calibré: ({x}, {y})")
            st.rerun()
    
    with cal_col2:
        if st.button("2️⃣ Calibrer BAS-DROITE", use_container_width=True):
            st.info("⏱️ Positionnez votre souris sur la dernière case (bas-droite) - 5 secondes...")
            time.sleep(5)
            x, y = pg.position()
            st.session_state.loot_grid_coords['bottom_right'] = (x, y)
            save_loot_coords()
            st.success(f"✅ Bas-droite calibré: ({x}, {y})")
            st.rerun()
    
    if st.button("📂 Charger calibration", use_container_width=True):
        if load_loot_coords():
            st.success("✅ Calibration chargée!")
            st.rerun()
        else:
            st.warning("⚠️ Aucune calibration sauvegardée")
    
    st.divider()
    
    st.header("📋 Instructions d'utilisation")
    
    st.markdown("""
    ### Comment utiliser:
    
    **1. Calibration (une seule fois):**
    - Ouvrez une fenêtre de loot dans le jeu
    - Calibrez le coin haut-gauche (1ère case)
    - Calibrez le coin bas-droite (dernière case visible avant scroll)
    - La grille 3×4 sera calculée automatiquement
    
    **2. Utilisation:**
    - Cliquez sur "Démarrer Auto-Loot"
    - Le programme surveille les fenêtres de loot
    - Quand un corps est ouvert:
      - ✅ Shift+Clic sur toutes les cases (3×4)
      - ✅ Scroll vers le bas
      - ✅ Répète jusqu'à tout looter
      - ✅ Ferme la fenêtre (ESC)
    
    **3. Modes:**
    - **Simple** (défaut): Clique sur toutes les cases
    - **Avec détection**: Filtre les cases vides et déchets
    
    ### Notes:
    - Grille: **3 colonnes × 4 lignes** (12 cases par page)
    - Vérifie toutes les **{} secondes**
    - Appuyez sur **{}** pour arrêter
    """.format(check_interval, stop_key.upper()))

with col2:
    st.header("📍 État de la calibration")
    
    # Afficher les coordonnées
    top_left = st.session_state.loot_grid_coords['top_left']
    bottom_right = st.session_state.loot_grid_coords['bottom_right']
    
    if top_left:
        st.markdown(f"""
            <div class="success-box">
            <strong>COIN HAUT-GAUCHE</strong><br>
            📍 X: {top_left[0]}, Y: {top_left[1]}
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
            <div class="warning-box">
            <strong>COIN HAUT-GAUCHE</strong><br>
            ⚠️ Non calibré
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    if bottom_right:
        st.markdown(f"""
            <div class="success-box">
            <strong>COIN BAS-DROITE</strong><br>
            📍 X: {bottom_right[0]}, Y: {bottom_right[1]}
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
            <div class="warning-box">
            <strong>COIN BAS-DROITE</strong><br>
            ⚠️ Non calibré
            </div>
        """, unsafe_allow_html=True)
    
    st.divider()
    
    st.subheader("📊 Info grille")
    
    if top_left and bottom_right:
        width = bottom_right[0] - top_left[0]
        height = bottom_right[1] - top_left[1]
        st.success("✅ Grille calibrée!")
        st.write(f"Largeur: {width}px")
        st.write(f"Hauteur: {height}px")
        st.write("Grille: 3 colonnes × 4 lignes")
        st.write(f"Total: 12 cases par page")
    else:
        st.info("En attente de calibration")
    
    st.divider()
    st.header("⚙️ Configuration avancée")
    
    st.markdown("""
    ### Détection automatique
    
    Le programme détecte:
    - 🎯 Fenêtre de loot au centre de l'écran
    - 📦 Objets dans la zone de loot (gauche)
    - 📜 Ascenseur pour scroller
    
    ### Actions automatiques
    
    - **Shift+Clic** sur chaque objet
    - **Scroll** vers le bas si objets présents
    - **ESC** pour fermer quand terminé
    
    ### Personnalisation
    
    Si la détection ne fonctionne pas bien,
    vous pouvez ajuster dans le code:
    - Taille de la zone de recherche
    - Couleurs de détection
    - Taille des icônes d'objets
    """)
    
    st.divider()
    
    st.subheader("🔧 Debug")
    
    if st.button("🔍 Tester détection fenêtre"):
        if detect_loot_window():
            st.success("✅ Fenêtre de loot détectée!")
        else:
            st.warning("⚠️ Aucune fenêtre de loot détectée")
    
    if st.button("📦 Chercher objets"):
        items = find_loot_items()
        if items:
            st.success(f"✅ {len(items)} objets trouvés")
            for i, (x, y) in enumerate(items, 1):
                st.write(f"Objet {i}: ({x}, {y})")
        else:
            st.info("Aucun objet trouvé")
    
    if st.button("📸 Capturer zone de loot"):
        try:
            screen_width, screen_height = pg.size()
            center_x, center_y = screen_width // 2, screen_height // 2
            loot_region = (center_x - 250, center_y - 200, 200, 400)
            screenshot = pg.screenshot(region=loot_region)
            
            # Sauvegarder temporairement
            screenshot.save("debug_loot_zone.png")
            st.image("debug_loot_zone.png", caption="Zone de détection", use_container_width=True)
            st.success("✅ Image capturée: debug_loot_zone.png")
        except Exception as e:
            st.error(f"Erreur: {e}")

# Footer
st.markdown("---")
st.markdown("""
    <div style="text-align: center; color: #888;">
    <p>💡 <strong>Astuce:</strong> Laissez le programme tourner pendant que vous farmez</p>
    <p>⚡ Il lootera automatiquement chaque corps que vous ouvrez</p>
    </div>
""", unsafe_allow_html=True)
