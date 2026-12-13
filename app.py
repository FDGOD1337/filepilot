import csv,re,os
from pathlib import Path

def plan(folder,prefix,start=1,ext=''):
    folder=Path(folder)
    if not re.fullmatch(r'[\w-]+',prefix) or start<0: raise ValueError('Проверьте префикс и номер')
    files=sorted(p for p in folder.iterdir() if p.is_file() and not p.is_symlink() and (not ext or p.suffix.lower()==ext.lower()) and p.name!='rename_log.csv')
    pairs=[(p,folder/f'{prefix}{i:04d}{p.suffix.lower()}') for i,p in enumerate(files,start)]
    pairs=[(a,b) for a,b in pairs if a!=b]
    if len({b.name.casefold() for a,b in pairs})!=len(pairs) or any(b.exists() or any(q.name.casefold()==b.name.casefold() for q in folder.iterdir()) for a,b in pairs): raise FileExistsError('Конфликт имён')
    return pairs

def apply(pairs,log):
    log=Path(log)
    if log.exists(): raise FileExistsError('Журнал уже существует')
    if any(not a.is_file() or a.is_symlink() or b.exists() for a,b in pairs): raise ValueError('Список файлов изменился')
    done=[]
    try:
        for a,b in pairs:
            # hard-link creation refuses existing destination atomically; same directory only
            os.link(a,b); done.append((a,b)); a.unlink()
        with log.open('x',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f);w.writerow(['old','new']);w.writerows((a.name,b.name) for a,b in pairs)
    except Exception:
        for a,b in reversed(done):
            if not a.exists(): os.link(b,a)
            b.unlink()
        raise
    return len(done)

def gui():
    import tkinter as tk
    from tkinter import ttk,filedialog,messagebox
    root=tk.Tk();root.title('FilePilot | Безопасное переименование');root.geometry('750x540')
    folder=tk.StringVar();prefix=tk.StringVar(value='photo_');start=tk.StringVar(value='1');ext=tk.StringVar(value='.jpg'); cached=[]
    frame=ttk.Frame(root,padding=18);frame.pack(fill='both',expand=True)
    for i,(label,var) in enumerate([('Папка',folder),('Префикс',prefix),('Стартовый номер',start),('Расширение (или пусто)',ext)]):
        ttk.Label(frame,text=label).grid(row=i,column=0,sticky='w',pady=4);ttk.Entry(frame,textvariable=var,width=50).grid(row=i,column=1,sticky='ew')
    ttk.Button(frame,text='Выбрать',command=lambda:folder.set(filedialog.askdirectory())).grid(row=0,column=2)
    tree=ttk.Treeview(frame,columns=('old','new'),show='headings');tree.heading('old',text='Было');tree.heading('new',text='Будет');tree.grid(row=5,column=0,columnspan=3,sticky='nsew',pady=12);frame.rowconfigure(5,weight=1);frame.columnconfigure(1,weight=1)
    def preview():
        try:
            cached.clear();tree.delete(*tree.get_children());cached.extend(plan(folder.get(),prefix.get(),int(start.get()),ext.get()));
            for a,b in cached: tree.insert('', 'end',values=(a.name,b.name))
        except Exception as e: messagebox.showerror('Ошибка',str(e))
    def run():
        try:
            if not cached or cached!=plan(folder.get(),prefix.get(),int(start.get()),ext.get()): raise ValueError('Сначала обновите предпросмотр')
            if messagebox.askyesno('Подтверждение',f'Переименовать {len(cached)} файлов?'):
                n=apply(cached,Path(folder.get())/'rename_log.csv');cached.clear();tree.delete(*tree.get_children());messagebox.showinfo('Готово',f'Файлов: {n}')
        except Exception as e: messagebox.showerror('Ошибка',str(e))
    ttk.Button(frame,text='Предпросмотр',command=preview).grid(row=6,column=0);ttk.Button(frame,text='Применить',command=run).grid(row=6,column=1,sticky='e');root.mainloop()
if __name__=='__main__': gui()
