from tkinter import *
from tkinter import ttk, filedialog, messagebox
import csv
import json
import os
from datetime import datetime

C_BG = "#F8F6F2"        
C_SIDEBAR = "#FFFFFF"        
C_ACCENT = "#EDB247"        
C_ACCENT2 = "#8A692B"        
C_GOLD = "#C8963C"        
C_TEXT = "#1E2A1E"       
C_MUTED = "#676155"      
C_CARD = "#F7F2E9"     
C_BORDER = "#EEE7D8"        
C_RED = "#C0392B"        
C_INPUT = "#FDFDFD"

root = Tk()
root.title("DarinaRIA Pro")
root.geometry("1200x760")
root.configure(bg=C_BG)
root.resizable(True, True)

d1, d2, d3 = 1200, 1000, 1500
d4, d5, d6 = 1900, 1700, 2000
d7, d8, d9 = 1100, 1500, 1700
stan1, stan2, stan3 = 0.2, 0, -0.15
bonus1_val, bonus2_val, bonus3_val = 0.05, 0.25, 0.1

city_data1 = {"Вінниця": d1, 
              "Жмеринка": d2, 
              "Хмільник": d3}

city_data2 = {"Обухів": d4, 
              "Фастів": d5, 
              "Київ": d6}

city_data3 = {"Хмельницький": d7, 
              "Шепетівка": d8, 
              "Ізяслав": d9}

area = IntVar(value=50)
var_country = IntVar(value=d1)
selected_city = StringVar(value="Вінниця")
var_stan = DoubleVar(value=stan1)
var_b1 = DoubleVar()
var_b2 = DoubleVar()
var_b3 = DoubleVar()
rooms = IntVar(value=1)
year = IntVar(value=2010)
client_name = StringVar(value="Гість")
history_data = {}
comparison_list = []          # масив об'єктів для порівняння

def btn(parent, text, cmd, color=C_ACCENT, fg="white", w=None, **kw):
    b = Button(parent, text=text, command=cmd,
               bg=color, fg=fg, relief=FLAT, cursor="hand2",
               font=("Segoe UI", 9, "bold"), padx=8, pady=5,
               activebackground=C_ACCENT2, activeforeground="white", **kw)
    if w:
        b.config(width=w)
    return b

def lbl(parent, text, bold=False, size=9, color=C_TEXT, **kw):
    f = "bold" if bold else "normal"
    return Label(parent, text=text, bg=parent.cget("bg"),
                 fg=color, font=("Segoe UI", size, f), **kw)

def separator(parent, color=C_BORDER):
    f = Frame(parent, bg=color, height=1)
    f.pack(fill=X, pady=4)
    return f


def update_text(content):
    text_output.config(state=NORMAL)
    text_output.delete(1.0, END)
    text_output.insert(END, content)
    text_output.config(state=DISABLED)

def get_base_info():
    res = f"ЗВІТ ДЛЯ: {client_name.get()}\n"
    res += f"{'─'*42}\n"
    res += f"Локація: {selected_city.get()} (Базова ціна: {var_country.get()} $/м²)\n"
    res += f"Параметри: {area.get()} м²  |  Кімнат: {rooms.get()}  |  Рік: {year.get()}\n"
    stan = var_stan.get()
    if stan == stan1:   
        res += "Стан: Новобудова (+20%)\n"
    elif stan == stan2: 
        res += "Стан: Вторинне житло\n"
    else:               
        res += "Стан: Вторинне (потрібен ремонт) (−15%)\n"
    if var_b1.get(): 
        res += "+ Балкон\n"
    if var_b2.get(): 
        res += "+ Центр міста\n"
    if var_b3.get(): 
        res += "+ Поруч парк\n"
    return res

def get_final_price():
    try:
        idx = listbox_heat.curselection()[0]
        heat = listbox_heat.get(idx)
    except IndexError:
        heat = "Центральне"
    hc = 0.1 if "Авто" in heat else 0.0
    rc = (rooms.get() - 1) * 0.05
    base = area.get() * var_country.get()
    coef = var_stan.get() + var_b1.get() + var_b2.get() + var_b3.get() + hc
    return base * (1 + coef) + base * rc

def calculate():
    final = get_final_price()
    def compound(p, r, y):
        m = y * 12; mr = r / 12
        return p * (1 + mr) ** m
    rate = 0.04
    report = get_base_info()
    report += f"\n{'─'*42}\n"
    report += f"Кінцева вартість: {final:,.2f} $\n"
    report += f"\nПРОГНОЗ КАПІТАЛІЗАЦІЇ (+4% на рік)\n"
    report += f"  Через 10 р.: {compound(final, rate, 10):,.2f} $\n"
    report += f"  Через 20 р.: {compound(final, rate, 20):,.2f} $\n"
    report += f"  Через 30 р.: {compound(final, rate, 30):,.2f} $\n"
    update_text(report)

def analytics():
    age  = 2026 - year.get()
    heat = listbox_heat.get(ACTIVE)
    if age < 15 and rooms.get() <= 2:
        liq = "🟢 Висока (швидкий продаж)"
    elif age > 40:
        liq = "🔴 Низька (потребує знижки)"
    else:
        liq = "🟡 Середня (нормальний ринок)"
    report  = get_base_info()
    report += f"\n{'─'*42}\n"
    report += f"Вік об'єкта:   {age} років\n"
    report += f"Опалення:      {heat}\n"
    report += f"Ліквідність:   {liq}\n"
    update_text(report)

def rent_forecast():
    base = area.get() * var_country.get()
    final = base * (1 + var_stan.get())
    rent = (rooms.get() * 350) * (var_country.get() / 1500) * (1 + var_stan.get())
    roi = ((rent * 12) / final) * 100 if final > 0 else 0
    report = get_base_info()
    report += f"\n{'─'*42}\n"
    report += f"Оренда: {rent:.2f} $/місяць\n"
    report += f"ROI:    {roi:.1f}% річних\n"
    update_text(report)

def save_to_history():
    name = client_name.get().strip() or "Анонім"
    content = text_output.get(1.0, END).strip()
    if not content:
        return
    if name not in history_data:
        history_data[name] = []
        listbox_clients.insert(END, name)
    history_data[name].append(content)
    update_text(f"✅ Збережено для клієнта: {name}\n\nОберіть ім'я зі списку нижче.")

def show_history(event):
    sel = listbox_clients.curselection()
    if not sel:
        return
    name = listbox_clients.get(sel[0])
    recs = history_data[name]
    full = f"ІСТОРІЯ: {name}\n{'='*40}\n"
    for i, r in enumerate(recs, 1):
        full += f"\n[ ЗАПИС №{i} ]\n{r}\n{'─'*40}"
    update_text(full)

def mortgage_calc():
    try:
        price = float(entry_mort_price.get())
        down_pct = float(entry_down.get()) / 100
        rate_ann = float(entry_rate.get()) / 100
        years_m = int(entry_years_m.get())
    except ValueError:
        messagebox.showerror("Помилка", "Введіть коректні числові значення.")
        return

    loan = price * (1 - down_pct)
    monthly = rate_ann / 12
    n = years_m * 12

    if monthly == 0:
        payment = loan / n
    else:
        payment = loan * monthly / (1 - (1 + monthly) ** (-n))

    total_paid = payment * n
    total_interest = total_paid - loan

    report = f"ІПОТЕЧНИЙ КАЛЬКУЛЯТОР\n{'─'*42}\n"
    report += f"Вартість нерухомості: {price:,.2f} $\n"
    report += f"Початковий внесок:    {price*down_pct:,.2f} $ ({down_pct*100:.0f}%)\n"
    report += f"Сума кредиту:         {loan:,.2f} $\n"
    report += f"Відсоткова ставка:    {rate_ann*100:.2f}% річних\n"
    report += f"Термін:               {years_m} років\n"
    report += f"\n{'─'*42}\n"
    report += f"Щомісячний платіж:    {payment:,.2f} $\n"
    report += f"Загальна сума виплат: {total_paid:,.2f} $\n"
    report += f"Переплата (%):        {total_interest:,.2f} $ ({total_interest/loan*100:.1f}%)\n"
    update_text(report)

def add_to_comparison():
    obj = {
        "name": client_name.get(),
        "city": selected_city.get(),
        "area": area.get(),
        "rooms": rooms.get(),
        "price": get_final_price(),
        "year": year.get(),
    }
    comparison_list.append(obj)
    listbox_compare.insert(END,
        f"{obj['city']}  {obj['area']}м²  {obj['rooms']}кімн  {obj['price']:,.0f}$")
    update_text(f"✅ Об'єкт додано до порівняння. Всього: {len(comparison_list)}")

def clear_comparison():
    comparison_list.clear()
    listbox_compare.delete(0, END)
    update_text("Список порівняння очищено.")

def show_comparison():
    if not comparison_list:
        update_text("Список порівняння порожній.\nДодайте об'єкти кнопкою «+ До порівняння».")
        return
    best_price = min(comparison_list, key=lambda x: x["price"])
    best_area  = max(comparison_list, key=lambda x: x["area"])
    report = f"ПОРІВНЯЛЬНИЙ АНАЛІЗ ({len(comparison_list)} об'єктів)\n{'─'*50}\n"
    report += f"{'№':<3} {'Місто':<14} {'м²':<6} {'Кімн':<5} {'Рік':<6} {'Ціна $':>12}\n"
    report += f"{'─'*50}\n"
    for i, o in enumerate(comparison_list, 1):
        mark = " ◄ найдешевший" if o is best_price else ""
        mark = mark or (" ◄ найбільший" if o is best_area else "")
        report += f"{i:<3} {o['city']:<14} {o['area']:<6} {o['rooms']:<5} {o['year']:<6} {o['price']:>12,.0f}{mark}\n"
    avg = sum(o["price"] for o in comparison_list) / len(comparison_list)
    report += f"{'─'*50}\n"
    report += f"Середня вартість:    {avg:,.2f} $\n"
    report += f"Найдешевший:         {best_price['city']}  {best_price['price']:,.2f} $\n"
    report += f"Найбільша площа:     {best_area['city']}  {best_area['area']} м²\n"
    update_text(report)

def export_report_txt():
    content = text_output.get(1.0, END).strip()
    if not content:
        messagebox.showwarning("Увага", "Немає даних для збереження. Спочатку зробіть розрахунок.")
        return
    path = filedialog.asksaveasfilename(
        defaultextension=".txt",
        filetypes=[("Текстовий файл", "*.txt"), ("Всі файли", "*.*")],
        title="Зберегти звіт")
    if path:
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"DarinaRIA Pro — звіт від {datetime.now().strftime('%d.%m.%Y %H:%M')}\n")
            f.write("="*50 + "\n")
            f.write(content)
        messagebox.showinfo("Готово", f"Звіт збережено:\n{path}")

def export_history_csv():
    if not history_data:
        messagebox.showwarning("Увага", "Немає збережених клієнтів.")
        return
    path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV файл", "*.csv"), ("Всі файли", "*.*")],
        title="Зберегти всі звіти (CSV)")
    if path:
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["Клієнт", "Номер запису", "Дата", "Звіт"])
            date_str = datetime.now().strftime("%d.%m.%Y")
            for name, records in history_data.items():
                for i, rec in enumerate(records, 1):
                    writer.writerow([name, i, date_str, rec.replace("\n", " | ")])
        messagebox.showinfo("Готово", f"CSV збережено:\n{path}")

def save_clients_json():
    if not history_data:
        messagebox.showwarning("Увага", "Немає клієнтів для збереження.")
        return
    path = filedialog.asksaveasfilename(
        defaultextension=".json",
        filetypes=[("JSON файл", "*.json"), ("Всі файли", "*.*")],
        title="Зберегти базу клієнтів")
    if path:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(history_data, f, ensure_ascii=False, indent=2)
        messagebox.showinfo("Готово", f"Базу клієнтів збережено:\n{path}")

def load_clients_json():
    path = filedialog.askopenfilename(
        filetypes=[("JSON файл", "*.json"), ("Всі файли", "*.*")],
        title="Відкрити базу клієнтів")
    if not path:
        return
    if not os.path.exists(path):
        messagebox.showerror("Помилка", "Файл не знайдено.")
        return
    try:
        with open(path, "r", encoding="utf-8") as f:
            loaded = json.load(f)
        count = 0
        for name, records in loaded.items():
            if name not in history_data:
                history_data[name] = []
                listbox_clients.insert(END, name)
            history_data[name].extend(records)
            count += 1
        update_text(f"✅ Завантажено {count} клієнтів з файлу:\n{path}\n\n"
                    f"Оберіть клієнта зі списку.")
        btn_export_csv.config(state=NORMAL)
        btn_save_json.config(state=NORMAL)
    except Exception as e:
        messagebox.showerror("Помилка читання", str(e))



header = Frame(root, bg=C_ACCENT, height=52)
header.pack(fill=X)
header.pack_propagate(False)
Label(header, text="🏠  DarinaRIA Pro",
      bg=C_ACCENT, fg="white",
      font=("Segoe UI", 16, "bold")).pack(side=LEFT, padx=20, pady=10)
Label(header, text="Ріелторський Асистент",
      bg=C_ACCENT, fg="#FCFBEC",
      font=("Segoe UI", 10)).pack(side=LEFT, pady=10)
Label(header, text=datetime.now().strftime("%d.%m.%Y"),
      bg=C_ACCENT, fg="#FCFBEC",
      font=("Segoe UI", 9)).pack(side=RIGHT, padx=20)

top = Frame(root, bg=C_CARD, pady=8, padx=8)
top.pack(fill=X, padx=0)

# Площа
f_area = Frame(top, bg=C_CARD)
f_area.pack(side=LEFT, padx=6)
lbl(f_area, "Площа (м²)", bold=True).pack()
fa_row = Frame(f_area, bg=C_CARD)
fa_row.pack()
Button(fa_row, text="−", command=lambda: area.set(max(1, area.get()-1)),
       bg=C_BORDER, fg=C_TEXT, relief=FLAT, font=("Segoe UI", 11, "bold"),
       width=2, cursor="hand2").pack(side=LEFT)
Label(fa_row, textvariable=area, bg="white", fg=C_ACCENT,
      font=("Segoe UI", 12, "bold"), width=4, relief=FLAT,
      bd=1, highlightbackground=C_BORDER).pack(side=LEFT, padx=2)
Button(fa_row, text="+", command=lambda: area.set(area.get()+1),
       bg=C_BORDER, fg=C_TEXT, relief=FLAT, font=("Segoe UI", 11, "bold"),
       width=2, cursor="hand2").pack(side=LEFT)

Frame(top, bg=C_BORDER, width=1).pack(side=LEFT, fill=Y, padx=6)

# Міста
f_city = Frame(top, bg=C_CARD)
f_city.pack(side=LEFT, padx=4)
lbl(f_city, "Локація", bold=True).pack()

def on_select1(t):
    var_country.set(city_data1[t]); selected_city.set(t)
    variable2.set("Київська обл."); variable3.set("Хмельницька обл.")
    calculate()
def on_select2(t):
    var_country.set(city_data2[t]); selected_city.set(t)
    variable1.set("Вінницька обл."); variable3.set("Хмельницька обл.")
    calculate()
def on_select3(t):
    var_country.set(city_data3[t]); selected_city.set(t)
    variable1.set("Вінницька обл."); variable2.set("Київська обл.")
    calculate()

def style_om(m):
    m.config(bg="white", fg=C_TEXT, font=("Segoe UI", 9), relief=FLAT,
             highlightbackground=C_BORDER, highlightthickness=1,
             activebackground=C_ACCENT, activeforeground="white",
             indicatoron=0, pady=3)
    m["menu"].config(bg="white", fg=C_TEXT, font=("Segoe UI", 9),
                     activebackground=C_ACCENT, activeforeground="white", tearoff=0)

variable1 = StringVar(root, "Вінницька обл.")
variable2 = StringVar(root, "Київська обл.")
variable3 = StringVar(root, "Хмельницька обл.")
m1 = OptionMenu(f_city, variable1, *city_data1.keys(), command=on_select1)
m2 = OptionMenu(f_city, variable2, *city_data2.keys(), command=on_select2)
m3 = OptionMenu(f_city, variable3, *city_data3.keys(), command=on_select3)
for m in (m1, m2, m3):
    style_om(m)
    m.pack(side=LEFT, padx=2)

Frame(top, bg=C_BORDER, width=1).pack(side=LEFT, fill=Y, padx=6)

# Стан
f_stan = Frame(top, bg=C_CARD)
f_stan.pack(side=LEFT, padx=4)
lbl(f_stan, "Стан", bold=True).pack()
for txt, val in [("Новобудова", stan1), ("Вторинне", stan2), ("Потрібен ремонт", stan3)]:
    Radiobutton(f_stan, text=txt, variable=var_stan, value=val,
                bg=C_CARD, fg=C_TEXT, font=("Segoe UI", 9),
                selectcolor=C_ACCENT, activebackground=C_CARD).pack(anchor=W)

Frame(top, bg=C_BORDER, width=1).pack(side=LEFT, fill=Y, padx=6)

# Бонуси
f_bon = Frame(top, bg=C_CARD)
f_bon.pack(side=LEFT, padx=4)
lbl(f_bon, "Бонуси", bold=True).pack()
for txt, var, val in [("Центр", var_b2, bonus2_val),
                      ("Парк поруч", var_b3, bonus3_val),
                      ("Балкон", var_b1, bonus1_val)]:
    Checkbutton(f_bon, text=txt, variable=var, onvalue=val, offvalue=0,
                bg=C_CARD, fg=C_TEXT, font=("Segoe UI", 9),
                selectcolor=C_ACCENT, activebackground=C_CARD).pack(anchor=W)

main = Frame(root, bg=C_BG)
main.pack(fill=BOTH, expand=True, padx=8, pady=6)

sidebar = Frame(main, bg=C_SIDEBAR, width=270,
                bd=1, relief=FLAT, highlightbackground=C_BORDER, highlightthickness=1)
sidebar.pack(side=LEFT, fill=Y, padx=(0, 6))
sidebar.pack_propagate(False)

sp = Frame(sidebar, bg=C_SIDEBAR, padx=12, pady=10)
sp.pack(fill=BOTH, expand=True)

# Клієнт
lbl(sp, "👤 Клієнт", bold=True, size=10).pack(anchor=W)
Entry(sp, textvariable=client_name, font=("Segoe UI", 9),
      bg=C_INPUT, relief=FLAT, bd=1,
      highlightbackground=C_BORDER, highlightthickness=1).pack(fill=X, pady=(2, 8))

# Рік
lbl(sp, "📅 Рік будівництва", bold=True, size=9).pack(anchor=W)
Scale(sp, from_=1950, to=2026, variable=year, orient=HORIZONTAL,
      bg=C_SIDEBAR, fg=C_TEXT, troughcolor=C_CARD,
      highlightthickness=0, font=("Segoe UI", 8), length=220).pack(fill=X, pady=(0, 6))

# Кімнати
f_rooms = Frame(sp, bg=C_SIDEBAR)
f_rooms.pack(fill=X, pady=(0, 6))
lbl(f_rooms, "🚪 Кімнати:", bold=True, size=9).pack(side=LEFT)
Spinbox(f_rooms, from_=1, to=5, textvariable=rooms, width=5,
        font=("Segoe UI", 9), bg=C_INPUT, relief=FLAT,
        highlightbackground=C_BORDER, highlightthickness=1).pack(side=LEFT, padx=6)

# Опалення
lbl(sp, "🔥 Опалення", bold=True, size=9).pack(anchor=W)
listbox_heat = Listbox(sp, height=2, font=("Segoe UI", 9),
                       bg=C_INPUT, fg=C_TEXT, selectbackground=C_ACCENT,
                       selectforeground="white", relief=FLAT,
                       highlightbackground=C_BORDER, highlightthickness=1)
listbox_heat.insert(1, "Автономне")
listbox_heat.insert(2, "Центральне")
listbox_heat.select_set(0)
listbox_heat.pack(fill=X, pady=(2, 8))

separator(sp)
lbl(sp, "📊 Розрахунки", bold=True, size=10, color=C_ACCENT).pack(anchor=W, pady=(2,4))

btn_frame = Frame(sp, bg=C_SIDEBAR)
btn_frame.pack(fill=X)
btn(btn_frame, "Розрахунок", calculate, w=12).grid(row=0, column=0, padx=2, pady=2)
btn(btn_frame, "Аналітика", analytics, color=C_MUTED, w=12).grid(row=0, column=1, padx=2, pady=2)
btn(btn_frame, "Оренда / ROI", rent_forecast, color=C_GOLD, w=26).grid(
    row=1, column=0, columnspan=2, pady=2)

separator(sp)
btn(sp, "💾  ЗБЕРЕГТИ В ІСТОРІЮ", save_to_history, w=30).pack(fill=X, pady=2)

# Список клієнтів
lbl(sp, "👥 Клієнти", bold=True, size=9, color=C_MUTED).pack(anchor=W, pady=(6, 2))
listbox_clients = Listbox(sp, font=("Segoe UI", 9),
                          bg=C_INPUT, fg=C_TEXT, selectbackground=C_ACCENT,
                          selectforeground="white", relief=FLAT,
                          highlightbackground=C_BORDER, highlightthickness=1, height=5)
listbox_clients.pack(fill=BOTH, expand=True)
listbox_clients.bind("<<ListboxSelect>>", show_history)

right = Frame(main, bg=C_BG)
right.pack(side=LEFT, fill=BOTH, expand=True)

style = ttk.Style()
style.theme_use("clam")
style.configure("TNotebook", background=C_BG, borderwidth=0)
style.configure("TNotebook.Tab",
    background=C_CARD, foreground=C_MUTED,
    font=("Segoe UI", 9, "bold"), padding=[12, 5])
style.map("TNotebook.Tab",
    background=[("selected", C_ACCENT)],
    foreground=[("selected", "white")])

nb = ttk.Notebook(right)
nb.pack(fill=BOTH, expand=True)

tab_report = Frame(nb, bg="white")
nb.add(tab_report, text="📄 Звіт")

text_frame = Frame(tab_report, bg="white")
text_frame.pack(fill=BOTH, expand=True)
scrollbar = Scrollbar(text_frame)
scrollbar.pack(side=RIGHT, fill=Y)
text_output = Text(text_frame, bg="white", fg=C_TEXT,
                   font=("Consolas", 11), yscrollcommand=scrollbar.set,
                   padx=16, pady=14, wrap=WORD, relief=FLAT, state=DISABLED)
text_output.pack(fill=BOTH, expand=True)
scrollbar.config(command=text_output.yview)

# Кнопки файлів під звітом
file_bar = Frame(tab_report, bg=C_CARD, pady=6, padx=10)
file_bar.pack(fill=X)
lbl(file_bar, "Файли:", bold=True, size=9).pack(side=LEFT, padx=(0, 8))
btn(file_bar, "📤 Зберегти TXT", export_report_txt, color=C_ACCENT2).pack(side=LEFT, padx=3)
btn_export_csv = btn(file_bar, "📊 Зберегти всіх (CSV)",
                     export_history_csv, color=C_MUTED)
btn_export_csv.pack(side=LEFT, padx=3)
btn_save_json = btn(file_bar, "💾 Зберегти базу (JSON)",
                    save_clients_json, color=C_GOLD, fg="white")
btn_save_json.pack(side=LEFT, padx=3)
btn(file_bar, "📂 Відкрити базу (JSON)",
    load_clients_json, color=C_TEXT).pack(side=LEFT, padx=3)

tab_mort = Frame(nb, bg=C_BG)
nb.add(tab_mort, text="🏦 Іпотека")

mort_inner = Frame(tab_mort, bg=C_SIDEBAR,
                   bd=0, highlightbackground=C_BORDER, highlightthickness=1)
mort_inner.pack(padx=30, pady=30, ipadx=20, ipady=20)

lbl(mort_inner, "Іпотечний калькулятор",
    bold=True, size=13, color=C_ACCENT).grid(row=0, column=0, columnspan=2, pady=(10,16))

fields = [
    ("💰 Вартість нерухомості ($):", "entry_mort_price", "100000"),
    ("📉 Початковий внесок (%):", "entry_down", "20"),
    ("📈 Відсоткова ставка (%/рік):", "entry_rate", "8"),
    ("📅 Термін (років):", "entry_years_m", "20"),
]
mort_widgets = {}
for i, (text, name, default) in enumerate(fields, 1):
    lbl(mort_inner, text, size=9).grid(row=i, column=0, sticky=E, padx=(10,8), pady=5)
    e = Entry(mort_inner, font=("Segoe UI", 10), bg=C_INPUT, width=16, relief=FLAT,
              highlightbackground=C_BORDER, highlightthickness=1)
    e.insert(0, default)
    e.grid(row=i, column=1, sticky=W, padx=(0,10), pady=5)
    mort_widgets[name] = e

entry_mort_price = mort_widgets["entry_mort_price"]
entry_down = mort_widgets["entry_down"]
entry_rate = mort_widgets["entry_rate"]
entry_years_m = mort_widgets["entry_years_m"]

btn(mort_inner, "Розрахувати іпотеку", mortgage_calc, color=C_ACCENT) \
    .grid(row=len(fields)+1, column=0, columnspan=2, pady=14, ipadx=10)

lbl(mort_inner, "Результат відображається у вкладці «Звіт»",
    size=8, color=C_MUTED).grid(row=len(fields)+2, column=0, columnspan=2)

tab_cmp = Frame(nb, bg=C_BG)
nb.add(tab_cmp, text="⚖️  Порівняння")

cmp_top = Frame(tab_cmp, bg=C_CARD, padx=12, pady=8)
cmp_top.pack(fill=X)
lbl(cmp_top, "Список об'єктів для порівняння",
    bold=True, size=10, color=C_ACCENT).pack(side=LEFT)
btn(cmp_top, "+ До порівняння", add_to_comparison).pack(side=RIGHT, padx=4)
btn(cmp_top, "🗑 Очистити", clear_comparison, color=C_RED).pack(side=RIGHT, padx=4)
btn(cmp_top, "📊 Аналіз", show_comparison, color=C_GOLD, fg="white").pack(side=RIGHT, padx=4)

listbox_compare = Listbox(tab_cmp, font=("Consolas", 10),
                          bg="white", fg=C_TEXT,
                          selectbackground=C_ACCENT, selectforeground="white",
                          relief=FLAT, highlightbackground=C_BORDER, highlightthickness=1)
listbox_compare.pack(fill=BOTH, expand=True, padx=10, pady=10)

cmp_hint = Frame(tab_cmp, bg=C_CARD, padx=12, pady=8)
cmp_hint.pack(fill=X)
lbl(cmp_hint,
    "💡 Підказка: Налаштуйте параметри об'єкта у верхній панелі та натисніть «+ До порівняння»",
    size=8, color=C_MUTED).pack(anchor=W)

update_text(
    "Вітаємо в DarinaRIA Pro!\n\n"
    "  1. Введіть ім'я клієнта та параметри зверху.\n"
    "  2. Натисніть «Розрахунок», «Аналітика» або «Оренда/ROI».\n"
    "  3. Збережіть звіт кнопкою «Зберегти в історію».\n\n"
    "Нові можливості:\n"
    "  🏦 Вкладка «Іпотека» — розрахунок іпотечного платежу\n"
    "  ⚖️  Вкладка «Порівняння» — додавайте кілька об'єктів і порівнюйте\n"
    "  📤 Файли — збереження звіту у TXT / CSV / JSON\n"
    "  📂 Файли — завантаження бази клієнтів із JSON\n"
)

root.mainloop()