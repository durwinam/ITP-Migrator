# ITP-Migrator

**Версия:** `v1.5.17`  
Самостоятельная утилита миграции и восстановления для поддерживаемых источников IDONT-PANEL.

<p align="center">
  <a href="README.md">فارسی</a> · <a href="README.en.md">English</a> · <b>Русский</b>
</p>

ITP-Migrator основан на **[PGClockMG](https://github.com/Mrclocks/PGClockMG)** проекта **Mrclocks (Hamidreza Taghizadeh)**. Авторство исходных компонентов сохраняется. Специальная интеграция и изменения ITP-Migrator сопровождаются именем **Durwinam**. Условия лицензии и атрибуции указаны в `LICENSE`.

## Быстрая установка

Выполните на сервере Ubuntu/Debian с правами root:

```bash
sudo bash -c "$(curl -fsSL 'https://raw.githubusercontent.com/durwinam/ITP-Migrator/main/install.sh?v='$(date +%s))"
```

Bootstrap-установщик загружает полный архив исходного кода из `durwinam/ITP-Migrator` (ветка `main`). Имя корневой папки архива определяется автоматически; перед продолжением проверяются `app/main.py`, `requirements.txt` и `install.sh`.

## Установка и обновление

```bash
# Интерактивное меню
sudo bash install.sh

# Установка или обновление
sudo bash install.sh update

# Задать порт (необязательно; иначе выбирается свободный случайный порт)
sudo ITP_MIGRATOR_PORT=7010 bash install.sh update

# Удалить приложение, сохранив постоянные данные
sudo bash install.sh uninstall
```

## Возможности

- Миграция поддерживаемых резервных копий оригинального PasarGuard в целевой IDONT-PANEL.
- Поддерживаемые адаптеры включают Marzban, Sanaei / 3x-ui и Hiddify в пределах реализованных возможностей адаптера.
- Restore Center принимает только архивы, распознанные как резервные копии IDONT-PANEL. Резервные копии оригинального PasarGuard следует обрабатывать через Migration Center.
- Все 25 сочетаний исходной и целевой БД среди поддерживаемых IDONT-PANEL движков: SQLite, MySQL, MariaDB, PostgreSQL и TimescaleDB, включая перенос серверной БД в SQLite.
- Предварительная проверка архива и базы данных.
- Перед изменяющими операциями требуется создать и проверить safety backup целевой системы.
- Операции блокируются при ошибке резервного копирования или нехватке места.
- При сбое выполняется попытка автоматического отката из проверенного safety snapshot.
- Установщик и systemd-служба независимы; службы Panel, Node, базы данных и Faza не удаляются и не перезапускаются.

## Область адаптеров

| Источник | Область переноса |
|---|---|
| Оригинальный PasarGuard | Записи и сопутствующие файлы, доступные в резервном архиве |
| Marzban | Данные, поддерживаемые адаптером, с учётом типа БД и качества архива |
| Sanaei / 3x-ui | Распознаваемые схемы x-ui, совместимость старых ссылок и параметры перенаправления |
| Hiddify | Пользователи и перенаправление старых ссылок; полный перенос inbound, proxy и admin не гарантируется |

Записи и настройки Node могут переноситься, если они присутствуют в резервной копии базы данных. Бинарные файлы и службы удалённых Node автоматически не устанавливаются и не заменяются; Node остаются независимыми.

## Пути и совместимость

Название продукта — **ITP-Migrator**. Следующие старые идентификаторы намеренно сохранены для обновления существующих установок без перемещения данных и переименования systemd-службы. Это не отображаемое название продукта.

| Элемент | Значение по умолчанию |
|---|---|
| Каталог приложения | `/opt/itp-migrator` |
| Постоянные данные | `/var/lib/itp-migrator` |
| Архивы безопасности | `/var/backups/itp-migrator` |
| Источник PasarGuard | `/opt/pasarguard` |
| Назначение IDONT-PANEL | `/opt/idontpanel` |
| Данные IDONT-PANEL | `/var/lib/idontpanel` |
| systemd-служба | `itp-migrator` |
| Веб-порт | Случайный свободный TCP-порт при каждой установке/обновлении, если не задан вручную |

Новые переменные конфигурации используют префикс `ITP_MIGRATOR_`. Старые переменные `ITP_MIGRATOR_` принимаются как резервные значения для совместимости.

## Веб-доступ и безопасность

После установки выводится URL следующего вида:

```text
http://PUBLIC-IP:PORT/SECRET-TOKEN/
```

Служба слушает `0.0.0.0`. Откройте выбранный TCP-порт в firewall сервера и в firewall/security group провайдера VPS. Если автоматическое определение публичного IP недоступно, задайте `ITP_MIGRATOR_PUBLIC_HOST`. Секретный путь URL является ключом доступа — не передавайте его другим лицам. По умолчанию используется HTTP; для публичного доступа настройте HTTPS или защищённый туннель.

## Полезные команды

```bash
systemctl status itp-migrator
journalctl -u itp-migrator -f
sudo cat /var/lib/itp-migrator/.access_token
sudo bash install.sh update
```

## Ссылки

- Репозиторий: https://github.com/durwinam/ITP-Migrator
- Установщик: https://raw.githubusercontent.com/durwinam/ITP-Migrator/main/install.sh
- Telegram: https://t.me/idontproject
- Исходный проект: https://github.com/Mrclocks/PGClockMG

## Авторство и лицензия

**Copyright (c) 2026 Mrclocks — Original PGClockMG components**  
**Copyright (c) 2026 Durwinam — ITP-Migrator-specific modifications**

Условия исходной лицензии продолжают действовать для заимствованных компонентов. См. `LICENSE`; распространение производных компонентов допускается только при наличии необходимых письменных разрешений.
