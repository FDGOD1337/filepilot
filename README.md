# FilePilot

Настольная утилита для пакетного переименования файлов с предпросмотром, фильтрацией по расширению и CSV-журналом операций. Демонстрационный проект для портфолио, не оплаченный клиентский заказ.

## Возможности

- Явный выбор папки, префикса, начального номера и расширения.
- Предпросмотр, повторная проверка перед применением, проверка конфликтов без учёта регистра.
- Отдельный CSV-журнал каждого запуска, исключённый из дальнейшей обработки.
- При ошибке — попытка отката без перезаписи чужих файлов; при неполном откате обе копии сохраняются, журнал остаётся.

## Запуск

Python 3.10+ и Tkinter. В Linux может потребоваться пакет python3-tk.

```bash
python app.py
python -m unittest -v
```

Выберите папку, настройте правило, нажмите «Предпросмотр» и затем «Применить». Сначала работайте на копиях. Журнал `.filepilot-*.csv` записывается до переименования и содержит план операции; после прерванного запуска он не доказывает, что все операции выполнены. Поддержка жёстких ссылок файловой системой обязательна (например, NTFS). Сетевые папки и параллельное изменение файлов другими программами не поддерживаются. Автоматическое восстановление после выключения питания и отмена завершённого запуска через GUI отсутствуют.

## Проверка

9 локальных тестов, два последовательных переименования 500 файлов с проверкой содержимого, запуск GUI в Linux. GitHub Actions настроен для Windows и Linux; предыдущая версия прошла обе проверки. Тесты новой версии проверяют также пустую папку выбора, повторный запуск, сбой в середине операции и конфликт при откате. GUI на Windows вручную не проверен. `demo/rename_log.csv` — искусственный пример журнала.

---

## English

FilePilot is a batch file renaming desktop utility with preview, extension filtering and a CSV operation log. It is a portfolio demonstration, not paid client work.

Requires Python 3.10+ and Tkinter.

```bash
python app.py
python -m unittest -v
```

Select a folder, configure the rule, preview and confirm. Each run creates a separate journal before renaming; the application rejects name collisions and attempts rollback on failure without overwriting an unrelated file. A journal left by an interrupted run describes the plan, not confirmed completion. Hard-link support is required (e.g. NTFS). Use copies first. Concurrent external changes, network filesystems, crash recovery and undo of a completed run are not supported.

Nine local tests passed; two sequential batches of 500 files preserved their content. The GUI started on Linux. Windows GUI operation has not been manually verified. CI is configured for Windows and Linux.
