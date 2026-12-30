
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

# ---------------- DATABASE ----------------

conn = sqlite3.connect("students.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    roll_no TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    course TEXT NOT NULL,
    semester TEXT NOT NULL,
    phone TEXT,
    email TEXT
)
""")

conn.commit()


# ---------------- MAIN WINDOW ----------------

root = tk.Tk()
root.title("Student Management System")
root.geometry("1100x700")
root.minsize(950, 620)
root.configure(bg="#F1F5F9")

selected_id = None


# ---------------- COLORS ----------------

BG = "#F1F5F9"
NAVY = "#172554"
BLUE = "#2563EB"
WHITE = "#FFFFFF"
TEXT = "#1E293B"
MUTED = "#64748B"
GREEN = "#16A34A"
RED = "#DC2626"


# ---------------- STYLE ----------------

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    background=WHITE,
    foreground=TEXT,
    rowheight=34,
    fieldbackground=WHITE,
    font=("Segoe UI", 10)
)

style.configure(
    "Treeview.Heading",
    background="#DBEAFE",
    foreground=NAVY,
    font=("Segoe UI", 10, "bold"),
    padding=9
)

style.map(
    "Treeview",
    background=[("selected", "#BFDBFE")],
    foreground=[("selected", NAVY)]
)


# ---------------- HEADER ----------------

header = tk.Frame(root, bg=NAVY, height=85)
header.pack(fill="x")
header.pack_propagate(False)

tk.Label(
    header,
    text="STUDENT MANAGEMENT SYSTEM",
    font=("Segoe UI", 22, "bold"),
    bg=NAVY,
    fg=WHITE
).pack(pady=(15, 2))

tk.Label(
    header,
    text="Manage student information in one place",
    font=("Segoe UI", 10),
    bg=NAVY,
    fg="#BFDBFE"
).pack()


# ---------------- MAIN CONTAINER ----------------

main = tk.Frame(root, bg=BG, padx=25, pady=18)
main.pack(fill="both", expand=True)


# ---------------- DASHBOARD COUNTER ----------------

stats = tk.Frame(main, bg=WHITE, padx=18, pady=12)
stats.pack(fill="x", pady=(0, 15))

tk.Label(
    stats,
    text="TOTAL REGISTERED STUDENTS",
    font=("Segoe UI", 10, "bold"),
    bg=WHITE,
    fg=MUTED
).pack(side="left")

count_label = tk.Label(
    stats,
    text="0",
    font=("Segoe UI", 20, "bold"),
    bg=WHITE,
    fg=BLUE
)
count_label.pack(side="right")


# ---------------- STUDENT FORM ----------------

form = tk.LabelFrame(
    main,
    text="  Student Information  ",
    font=("Segoe UI", 11, "bold"),
    bg=WHITE,
    fg=NAVY,
    padx=18,
    pady=15
)
form.pack(fill="x", pady=(0, 15))

fields = [
    ("Roll Number", "roll"),
    ("Student Name", "name"),
    ("Course", "course"),
    ("Semester", "semester"),
    ("Phone Number", "phone"),
    ("Email Address", "email")
]

entries = {}

for index, (label, key) in enumerate(fields):
    row = index // 3
    col = (index % 3) * 2

    tk.Label(
        form,
        text=label,
        font=("Segoe UI", 9, "bold"),
        bg=WHITE,
        fg=TEXT
    ).grid(row=row * 2, column=col, sticky="w",
           padx=8, pady=(5, 2))

    entry = tk.Entry(
        form,
        font=("Segoe UI", 10),
        bg="#F8FAFC",
        fg=TEXT,
        relief="solid",
        bd=1,
        width=27
    )

    entry.grid(
        row=row * 2 + 1,
        column=col,
        sticky="ew",
        padx=8,
        pady=(0, 12),
        ipady=6
    )

    entries[key] = entry

for col in range(6):
    form.grid_columnconfigure(col, weight=1)


# ---------------- BUTTONS ----------------

button_frame = tk.Frame(form, bg=WHITE)
button_frame.grid(
    row=4, column=0, columnspan=6,
    sticky="w", padx=8, pady=(5, 0)
)


def make_button(parent, text, color, command):
    return tk.Button(
        parent,
        text=text,
        font=("Segoe UI", 9, "bold"),
        bg=color,
        fg=WHITE,
        activebackground=color,
        activeforeground=WHITE,
        relief="flat",
        cursor="hand2",
        padx=14,
        pady=8,
        command=command
    )


# ---------------- CLEAR FORM ----------------

def clear_form():
    global selected_id
    selected_id = None

    for entry in entries.values():
        entry.delete(0, tk.END)

    tree.selection_remove(tree.selection())


# ---------------- GET FORM DATA ----------------

def get_form_data():
    data = {
        key: entry.get().strip()
        for key, entry in entries.items()
    }

    if not data["roll"] or not data["name"] or \
       not data["course"] or not data["semester"]:
        messagebox.showwarning(
            "Missing Information",
            "Please fill in Roll Number, Name, Course and Semester."
        )
        return None

    if data["phone"] and not data["phone"].isdigit():
        messagebox.showwarning(
            "Invalid Phone",
            "Phone number should contain digits only."
        )
        return None

    if data["email"] and (
        "@" not in data["email"] or
        "." not in data["email"].split("@")[-1]
    ):
        messagebox.showwarning(
            "Invalid Email",
            "Please enter a valid email address."
        )
        return None

    return data


# ---------------- REFRESH TABLE ----------------

def refresh_table(search=""):
    for item in tree.get_children():
        tree.delete(item)

    if search:
        cursor.execute("""
            SELECT * FROM students
            WHERE roll_no LIKE ?
            OR name LIKE ?
            OR course LIKE ?
            OR semester LIKE ?
            OR phone LIKE ?
            OR email LIKE ?
            ORDER BY id DESC
        """, tuple(["%" + search + "%"] * 6))
    else:
        cursor.execute("""
            SELECT * FROM students
            ORDER BY id DESC
        """)

    records = cursor.fetchall()

    for record in records:
        tree.insert(
            "",
            "end",
            iid=str(record[0]),
            values=record[1:]
        )

    count_label.config(text=str(len(records)))


# ---------------- ADD STUDENT ----------------

def add_student():
    data = get_form_data()

    if data is None:
        return

    try:
        cursor.execute("""
            INSERT INTO students
            (roll_no, name, course, semester, phone, email)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            data["roll"],
            data["name"],
            data["course"],
            data["semester"],
            data["phone"],
            data["email"]
        ))

        conn.commit()

        messagebox.showinfo(
            "Success",
            "Student added successfully!"
        )

        clear_form()
        search_entry.delete(0, tk.END)
        refresh_table()

    except sqlite3.IntegrityError:
        messagebox.showerror(
            "Duplicate Roll Number",
            "This roll number already exists."
        )


# ---------------- SELECT STUDENT ----------------

def select_student(event):
    global selected_id

    selected = tree.selection()

    if not selected:
        return

    selected_id = int(selected[0])

    values = tree.item(selected[0], "values")

    for key, value in zip(entries.keys(), values):
        entries[key].delete(0, tk.END)
        entries[key].insert(0, value)


# ---------------- UPDATE STUDENT ----------------

def update_student():
    if selected_id is None:
        messagebox.showwarning(
            "Select Student",
            "Please select a student from the table first."
        )
        return

    data = get_form_data()

    if data is None:
        return

    try:
        cursor.execute("""
            UPDATE students
            SET roll_no=?, name=?, course=?,
                semester=?, phone=?, email=?
            WHERE id=?
        """, (
            data["roll"],
            data["name"],
            data["course"],
            data["semester"],
            data["phone"],
            data["email"],
            selected_id
        ))

        conn.commit()

        messagebox.showinfo(
            "Success",
            "Student information updated successfully!"
        )

        clear_form()
        search_entry.delete(0, tk.END)
        refresh_table()

    except sqlite3.IntegrityError:
        messagebox.showerror(
            "Duplicate Roll Number",
            "This roll number belongs to another student."
        )


# ---------------- DELETE STUDENT ----------------

def delete_student():
    if selected_id is None:
        messagebox.showwarning(
            "Select Student",
            "Please select a student from the table first."
        )
        return

    confirm = messagebox.askyesno(
        "Confirm Delete",
        "Are you sure you want to delete this student?"
    )

    if confirm:
        cursor.execute(
            "DELETE FROM students WHERE id=?",
            (selected_id,)
        )

        conn.commit()

        messagebox.showinfo(
            "Deleted",
            "Student deleted successfully!"
        )

        clear_form()
        refresh_table()


# ---------------- SEARCH STUDENT ----------------

def search_student():
    query = search_entry.get().strip()
    refresh_table(query)


def reset_search():
    search_entry.delete(0, tk.END)
    refresh_table()


# ---------------- FORM BUTTONS ----------------

make_button(
    button_frame, "ADD STUDENT", BLUE, add_student
).pack(side="left", padx=(0, 8))

make_button(
    button_frame, "UPDATE", GREEN, update_student
).pack(side="left", padx=8)

make_button(
    button_frame, "DELETE", RED, delete_student
).pack(side="left", padx=8)

make_button(
    button_frame, "CLEAR FORM", "#64748B", clear_form
).pack(side="left", padx=8)


# ---------------- SEARCH SECTION ----------------

search_frame = tk.Frame(main, bg=BG)
search_frame.pack(fill="x", pady=(0, 10))

tk.Label(
    search_frame,
    text="STUDENT RECORDS",
    font=("Segoe UI", 12, "bold"),
    bg=BG,
    fg=NAVY
).pack(side="left")

search_box = tk.Frame(search_frame, bg=BG)
search_box.pack(side="right")

search_entry = tk.Entry(
    search_box,
    font=("Segoe UI", 10),
    width=25,
    relief="solid",
    bd=1
)
search_entry.pack(side="left", ipady=7, padx=5)

make_button(
    search_box, "SEARCH", BLUE, search_student
).pack(side="left", padx=3)

make_button(
    search_box, "RESET", "#64748B", reset_search
).pack(side="left", padx=3)


# ---------------- STUDENT TABLE ----------------

table_frame = tk.Frame(main, bg=WHITE)
table_frame.pack(fill="both", expand=True)

columns = (
    "Roll No",
    "Name",
    "Course",
    "Semester",
    "Phone",
    "Email"
)

tree = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    selectmode="browse"
)

widths = {
    "Roll No": 100,
    "Name": 160,
    "Course": 130,
    "Semester": 90,
    "Phone": 120,
    "Email": 190
}

for column in columns:
    tree.heading(column, text=column)
    tree.column(
        column,
        width=widths[column],
        minwidth=80,
        anchor="center"
    )

scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=tree.yview
)

tree.configure(yscrollcommand=scrollbar.set)

tree.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

tree.bind("<<TreeviewSelect>>", select_student)


# ---------------- FOOTER ----------------

footer = tk.Label(
    root,
    text="Student Management System | Developed using Python & Tkinter",
    font=("Segoe UI", 9),
    bg=NAVY,
    fg=WHITE,
    pady=8
)

footer.pack(fill="x")


# ---------------- START APPLICATION ----------------

refresh_table()

root.mainloop()

conn.close()
