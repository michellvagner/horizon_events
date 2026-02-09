chcp 65001
@echo off
echo Instalando dependências com Pipenv...
python -m pipenv install

echo Executando o script principal...
python -m pipenv run python main.py

echo.

pause