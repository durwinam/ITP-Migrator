# ITP-Migrator / ITP-Migrator

Версия: `v1.5.7`

Самостоятельный инструмент миграции и восстановления для PasarGuardPro. Проект основан на **[PGClockMG](https://github.com/Mrclocks/PGClockMG)** от **Mrclocks (Hamidreza Taghizadeh)**. Авторство исходных компонентов сохраняется; специальные изменения и интеграция ITP-Migrator сопровождаются именем **Durwinam**. Условия лицензии см. в `LICENSE`.

## Быстрая установка

```bash
sudo bash -c "$(curl -fsSL 'https://raw.githubusercontent.com/durwinam/ITP-Migrator/main/install.sh?v='$(date +%s))"
```

Команда скачивает `install.sh`, после чего сам скрипт загружает полный архив ветки `main` и запускает установщик из каталога проекта. Полный исходный код релиза должен находиться в ветке `main`.

## Установка из распакованного релиза

```bash
sudo bash install.sh
```

Обновление: `sudo bash install.sh update`  
Удаление только Bridge: `sudo bash install.sh uninstall`

## Возможности

- Миграция резервных копий оригинального PasarGuard в PasarGuardPro.
- Поддерживаемые источники: Marzban, Sanaei / 3x-ui и Hiddify.
- Restore Center принимает только резервные копии, определённые как PasarGuardPro.
- Перед изменением назначения требуется успешно создать и проверить safety backup.
- При ошибке выполняется попытка автоматического отката из проверенной резервной копии.
- Сервис Bridge независим от Panel и Node.

## Сервис и пути

- Приложение: `/opt/pgp-bridge`
- Данные: `/var/lib/pgp-bridge`
- Сервис: `pgp-bridge`
- Источник: `/opt/pasarguard`
- Назначение: `/opt/pasarguardpro`

После установки будет показан URL вида `http://PUBLIC-IP:PORT/SECRET-TOKEN/`. Откройте TCP-порт в firewall VPS. Секретный путь URL храните в тайне. По умолчанию используется HTTP; для публичного доступа рекомендуется HTTPS или защищённый туннель.

## Ссылки

- Репозиторий: https://github.com/durwinam/ITP-Migrator
- Telegram: https://t.me/idontproject
- Исходный проект: https://github.com/Mrclocks/PGClockMG

**Copyright (c) 2026 Mrclocks — Original PGClockMG components**  
**Copyright (c) 2026 Durwinam — ITP-Migrator-specific modifications**
