"""
Script de test pour vérifier l'installation et les fonctionnalités
"""

import sys
from pathlib import Path
import io

# Forcer l'encodage UTF-8 pour Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def test_imports():
    """Teste l'import de toutes les dépendances"""
    print("Test des imports...")
    
    try:
        import streamlit as st
        print("  [OK] Streamlit")
    except ImportError as e:
        print(f"  [ERREUR] Streamlit: {e}")
        return False
    
    try:
        import pyautogui as pg
        print("  [OK] PyAutoGUI")
    except ImportError as e:
        print(f"  [ERREUR] PyAutoGUI: {e}")
        return False
    
    try:
        import cv2
        print("  [OK] OpenCV")
    except ImportError as e:
        print(f"  [ERREUR] OpenCV: {e}")
        return False
    
    try:
        import numpy as np
        print("  [OK] NumPy")
    except ImportError as e:
        print(f"  [ERREUR] NumPy: {e}")
        return False
    
    try:
        from PIL import Image
        print("  [OK] Pillow")
    except ImportError as e:
        print(f"  [ERREUR] Pillow: {e}")
        return False
    
    try:
        import keyboard
        print("  [OK] Keyboard")
    except ImportError as e:
        print(f"  [ERREUR] Keyboard: {e}")
        return False
    
    print("\n[OK] Tous les modules sont correctement installes!\n")
    return True


def test_utils():
    """Teste le module utils"""
    print("Test du module utils...")
    
    try:
        from utils import (
            CoordinatesManager,
            TemplateManager,
            ButtonDetector,
            AutoClicker,
            ButtonConfig
        )
        print("  [OK] Module utils importe correctement")
        
        # Test de base des classes
        coords_manager = CoordinatesManager(Path("test_coords.json"))
        template_manager = TemplateManager(Path("test_templates"))
        
        print("  [OK] Classes instanciees correctement")
        
        return True
    except Exception as e:
        print(f"  [ERREUR] Erreur: {e}")
        return False


def test_screen_capture():
    """Teste la capture d'écran"""
    print("\nTest de la capture d'ecran...")
    
    try:
        import pyautogui as pg
        import cv2
        import numpy as np
        
        # Capturer l'écran
        screenshot = pg.screenshot()
        img_array = np.array(screenshot)
        
        print(f"  [OK] Capture reussie: {img_array.shape}")
        
        # Tester la conversion OpenCV
        img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        print(f"  [OK] Conversion OpenCV reussie")
        
        return True
    except Exception as e:
        print(f"  [ERREUR] Erreur: {e}")
        return False


def test_mouse_position():
    """Teste la récupération de la position de la souris"""
    print("\nTest de la position de la souris...")
    
    try:
        import pyautogui as pg
        
        x, y = pg.position()
        print(f"  [OK] Position actuelle: ({x}, {y})")
        
        return True
    except Exception as e:
        print(f"  [ERREUR] Erreur: {e}")
        return False


def test_file_structure():
    """Vérifie la structure des fichiers"""
    print("\nVerification de la structure des fichiers...")
    
    required_files = [
        "autosell_streamlit.py",
        "utils.py",
        "requirements.txt",
        "README.md",
        "QUICKSTART.md",
        "launch.bat"
    ]
    
    missing = []
    for file in required_files:
        if Path(file).exists():
            print(f"  [OK] {file}")
        else:
            print(f"  [ERREUR] {file} (manquant)")
            missing.append(file)
    
    if missing:
        print(f"\n[ATTENTION] Fichiers manquants: {', '.join(missing)}")
        return False
    
    print("\n[OK] Tous les fichiers sont presents!")
    return True


def main():
    """Exécute tous les tests"""
    print("=" * 60)
    print("  TEST DE L'INSTALLATION - Auto Sell Albion Online")
    print("=" * 60)
    print()
    
    tests = [
        ("Imports des dependances", test_imports),
        ("Module utils", test_utils),
        ("Capture d'ecran", test_screen_capture),
        ("Position de la souris", test_mouse_position),
        ("Structure des fichiers", test_file_structure)
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n[ERREUR] Erreur inattendue dans {name}: {e}")
            results.append((name, False))
        print()
    
    # Résumé
    print("=" * 60)
    print("  RESUME DES TESTS")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "[OK] PASS" if result else "[ERREUR] FAIL"
        print(f"{status} - {name}")
    
    print()
    print(f"Resultat: {passed}/{total} tests reussis")
    
    if passed == total:
        print("\n[SUCCES] Tous les tests sont passes! Vous pouvez lancer l'application.")
        print("\nPour demarrer:")
        print("  1. Double-cliquez sur launch.bat")
        print("  2. Ou executez: streamlit run autosell_streamlit.py")
    else:
        print("\n[ATTENTION] Certains tests ont echoue. Veuillez corriger les problemes avant de continuer.")
        print("\nSolutions courantes:")
        print("  - Si des modules manquent: pip install -r requirements.txt")
        print("  - Si des fichiers manquent: telechargez a nouveau le projet complet")
    
    print("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[ATTENTION] Tests interrompus par l'utilisateur")
    except Exception as e:
        print(f"\n\n[ERREUR] Erreur fatale: {e}")
        import traceback
        traceback.print_exc()
    
    input("\nAppuyez sur Entree pour quitter...")
