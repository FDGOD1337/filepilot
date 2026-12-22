"""Review a batch and recheck the complete plan before renaming any file."""

from app import apply, new_log, plan
from ui import Grid, launch, label
from workspace_ui import Workspace, exercise


class Window(Workspace):
    preset_title, preset_icon = "Имена файлов", "swap"
    preset_items = [
        ("prefix", "Префикс", "photo_"),
        ("start", "Начальный номер", "1"),
        ("ext", "Расширение", ".jpg"),
    ]
    preset_hint = "Оставьте расширение пустым для всех файлов. Эти значения подставляются при запуске. Подтверждение перед переименованием всегда включено."
    instructions = [
        "Выберите папку. Для первого запуска используйте копии файлов.",
        "Настройте префикс, нумерацию и расширение. Пустое расширение означает все файлы.",
        "Проверьте колонку «Будет» и подтвердите операцию. В папке останется журнал CSV.",
    ]

    def validate_presets(self, values):
        import re

        if not re.fullmatch(r"[\w-]+", values["prefix"]):
            raise ValueError("Для префикса используйте буквы, цифры, дефис и подчёркивание.")
        if not re.fullmatch(r"[0-9]{1,10}", values["start"]):
            raise ValueError("Введите начальный номер из 1–10 цифр.")
        if values["ext"] and not re.fullmatch(r"\.[\w-]+", values["ext"]):
            raise ValueError(
                "Введите расширение с точкой, например .jpg, или оставьте поле пустым."
            )

    name, title = "FilePilot", "Переименование файлов"
    accents = (
        "#A74B09",
        "#8D3905",
        "#FFF1DE",
        "#FFFFFF",
        "#FFB258",
        "#FFCA90",
        "#473220",
        "#2F1905",
    )
    fields = [
        ("folder", "Исходная папка", "dir", "Выбрать папку", "folder"),
        ("prefix", "Префикс", "text", "photo_", ""),
        ("start", "Начальный номер", "text", "1", ""),
        ("ext", "Расширение или пустое поле", "text", ".jpg", ""),
    ]
    form_title, preview_title = "Правило", "Новые имена"
    help_text = "Перетащите папку в поле ниже. Для первой проверки используйте копии."
    empty_title = "Посмотрите план переименования"
    empty_text = "Здесь появятся старые и новые имена. Программа запросит подтверждение перед изменением файлов."
    action, action_icon, preview_icon = "Переименовать", "swap", "swap"
    confirm = True

    def build_preview(self, layout):
        self.metrics(layout, ["Файлов", "Нумерация с", "Расширение"])
        self.table = Grid()
        layout.addWidget(self.table, 1)
        tip = label("При выполнении план сохраняется в CSV рядом с файлами.", "muted")
        tip.setWordWrap(True)
        layout.addWidget(tip)

    def render(self):
        v = self.values()
        self.set_stats(len(self.preview), str(int(v["start"])).zfill(4), v["ext"] or "Все")
        status = ("Готово", "ok") if self.output else ("В плане", "accent")
        self.table.fill(
            ["Было", "Будет" if not self.output else "Стало", "Статус"],
            [(a.name, b.name, status) for a, b in self.preview],
            [0, 0, 108],
        )

    @staticmethod
    def samples(folder):
        folder = folder / "Документы"
        folder.mkdir()
        for i, kind in enumerate(
            ("Договор", "Квитанция", "Приложение", "Расчёт", "Смета", "Условия"), 1
        ):
            (folder / f"{kind} {i}.txt").write_text(
                "Демонстрационный файл " + str(i), encoding="utf-8"
            )
        return dict(folder=folder, prefix="project_", start="101", ext=".txt")

    @staticmethod
    def execute(v, preview, write, progress):
        if not v["start"].isdecimal() or len(v["start"]) > 10:
            raise ValueError("Начальный номер должен содержать от 1 до 10 цифр.")
        ext = v["ext"]
        if ext and (not ext.startswith(".") or len(ext) < 2):
            raise ValueError(
                "Укажите расширение с точкой, например .jpg, или оставьте поле пустым."
            )
        pairs = plan(v["folder"], v["prefix"], int(v["start"]), ext)
        if not pairs:
            raise ValueError("Нет файлов для переименования. Проверьте расширение и префикс.")
        if not write:
            return pairs, None, "Имена свободны. Для изменения файлов потребуется подтверждение."
        if pairs != preview:
            raise ValueError("Содержимое папки изменилось. Обновите просмотр.")
        log = new_log(v["folder"])
        count = apply(pairs, log)
        return pairs, v["folder"], f"Переименовано файлов — {count}. Журнал — {log.name}"


def verify(win):
    assert len(win.preview) == 6
    assert all(b.exists() and not a.exists() for a, b in win.preview)
    assert len(list(win.output.glob(".filepilot-*.csv"))) == 1


def main():
    launch(Window, lambda app: exercise(app, Window, verify))


if __name__ == "__main__":
    main()
