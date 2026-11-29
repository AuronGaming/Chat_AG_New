@echo off
echo === Обфускация кода PyArmor ===

# Удаляем старую обфускацию
if exist "dist_obfuscated" rmdir /s /q "dist_obfuscated"

# Обфускаем все Python файлы
pyarmor obfuscate --recursive --output dist_obfuscated Chat_AG.py
pyarmor obfuscate --recursive --output dist_obfuscated\main_screen main_screen\*.py
pyarmor obfuscate --recursive --output dist_obfuscated\settings_window settings_window\*.py
pyarmor obfuscate --recursive --output dist_obfuscated\parameters parameters\*.py
pyarmor obfuscate --recursive --output dist_obfuscated\core core\*.py
pyarmor obfuscate --recursive --output dist_obfuscated\platforms platforms\*.py
pyarmor obfuscate --recursive --output dist_obfuscated\tts tts\*.py
pyarmor obfuscate --recursive --output dist_obfuscated\tray tray\*.py
pyarmor obfuscate --recursive --output dist_obfuscated\visual visual\*.py

echo === Обфускация завершена ===
echo Обфусцированный код в папке dist_obfuscated/
pause