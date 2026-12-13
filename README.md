# FilePilot

Настольная утилита для пакетного переименования файлов с предпросмотром, фильтрацией по расширению и CSV-журналом операций. Демонстрационный проект для портфолио автоматизации, не оплаченный клиентский заказ.

## Возможности
- Выбор папки, префикса, начального номера и расширения.
- Предпросмотр нового имени каждого файла до изменения.
- Проверка конфликтов имён и подтверждение операции.
- CSV-журнал соответствий старых и новых имён.

## Запуск
Python 3.10+ и Tkinter; сторонние Python-библиотеки не нужны. В Linux Tkinter может требовать установки пакета python3-tk.

```bash
python app.py
```

Сначала попробуйте на копии файлов. Приложение использует жёсткие ссылки при переименовании; необходима поддержка файловой системой. Автоматическая отмена через интерфейс не предусмотрена. Один журнал на папку. Работа на Windows пока не проверена.

## Проверка
```bash
python -m unittest -v
```

В `demo/rename_log.csv` — пример журнала обработки 12 искусственных файлов. Тесты проверяют сохранение содержимого, фильтрацию, конфликты имён, недопустимый префикс и защиту существующего журнала. Локально пройдены 4 теста.

---

## English

FilePilot is a desktop utility for batch file renaming with a preview, extension filtering and a CSV operation log. It is a portfolio demonstration, not a paid client project.

### Features
- Select a folder, prefix, starting number and extension.
- Preview proposed names before applying changes.
- Detect naming conflicts and confirm operations.
- Export a CSV log mapping original names to new names.

### Run
Requires Python 3.10+ and Tkinter. No third-party Python packages are needed. On Linux, install `python3-tk` if necessary.

```bash
python app.py
```

Try it on copies first. The utility uses hard links and requires filesystem support. The GUI has no automatic undo; one log per folder is supported. Windows execution has not yet been verified.

### Test
```bash
python -m unittest -v
```

`demo/rename_log.csv` contains an example generated from 12 synthetic files. Four local tests passed.
