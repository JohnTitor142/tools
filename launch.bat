@echo off
echo ========================================
echo  Auto Sell Albion Online - Streamlit
echo ========================================
echo.

REM Vérifier si Python est installé
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERREUR] Python n'est pas installe ou n'est pas dans le PATH
    echo Veuillez installer Python depuis https://www.python.org/
    pause
    exit /b 1
)

echo [OK] Python est installe
echo.

REM Vérifier si les dépendances sont installées
echo Verification des dependances...
pip show streamlit >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Installation des dependances...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [ERREUR] Echec de l'installation des dependances
        pause
        exit /b 1
    )
    echo [OK] Dependances installees
) else (
    echo [OK] Dependances deja installees
)

echo.
echo ========================================
echo  Lancement de l'application...
echo ========================================
echo.
echo L'application va s'ouvrir dans votre navigateur
echo Navigation: utilisez le menu lateral pour changer de page
echo   - Page 1: Auto Sell (vente automatique)
echo   - Page 2: Auto Loot (loot automatique)
echo.
echo Appuyez sur Ctrl+C dans cette fenetre pour arreter le serveur
echo.

REM Lancer Streamlit
streamlit run Home.py

pause
