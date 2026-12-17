# Pentium Cyber Range

Лёгкая домашняя кибер-песочница для Ubuntu Server, включая старые Pentium-системы с 4 GB RAM. Управление через веб-панель по SSH-туннелю. По умолчанию панель слушает только `127.0.0.1`.

## Установка
```bash
git clone https://github.com/Grigory-homelab/pentium-cyber-range-.git
cd pentium-cyber-range-
sudo bash install.sh
```

Установщик проверит ОС, установит Docker Engine и Compose plugin при необходимости, сгенерирует токен, установит systemd-службу и подготовит лаборатории. После установки он покажет токен и команду подключения.

На своём компьютере:
```bash
ssh -L 8765:127.0.0.1:8765 USER@SERVER_IP
```
Открой http://127.0.0.1:8765 и введи токен.

## Возможности
- Control Center: CPU, RAM, swap, диск, uptime.
- Lab Manager: запуск и остановка DVWA, OWASP Juice Shop и WebGoat (одна цель за раз).\n- Red Team API: ограниченный Nmap-сканер только 127.0.0.1 и проверка HTTP-заголовков/доступности учебных целей.\n- Blue Team API: просмотр журналов службы, SSH/auth и списка Docker-контейнеров.\n- Mission API: каталог учебных миссий.\n- Forensics API: SHA-256 файлов из `/opt/pentium-cyber-range/evidence` (до 50 MB).\n- Установщик ставит Nmap, tcpdump и TShark.
- Токен-аутентификация, systemd, автозапуск, журналы.
- Уязвимые лаборатории привязаны к loopback и не публикуются в LAN/WAN.

## Важно
На 4 GB RAM запускай только одну лабораторию одновременно. Не открывай порты лабораторий в интернет и не меняй bind-адрес на 0.0.0.0. Доступ к панели и лабораториям — через SSH-туннель.

Команды:
`sudo systemctl status pentium-cyber-range`
`sudo journalctl -u pentium-cyber-range -f`
`sudo bash uninstall.sh` — удалить панель (Docker и образы сохраняются).

Подробнее: [архитектура](docs/ARCHITECTURE.md), [полный план](docs/MASTER_PLAN.md), [учебная программа](docs/CURRICULUM.md), [сценарии](docs/SCENARIOS.md), [модель безопасности](docs/SECURITY.md), [эксплуатация](docs/OPERATIONS.md).\n\nДиагностика: `bash scripts/doctor.sh`. Резервная копия конфигурации и приложения: `bash scripts/backup.sh` (архив содержит секретный токен — хранить безопасно).
