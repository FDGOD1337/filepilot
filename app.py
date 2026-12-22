import csv
import os
import re
from pathlib import Path
from uuid import uuid4


LOG_PREFIX = '.filepilot-'


def plan(folder, prefix, start=1, ext=''):
    if not str(folder).strip():
        raise ValueError('Выберите папку')
    folder = Path(folder).resolve(strict=True)
    if not folder.is_dir():
        raise ValueError('Нужна папка')
    if not re.fullmatch(r'[\w-]+', prefix) or start < 0:
        raise ValueError('Проверьте префикс и номер')
    entries = list(folder.iterdir())
    files = sorted((p for p in entries if p.is_file() and not p.is_symlink()
                    and not p.name.startswith(LOG_PREFIX)
                    and p.name != 'rename_log.csv'
                    and (not ext or p.suffix.lower() == ext.lower())),
                   key=lambda p: (p.name.casefold(), p.name))
    pairs = [(p, folder / f'{prefix}{i:04d}{p.suffix.lower()}')
             for i, p in enumerate(files, start)]
    pairs = [(a, b) for a, b in pairs if a.name != b.name]
    occupied = {p.name.casefold() for p in entries}
    targets = [b.name.casefold() for a, b in pairs]
    if len(set(targets)) != len(targets) or occupied.intersection(targets):
        raise FileExistsError('Конфликт имён')
    return pairs


def new_log(folder):
    return Path(folder) / f'{LOG_PREFIX}{uuid4().hex}.csv'


def apply(pairs, log):
    pairs = list(pairs)
    if not pairs:
        return 0
    log = Path(log)
    folder = pairs[0][0].parent
    if log.parent.resolve() != folder.resolve():
        raise ValueError('Журнал должен находиться в исходной папке')
    sources = [a.name.casefold() for a, b in pairs]
    targets = [b.name.casefold() for a, b in pairs]
    occupied = {p.name.casefold() for p in folder.iterdir()}
    if (len(set(sources)) != len(sources) or len(set(targets)) != len(targets)
            or occupied.intersection(targets) or log.name.casefold() in occupied
            or log.name.casefold() in targets):
        raise FileExistsError('Конфликт имён или журнала')
    if any(a.parent != folder or b.parent != folder or not a.is_file()
           or a.is_symlink() for a, b in pairs):
        raise ValueError('Список файлов изменился')
    # Persist the plan before changing files; never overwrite an existing journal.
    with log.open('x', encoding='utf-8-sig', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['old', 'new'])
        writer.writerows((a.name, b.name) for a, b in pairs)
        stream.flush()
        os.fsync(stream.fileno())
    done = []
    try:
        for a, b in pairs:
            os.link(a, b)  # Atomic no-overwrite operation on supporting filesystems.
            done.append((a, b, b.stat()))
            a.unlink()
    except Exception as error:
        failures = []
        for a, b, identity in reversed(done):
            try:
                if not os.path.samestat(b.stat(), identity):
                    raise RuntimeError('Выходной файл изменён другой программой')
                if not os.path.lexists(a):
                    os.link(b, a)
                if a.is_symlink() or not os.path.samefile(a, b):
                    raise RuntimeError('Исходное имя уже занято; сохранены обе копии')
                b.unlink()
            except Exception as rollback_error:
                failures.append(f'{a.name}: {rollback_error}')
        if failures:
            raise RuntimeError(f'Неполный откат; журнал: {log}. ' + '; '.join(failures)) from error
        log.unlink()
        raise
    return len(done)


def gui():
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox
    root = tk.Tk()
    if os.name == "nt":
        root.iconbitmap(default=str(Path(__file__).resolve().parent / "assets" / "app.ico"))
    root.title('FilePilot | Безопасное переименование')
    root.geometry('750x540')
    folder = tk.StringVar()
    prefix = tk.StringVar(value='photo_')
    start = tk.StringVar(value='1')
    ext = tk.StringVar(value='.jpg')
    cached = []
    frame = ttk.Frame(root, padding=18)
    frame.pack(fill='both', expand=True)
    for i, (label, var) in enumerate([('Папка', folder), ('Префикс', prefix),
                                      ('Стартовый номер', start), ('Расширение (или пусто)', ext)]):
        ttk.Label(frame, text=label).grid(row=i, column=0, sticky='w', pady=4)
        ttk.Entry(frame, textvariable=var, width=50).grid(row=i, column=1, sticky='ew')
    def choose():
        selected = filedialog.askdirectory()
        if selected:
            folder.set(selected)
    ttk.Button(frame, text='Выбрать', command=choose).grid(row=0, column=2)
    tree = ttk.Treeview(frame, columns=('old', 'new'), show='headings')
    tree.heading('old', text='Было')
    tree.heading('new', text='Будет')
    tree.grid(row=5, column=0, columnspan=3, sticky='nsew', pady=12)
    frame.rowconfigure(5, weight=1)
    frame.columnconfigure(1, weight=1)
    def preview():
        cached.clear()
        tree.delete(*tree.get_children())
        try:
            cached.extend(plan(folder.get(), prefix.get(), int(start.get()), ext.get()))
            for a, b in cached:
                tree.insert('', 'end', values=(a.name, b.name))
            if not cached:
                messagebox.showinfo('Предпросмотр', 'Нет файлов для переименования')
        except Exception as e:
            messagebox.showerror('Ошибка', str(e))
    def run():
        try:
            if not cached or cached != plan(folder.get(), prefix.get(), int(start.get()), ext.get()):
                raise ValueError('Сначала обновите предпросмотр')
            if messagebox.askyesno('Подтверждение', f'Переименовать {len(cached)} файлов?'):
                log = new_log(cached[0][0].parent)
                n = apply(cached, log)
                cached.clear()
                tree.delete(*tree.get_children())
                messagebox.showinfo('Готово', f'Файлов: {n}\nЖурнал: {log.name}')
        except Exception as e:
            messagebox.showerror('Ошибка', str(e))
    ttk.Button(frame, text='Предпросмотр', command=preview).grid(row=6, column=0)
    ttk.Button(frame, text='Применить', command=run).grid(row=6, column=1, sticky='e')
    root.mainloop()


if __name__ == '__main__':
    gui()
