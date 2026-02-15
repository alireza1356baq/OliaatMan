
import os, json
from datetime import datetime
from kivy.app import App
from kivy.lang import Builder
from kivy.core.text import LabelBase


font_file = "Vazir.ttf"   
tasks_file = "tasks.json" 


if os.path.exists(font_file):
    try:
        LabelBase.register(name="FarsiFont", fn_regular=font_file)
    except:
        pass


if not os.path.exists(tasks_file):
    with open(tasks_file, "w", encoding="utf-8") as f:
        f.write("[]")
try:
    with open(tasks_file, "r", encoding="utf-8") as f:
        tasks = json.load(f)
except:
    tasks = []

 
KV = """
BoxLayout:
    orientation: "vertical"
    padding: 10
    spacing: 8

    BoxLayout:
        size_hint_y: None
        height: "46dp"
        spacing: 8

        TextInput:
            id: onvan_in
            hint_text: "عنوان تکلیف"
            multiline: False
            font_name: "FarsiFont" if app.font_ok else None

        TextInput:
            id: tarikh_in
            hint_text: "تاریخ تحویل (YYYY-MM-DD)"
            multiline: False
            size_hint_x: 0.35
            font_name: "FarsiFont" if app.font_ok else None

        Spinner:
            id: sakhti_sp
            text: "1"
            values: ["1","2","3","4","5"]
            size_hint_x: 0.12
            font_name: "FarsiFont" if app.font_ok else None

        Spinner:
            id: ahamiyat_sp
            text: "1"
            values: ["1","2","3"]
            size_hint_x: 0.12
            font_name: "FarsiFont" if app.font_ok else None

        Button:
            text: "افزودن"
            size_hint_x: 0.15
            on_release: app.root_add_trigger()
            font_name: "FarsiFont" if app.font_ok else None

    BoxLayout:
        size_hint_y: None
        height: "32dp"
        spacing: 8
        Label:
            id: info_lbl
            text: "مدیریت تکالیف — نسخهٔ نهایی"
            font_name: "FarsiFont" if app.font_ok else None

    ScrollView:
        do_scroll_x: False
        do_scroll_y: True

        GridLayout:
            id: tasks_container
            cols: 1
            spacing: 6
            padding: 4
            size_hint_y: None
            height: self.minimum_height
"""

class FinalMinimalApp(App):
    def build(self):
        self.font_ok = os.path.exists(font_file)
        root = Builder.load_string(KV)

       
        def _save_local():
            with open(tasks_file, "w", encoding="utf-8") as ff:
                json.dump(tasks, ff, ensure_ascii=False, indent=2)

        
        def _refresh():
            cont = root.ids.tasks_container
            cont.clear_widgets()
            from kivy.uix.boxlayout import BoxLayout as _Box
            from kivy.uix.button import Button as _Btn
            from kivy.uix.label import Label as _Lbl

            
            for t in tasks:
                try:
                    d = datetime.strptime(t.get("due",""), "%Y-%m-%d")
                    days = (d - datetime.today()).days
                    urgency = 10 if days <= 0 else 1.0 / max(1, days)
                except:
                    urgency = 0
                t["priority"] = round((5 * urgency) + (3 * t.get("sakhti",1)) + (4 * t.get("ahamiyat",1)), 2)
            tasks.sort(key=lambda x: x.get("priority",0), reverse=True)

            for i in range(len(tasks)):
                t = tasks[i]
                row = _Box(size_hint_y=None, height="44dp", spacing=6)
                status = "انجام شده" if t.get("done") else "انجام نشده"
                txt = f"{i+1}. {t.get('title','')} | تحویل: {t.get('due','')} | وضعیت: {status} | اولویت: {t.get('priority')}"
                lbl = _Lbl(text=txt, halign="left", valign="middle",
                           font_name="FarsiFont" if self.font_ok else None)
                lbl.text_size = (lbl.width, None)
                btn_done = _Btn(text="انجام شد", size_hint_x=None, width=90,
                                font_name="FarsiFont" if self.font_ok else None)
                btn_del = _Btn(text="حذف", size_hint_x=None, width=70,
                               font_name="FarsiFont" if self.font_ok else None)

                # عملکردها با lambda (بدون def اضافی)
                btn_done.bind(on_release=lambda inst, idx=i: (tasks.__setitem__(idx, dict(tasks[idx], done=True)),
                                                              _save_local(), _refresh()))
                btn_del.bind(on_release=lambda inst, idx=i: (tasks.pop(idx),
                                                             _save_local(), _refresh()))

                row.add_widget(lbl)
                row.add_widget(btn_done)
                row.add_widget(btn_del)
                cont.add_widget(row)

        
        def _do_add():
            onvan = root.ids.onvan_in.text.strip()
            tarikh = root.ids.tarikh_in.text.strip()
            sakhti_text = root.ids.sakhti_sp.text
            ahamiyat_text = root.ids.ahamiyat_sp.text
            sakhti = int(sakhti_text) if sakhti_text.isdigit() else 1
            ahamiyat = int(ahamiyat_text) if ahamiyat_text.isdigit() else 1

            if onvan == "" or tarikh == "":
                root.ids.info_lbl.text = "عنوان و تاریخ را وارد کنید"
                return
            try:
                datetime.strptime(tarikh, "%Y-%m-%d")
            except:
                root.ids.info_lbl.text = "فرمت تاریخ صحیح نیست (YYYY-MM-DD)"
                return
            tasks.append({"title": onvan, "due": tarikh, "done": False, "sakhti": sakhti, "ahamiyat": ahamiyat})
            _save_local()
            root.ids.onvan_in.text = ""
            root.ids.tarikh_in.text = ""
            root.ids.info_lbl.text = "تکلیف اضافه شد."
            _refresh()

        self.root_add_trigger = _do_add
        _refresh()
        return root

if __name__ == "__main__":
    App().run()
