"""
Script de test pour le Shift+Clic
Lance ce script, puis tu as 5 secondes pour positionner ta souris sur un item dans le jeu
"""

import pyautogui as pg
import time
import keyboard

print("=" * 60)
print("  TEST SHIFT+CLIC")
print("=" * 60)
print()
print("Positionne ta souris sur un item dans le jeu...")
print("Le script va tester 3 méthodes de shift+clic dans 5 secondes...")
print()

time.sleep(5)

x, y = pg.position()
print(f"Position détectée: ({x}, {y})")
print()

# ========================================
# MÉTHODE 1: PyAutoGUI keyDown/keyUp
# ========================================
print("Test 1: PyAutoGUI keyDown/keyUp")
pg.moveTo(x, y)
time.sleep(0.1)

pg.keyDown('shift')
time.sleep(0.05)
pg.click()
time.sleep(0.05)
pg.keyUp('shift')

print("✓ Shift+Clic (méthode 1) effectué")
time.sleep(2)

# ========================================
# MÉTHODE 2: Keyboard module
# ========================================
print("\nTest 2: Module keyboard")
pg.moveTo(x, y)
time.sleep(0.1)

keyboard.press('shift')
time.sleep(0.05)
pg.click()
time.sleep(0.05)
keyboard.release('shift')

print("✓ Shift+Clic (méthode 2) effectué")
time.sleep(2)

# ========================================
# MÉTHODE 3: PyAutoGUI avec maintien long
# ========================================
print("\nTest 3: PyAutoGUI avec maintien plus long")
pg.moveTo(x, y)
time.sleep(0.1)

pg.keyDown('shift')
time.sleep(0.1)  # Maintien plus long
pg.click()
time.sleep(0.1)
pg.keyUp('shift')

print("✓ Shift+Clic (méthode 3) effectué")
time.sleep(2)

# ========================================
# MÉTHODE 4: PyAutoGUI hotkey
# ========================================
print("\nTest 4: PyAutoGUI hotkey")
pg.moveTo(x, y)
time.sleep(0.1)

pg.hotkey('shift', 'click')  # Peut ne pas fonctionner

print("✓ Shift+Clic (méthode 4) tenté")
time.sleep(2)

print()
print("=" * 60)
print("Tests terminés!")
print()
print("Résultats:")
print("- Si un item a été looté → La méthode correspondante fonctionne")
print("- Si rien ne s'est passé → Aucune méthode ne fonctionne")
print()
print("Note: Dans Albion, Shift+Clic = loot rapide d'un item")
print("=" * 60)

input("\nAppuie sur Entrée pour quitter...")
