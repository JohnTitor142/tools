@echo off
echo ========================================
echo  Installation des dependances
echo  Auto Sell Albion Online - Streamlit
echo ========================================
echo.

REM Vérifier si Python est installé
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERREUR] Python n'est pas installe ou n'est pas dans le PATH
    echo.
    echo Veuillez installer Python depuis https://www.python.org/
    echo Assurez-vous de cocher "Add Python to PATH" pendant l'installation
    echo.
    pause
    exit /b 1
)

echo [OK] Python est installe
python --version
echo.

echo Installation des dependances en cours...
echo Cela peut prendre quelques minutes...
echo.

pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo.
    echo [ERREUR] Echec de l'installation des dependances
    echo.
    echo Solutions possibles:
    echo 1. Verifier votre connexion internet
    echo 2. Essayer avec: pip install --upgrade pip
    echo 3. Essayer avec: python -m pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)

echo.
echo ========================================
echo  Installation terminee avec succes!
echo ========================================
echo.
echo Prochaines etapes:
echo.
echo 1. Testez l'installation:
echo    python test_installation.py
echo.
echo 2. Lancez l'application:
echo    Utilisez launch.bat ou:
echo    streamlit run autosell_streamlit.py
echo.
echo 3. Consultez QUICKSTART.md pour le guide de demarrage
echo.

pause
