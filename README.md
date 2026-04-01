Веб-приложение для сравнения котировок акций за выбранный период:
- выбор одного или нескольких тикеров;
- отображение графика котировок (нормализованные значения);
- расчет лучшей и худшей акции за период. 


1) Создание виртуального окружения и его активация.
    python3.12 -m venv venv
    source venv/Scripts/activate

2) Установка зависимотей.
    python.exe -m pip install --upgrade pip
    pip install -r requirements.txt

3) Настройка SSL-сертификата для Git Bash (если есть ошибка `curl: (77)`).
   Эти команды копируют `cacert.pem` в путь без кириллицы и задают переменные окружения,
   чтобы `yfinance/requests` корректно проверяли HTTPS-сертификаты.
    python -c "import certifi,shutil,os; os.makedirs('C:/certs', exist_ok=True); shutil.copy(certifi.where(), 'C:/certs/cacert.pem'); print('copied')"

    export SSL_CERT_FILE=/c/certs/cacert.pem
    export REQUESTS_CA_BUNDLE=/c/certs/cacert.pem

4) Запускаем проект 
    streamlit run app.py
