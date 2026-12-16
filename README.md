# Pentium Cyber Range — Phase 1

Лёгкая read-only веб-панель для Ubuntu Server на Pentium / 4 GB RAM. Нужны только Python 3 и systemd; Docker не требуется.

## Установка

    git clone https://github.com/Grigory-homelab/pentium-cyber-range-.git
    cd pentium-cyber-range-
    sudo bash install.sh

Установщик создаст API-токен и выведет его. Сохрани токен.

## Подключение из кабинета

    ssh -L 8765:127.0.0.1:8765 USER@SERVER_IP

Не закрывая SSH-сессию, открой http://127.0.0.1:8765 и введи токен.

Панель показывает загрузку CPU, ОЗУ, корневого диска и uptime. Она слушает только localhost; не открывай порт 8765 в интернет.
