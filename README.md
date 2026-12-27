# FilePilot · пакетное переименование файлов

Показывает, какое имя получит каждый файл. До переименования программа повторно проверяет конфликты и сохраняет пары старых и новых имён в CSV. При сбое пытается вернуть исходные имена.

**[Скачать FilePilot.exe для Windows x64](https://github.com/FDGOD1337/filepilot/releases/latest/download/FilePilot.exe)** · [Релиз и SHA-256](https://github.com/FDGOD1337/filepilot/releases/latest) · [![Tests](https://github.com/FDGOD1337/filepilot/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/FDGOD1337/filepilot/actions/workflows/tests.yml)

[Пример CSV](demo/rename_log.csv) · [Алгоритм](app.py) · [Интерфейс](desktop.py) · [Тесты](test_app.py)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/dark.png">
  <img src="docs/light.png" alt="План переименования файлов с префиксом и начальным номером" width="850">
</picture>

## Первые шаги

Для знакомства нажмите **«Проверить на примере»** и выберите папку. Программа создаст отдельную папку с демонстрационными данными и покажет результат до записи.

Перетащите папку в окно, настройте префикс, начальный номер и расширение. Сверьте старые и новые имена. Нажмите «Переименовать» и подтвердите операцию. Для первой проверки используйте копии файлов в отдельной локальной папке NTFS.

<details>
<summary>Настройки, темы и горячие клавиши</summary>

[Светлая тема](docs/light.png) · [Тёмная тема](docs/dark.png) · [Библиотеки Qt](QT-NOTICES.txt)

**Масштаб интерфейса** можно выбрать на верхней панели или в разделе «Основные». Доступны девять значений от 75 до 200%. Программа запоминает выбор отдельно от системного масштаба Windows. На небольшом экране появляется прокрутка.

В главном окне удерживайте `Ctrl` и прокрутите колесо мыши либо нажмите `Ctrl` и клавишу плюса или минуса. Сочетание `Ctrl+0` возвращает 100% без сброса других настроек.

Откройте [настройки](docs/settings.png) кнопкой с шестерёнкой или сочетанием `Ctrl+,`. Клавиша `F1` открывает встроенную справку, `F5` обновляет предпросмотр.

Выберите системную, светлую или тёмную тему. Можно отключить запоминание размера и положения окна и изменить высоту строк в таблице. Параметры сохраняются локально. Сброс нужно подтвердить кнопкой «Сохранить». Рабочие данные при этом сохраняются.

В разделе «Имена файлов» задайте префикс, начальный номер и расширение. Перед переименованием программа всегда запрашивает подтверждение.

Нажмите `Ctrl+O` для выбора исходных данных или `Ctrl+Shift+O`, чтобы открыть результат. В настройках можно отключить автоматический предпросмотр, включить звуковой сигнал и открытие папки после обработки. Запоминание последних папок изначально выключено. При отключении сохранённые пути удаляются.

</details>

## Порядок нумерации

Файлы сортируются по имени без учёта регистра. Числа в имени сравниваются как текст, поэтому `10.jpg` идёт перед `2.jpg`. Порядок выделения в проводнике на результат не влияет. Сверьте нумерацию в окне до подтверждения.

| Было | Будет |
| --- | --- |
| camera-01.png | product_0101.png |
| camera-02.png | product_0102.png |
| camera-03.png | product_0103.png |

Пример для префикса `product_`, номера 101 и расширения `.png`. Если имя уже занято, операция остановится до переименования.

## Возможности

- Явный выбор папки, префикса, начального номера и расширения.
- Предпросмотр, повторная проверка перед применением, проверка конфликтов без учёта регистра.
- Отдельный CSV-журнал каждого запуска, исключённый из дальнейшей обработки.
- При ошибке — попытка отката без перезаписи чужих файлов. При неполном откате проверьте содержимое папки и журнал.

## Перед переименованием

Выберите папку, настройте правило, проверьте предпросмотр и нажмите «Переименовать». Сначала работайте на копиях. Журнал `.filepilot-*.csv` записывается до переименования и содержит план операции. После прерванного запуска проверьте фактические имена файлов. Поддержка жёстких ссылок файловой системой обязательна (например, NTFS). Сетевые папки и параллельное изменение файлов другими программами не поддерживаются. Автоматическое восстановление после выключения питания и отмена завершённого запуска через GUI отсутствуют.

## Проверка

```bash
python -m unittest -v
```

[Тест нумерации](test_app.py) создаёт 500 файлов в обратном порядке и дважды меняет имена. После каждого прохода он сверяет предпросмотр, CSV и содержимое всех файлов. Другие тесты имитируют сбой и конфликт при откате. В `demo/rename_log.csv` показан пример с вымышленными именами.

## Запуск окна из исходников

Для запуска окна из исходников на Python 3.12 выполните команды в папке проекта.

```powershell
python -m pip install -r requirements-desktop.txt
python desktop.py
```

<details>
<summary>Сборка из исходников и проверка версии</summary>

В виртуальном окружении Windows с Python 3.12 выполните команды из корня проекта.

```powershell
python -m pip install "pyinstaller>=6.16,<7" -r requirements-desktop.txt
python -m unittest -v
python windows_version.py
python -m PyInstaller --clean --noconfirm --onefile --windowed --noupx --add-data "VERSION:." --add-data "QT-NOTICES.txt:." --icon assets/app.ico --add-data "assets/app.ico:assets" --version-file build/version.txt --name FilePilot desktop.py
Start-Process -Wait -PassThru .\dist\FilePilot.exe -ArgumentList '--self-test'
```

Собранный файл находится в папке dist. Успешная самопроверка возвращает код 0. При изменении VERSION в main [GitHub Actions](.github/workflows/windows.yml) собирает и проверяет EXE перед публикацией. Для сверки с SHA256SUMS.txt выполните в папке загрузки `Get-FileHash .\FilePilot.exe -Algorithm SHA256`.

Начиная с версии 1.1.0 можно проверить, что загруженный EXE собран в этом репозитории. Выполните в папке загрузки команду [GitHub CLI](https://cli.github.com/).

```powershell
gh attestation verify .\FilePilot.exe --repo FDGOD1337/filepilot --signer-workflow FDGOD1337/filepilot/.github/workflows/windows.yml
```

Имя автора и номер версии видны в свойствах файла. У сборки нет сертификата Windows Authenticode.

</details>

<details>
<summary>English</summary>

FilePilot is a batch file renaming desktop utility with preview, extension filtering and a CSV operation log. The example journal uses synthetic file names.

Use Python 3.12 and PySide6.

```bash
python -m pip install -r requirements-desktop.txt
python desktop.py
python -m unittest -v
```

Select a folder, configure the rule, preview and confirm. Each run creates a separate journal before renaming. The application rejects name collisions and attempts rollback on failure without overwriting an unrelated file. A journal left by an interrupted run describes the plan, not confirmed completion. Hard-link support is required (e.g. NTFS). Use copies first. Concurrent external changes, network filesystems, crash recovery and undo of a completed run are not supported.

The Windows and Linux batch test compares the preview, CSV and file contents after each of two passes over 500 files. Names are sorted as text, so `10.jpg` comes before `2.jpg`.

</details>
