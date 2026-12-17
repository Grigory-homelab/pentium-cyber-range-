# Эксплуатация

Статус: `sudo systemctl status pentium-cyber-range`
Логи: `sudo journalctl -u pentium-cyber-range -f`
Проверка: `curl http://127.0.0.1:8765/health`

Панель: `ssh -L 8765:127.0.0.1:8765 USER@SERVER_IP`, затем http://127.0.0.1:8765.
DVWA: `ssh -L 8081:127.0.0.1:8081 USER@SERVER_IP`, затем http://127.0.0.1:8081.
Juice Shop: `ssh -L 8082:127.0.0.1:8082 USER@SERVER_IP`, затем http://127.0.0.1:8082.
Обновление: в каталоге клона `git pull && sudo bash install.sh`.
Удаление: `sudo bash uninstall.sh` (Docker и образы сохраняются).
