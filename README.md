# FilePilot · пакетное переименование файлов

**[Скачать FilePilot.exe для Windows x64](https://github.com/FDGOD1337/filepilot/releases/latest/download/FilePilot.exe)** · [Релиз и SHA-256](https://github.com/FDGOD1337/filepilot/releases/latest)

Перетащите папку в окно, настройте префикс, начальный номер и расширение. Сверьте старые и новые имена. Нажмите «Переименовать» и подтвердите операцию. Для первой проверки используйте копии файлов в отдельной локальной папке NTFS.

Для пробного запуска нажмите **«Проверить на примере»** и выберите папку. Программа создаст внутри неё отдельную папку с тестовыми файлами. Сначала откроется предпросмотр. Для записи результата нажмите основную кнопку слева.

![Светлая тема](docs/light.png)

[Тёмная тема](docs/dark.png) · [Интерфейс на PySide6](desktop.py) · [Библиотеки Qt](QT-NOTICES.txt)

## Настройки и справка

**Масштаб интерфейса** можно выбрать на верхней панели или в разделе «Основные». Доступны девять значений от 75 до 200%. Программа запоминает выбор отдельно от системного масштаба Windows. На небольшом экране появляется прокрутка.

В главном окне удерживайте `Ctrl` и прокрутите колесо мыши либо нажмите `Ctrl` и клавишу плюса или минуса. Сочетание `Ctrl+0` возвращает 100% без сброса других настроек.

Откройте [настройки](docs/settings.png) кнопкой с шестерёнкой или сочетанием `Ctrl+,`. Клавиша `F1` открывает встроенную справку, `F5` обновляет предпросмотр.

Выберите системную, светлую или тёмную тему. Можно отключить запоминание размера и положения окна и изменить высоту строк в таблице. Параметры сохраняются локально. Сброс нужно подтвердить кнопкой «Сохранить». Рабочие данные при этом сохраняются.

В разделе «Имена файлов» задайте префикс, начальный номер и расширение. Перед переименованием программа всегда запрашивает подтверждение.

Нажмите `Ctrl+O` для выбора исходных данных или `Ctrl+Shift+O`, чтобы открыть результат. В настройках можно отключить автоматический предпросмотр, включить звуковой сигнал и открытие папки после обработки. Запоминание последних папок изначально выключено. При отключении сохранённые пути удаляются.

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

Показывает старые и новые имена до подтверждения, повторно проверяет конфликты и записывает план операции в CSV. Работает локально через окно Qt.

| Было | Будет |
| --- | --- |
| camera-01.png | product_0101.png |
| camera-02.png | product_0102.png |
| camera-03.png | product_0103.png |

Пример для префикса `product_`, номера 101 и расширения `.png`. Если имя уже занято, операция остановится до переименования.

[Пример журнала](demo/rename_log.csv) · [Алгоритм и интерфейс](app.py) · [Тесты отката](test_app.py)

## Возможности

- Явный выбор папки, префикса, начального номера и расширения.
- Предпросмотр, повторная проверка перед применением, проверка конфликтов без учёта регистра.
- Отдельный CSV-журнал каждого запуска, исключённый из дальнейшей обработки.
- При ошибке — попытка отката без перезаписи чужих файлов; при неполном откате обе копии сохраняются, журнал остаётся.

## Запуск

Python 3.12 и PySide6.

```bash
python -m pip install -r requirements-desktop.txt
python desktop.py
python -m unittest -v
```

Выберите папку, настройте правило, проверьте предпросмотр и нажмите «Переименовать». Сначала работайте на копиях. Журнал `.filepilot-*.csv` записывается до переименования и содержит план операции; после прерванного запуска он не доказывает, что все операции выполнены. Поддержка жёстких ссылок файловой системой обязательна (например, NTFS). Сетевые папки и параллельное изменение файлов другими программами не поддерживаются. Автоматическое восстановление после выключения питания и отмена завершённого запуска через GUI отсутствуют.

## Проверка

9 локальных тестов, два последовательных переименования 500 файлов с проверкой содержимого, проверка предпросмотра в Linux. GitHub Actions запускает тесты на Windows и Linux. Тесты проверяют также пустую папку выбора, повторный запуск, сбой в середине операции и конфликт при откате. GUI на Windows вручную не проверен. `demo/rename_log.csv` — искусственный пример журнала.

---

## English

FilePilot is a batch file renaming desktop utility with preview, extension filtering and a CSV operation log. The example journal uses synthetic file names.

Use Python 3.12 and PySide6.

```bash
python -m pip install -r requirements-desktop.txt
python desktop.py
python -m unittest -v
```

Select a folder, configure the rule, preview and confirm. Each run creates a separate journal before renaming; the application rejects name collisions and attempts rollback on failure without overwriting an unrelated file. A journal left by an interrupted run describes the plan, not confirmed completion. Hard-link support is required (e.g. NTFS). Use copies first. Concurrent external changes, network filesystems, crash recovery and undo of a completed run are not supported.

Nine local tests passed; two sequential batches of 500 files preserved their content. The GUI started on Linux. Windows GUI operation has not been manually verified. CI is configured for Windows and Linux.
