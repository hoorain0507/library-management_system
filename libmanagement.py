import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime, timedelta

DATA_FILE = "library_data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"books": [], "issued": []}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

# ── Main Window ─────────────────────────────────────────────────────────────
root = tk.Tk()
root.title("Library Management System")
root.geometry("900x600")
root.configure(bg="#f0f4f8")
root.resizable(True, True)

data = load_data()

# ── Styles ───────────────────────────────────────────────────────────────────
style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview", background="white", foreground="#1e293b",
                fieldbackground="white", rowheight=28, font=("Arial", 10))
style.configure("Treeview.Heading", background="#3b82f6", foreground="white",
                font=("Arial", 10, "bold"))
style.map("Treeview", background=[("selected", "#3b82f6")])

BG     = "#f0f4f8"
CARD   = "white"
BLUE   = "#3b82f6"
GREEN  = "#22c55e"
RED    = "#ef4444"
ORANGE = "#f97316"
TEXT   = "#1e293b"
GRAY   = "#64748b"

def btn(parent, text, cmd, color=BLUE):
    return tk.Button(parent, text=text, command=cmd,
                     font=("Arial", 10, "bold"), bg=color, fg="white",
                     relief="flat", padx=15, pady=6, cursor="hand2",
                     activebackground=color, activeforeground="white")

def entry_field(parent, label, row):
    tk.Label(parent, text=label, font=("Arial", 10), bg=CARD, fg=GRAY).grid(
        row=row, column=0, sticky="w", padx=10, pady=5)
    var = tk.StringVar()
    e = tk.Entry(parent, textvariable=var, font=("Arial", 10),
                 bg="#f8fafc", relief="solid", bd=1, width=25)
    e.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
    return var

# ── Tabs ─────────────────────────────────────────────────────────────────────
nb = ttk.Notebook(root)
nb.pack(fill="both", expand=True, padx=15, pady=15)

style.configure("TNotebook", background=BG)
style.configure("TNotebook.Tab", font=("Arial", 10, "bold"), padding=[15, 8])

# ═══════════════════════════════════════════════════════
# TAB 1 — All Books
# ═══════════════════════════════════════════════════════
tab1 = tk.Frame(nb, bg=BG)
nb.add(tab1, text="📖  All Books")

def refresh_books():
    for row in book_tree.get_children():
        book_tree.delete(row)
    issued_ids = [i["book_id"] for i in data["issued"]]
    for b in data["books"]:
        status = "Issued" if b["id"] in issued_ids else "Available"
        book_tree.insert("", "end", values=(b["id"], b["title"], b["author"], b.get("genre", ""), status))

cols1 = ("ID", "Title", "Author", "Genre", "Status")
book_tree = ttk.Treeview(tab1, columns=cols1, show="headings", height=16)
for col in cols1:
    book_tree.heading(col, text=col)
    book_tree.column(col, width=160, anchor="center")
book_tree.pack(fill="both", expand=True, padx=15, pady=15)

def delete_book():
    sel = book_tree.selection()
    if not sel:
        messagebox.showwarning("Select", "Please select a book first!")
        return
    bid = book_tree.item(sel[0])["values"][0]
    if messagebox.askyesno("Delete", f"Delete book {bid}?"):
        data["books"] = [b for b in data["books"] if b["id"] != bid]
        save_data(data)
        refresh_books()

btn(tab1, "🗑  Delete Selected", delete_book, RED).pack(pady=5)

# ═══════════════════════════════════════════════════════
# TAB 2 — Add Book
# ═══════════════════════════════════════════════════════
tab2 = tk.Frame(nb, bg=BG)
nb.add(tab2, text="➕  Add Book")

card2 = tk.Frame(tab2, bg=CARD, relief="solid", bd=1)
card2.place(relx=0.5, rely=0.5, anchor="center", width=450, height=320)
card2.columnconfigure(1, weight=1)

tk.Label(card2, text="Add New Book", font=("Arial", 14, "bold"),
         bg=CARD, fg=TEXT).grid(row=0, column=0, columnspan=2, pady=(20, 10))

v_title  = entry_field(card2, "Title *",  1)
v_author = entry_field(card2, "Author *", 2)
v_genre  = entry_field(card2, "Genre",    3)
v_isbn   = entry_field(card2, "ISBN",     4)

def add_book():
    title  = v_title.get().strip()
    author = v_author.get().strip()
    if not title or not author:
        messagebox.showwarning("Required", "Title and Author are required!")
        return
    book_id = f"BK{len(data['books'])+1:04d}"
    data["books"].append({
        "id": book_id, "title": title,
        "author": author,
        "genre": v_genre.get(),
        "isbn": v_isbn.get()
    })
    save_data(data)
    messagebox.showinfo("Added!", f"Book added!\nID: {book_id}")
    for v in [v_title, v_author, v_genre, v_isbn]:
        v.set("")
    refresh_books()

bf2 = tk.Frame(card2, bg=CARD)
bf2.grid(row=5, column=0, columnspan=2, pady=15)
btn(bf2, "✅  Add Book", add_book, GREEN).pack(side="left", padx=5)
btn(bf2, "Clear", lambda: [v.set("") for v in [v_title, v_author, v_genre, v_isbn]], GRAY).pack(side="left", padx=5)

# ═══════════════════════════════════════════════════════
# TAB 3 — Issue Book
# ═══════════════════════════════════════════════════════
tab3 = tk.Frame(nb, bg=BG)
nb.add(tab3, text="📤  Issue Book")

card3 = tk.Frame(tab3, bg=CARD, relief="solid", bd=1)
card3.place(relx=0.5, rely=0.5, anchor="center", width=450, height=280)
card3.columnconfigure(1, weight=1)

tk.Label(card3, text="Issue Book to Member", font=("Arial", 14, "bold"),
         bg=CARD, fg=TEXT).grid(row=0, column=0, columnspan=2, pady=(20, 10))

v_book_id   = entry_field(card3, "Book ID *",     1)
v_member    = entry_field(card3, "Member Name *", 2)
v_member_id = entry_field(card3, "Member ID",     3)

def issue_book():
    book_id = v_book_id.get().strip().upper()
    member  = v_member.get().strip()
    if not book_id or not member:
        messagebox.showwarning("Required", "Book ID and Member Name required!")
        return
    if book_id not in [b["id"] for b in data["books"]]:
        messagebox.showerror("Not Found", f"Book '{book_id}' not found!")
        return
    if book_id in [i["book_id"] for i in data["issued"]]:
        messagebox.showerror("Already Issued", "This book is already issued!")
        return
    due = (datetime.today() + timedelta(days=14)).strftime("%Y-%m-%d")
    data["issued"].append({
        "book_id": book_id, "member": member,
        "member_id": v_member_id.get(),
        "issue_date": datetime.today().strftime("%Y-%m-%d"),
        "due_date": due
    })
    save_data(data)
    messagebox.showinfo("Issued!", f"Book {book_id} issued to {member}\nDue: {due}")
    for v in [v_book_id, v_member, v_member_id]:
        v.set("")
    refresh_books()
    refresh_return()

btn(card3, "📤  Issue Book", issue_book, ORANGE).grid(row=4, column=0, columnspan=2, pady=15)

# ═══════════════════════════════════════════════════════
# TAB 4 — Return Book
# ═══════════════════════════════════════════════════════
tab4 = tk.Frame(nb, bg=BG)
nb.add(tab4, text="📥  Return Book")

top4 = tk.Frame(tab4, bg=BG)
top4.pack(fill="x", padx=15, pady=15)

tk.Label(top4, text="Book ID:", font=("Arial", 11), bg=BG, fg=TEXT).pack(side="left")
v_return_id = tk.StringVar()
tk.Entry(top4, textvariable=v_return_id, font=("Arial", 11),
         bg="white", relief="solid", bd=1, width=20).pack(side="left", padx=10)

def return_book():
    book_id = v_return_id.get().strip().upper()
    if not book_id:
        messagebox.showwarning("Required", "Enter Book ID!")
        return
    if book_id not in [i["book_id"] for i in data["issued"]]:
        messagebox.showerror("Not Found", "This book is not currently issued!")
        return
    data["issued"] = [i for i in data["issued"] if i["book_id"] != book_id]
    save_data(data)
    messagebox.showinfo("Returned!", f"Book {book_id} returned successfully!")
    v_return_id.set("")
    refresh_books()
    refresh_return()

btn(top4, "📥  Return", return_book, GREEN).pack(side="left")

cols4 = ("Book ID", "Member", "Member ID", "Issue Date", "Due Date")
return_tree = ttk.Treeview(tab4, columns=cols4, show="headings", height=12)
for col in cols4:
    return_tree.heading(col, text=col)
    return_tree.column(col, width=160, anchor="center")
return_tree.pack(fill="both", expand=True, padx=15, pady=5)

def refresh_return():
    for row in return_tree.get_children():
        return_tree.delete(row)
    for i in data["issued"]:
        return_tree.insert("", "end", values=(
            i["book_id"], i["member"], i.get("member_id", ""),
            i["issue_date"], i["due_date"]))

# ═══════════════════════════════════════════════════════
# TAB 5 — Search
# ═══════════════════════════════════════════════════════
tab5 = tk.Frame(nb, bg=BG)
nb.add(tab5, text="🔍  Search")

top5 = tk.Frame(tab5, bg=BG)
top5.pack(fill="x", padx=15, pady=15)

tk.Label(top5, text="Search:", font=("Arial", 11), bg=BG, fg=TEXT).pack(side="left")
v_search = tk.StringVar()
tk.Entry(top5, textvariable=v_search, font=("Arial", 11),
         bg="white", relief="solid", bd=1, width=30).pack(side="left", padx=10)

def search_books():
    for row in search_tree.get_children():
        search_tree.delete(row)
    q = v_search.get().strip().lower()
    issued_ids = [i["book_id"] for i in data["issued"]]
    results = [b for b in data["books"]
               if q in b["title"].lower() or q in b["author"].lower()
               or q in b.get("genre", "").lower()]
    for b in results:
        status = "Issued" if b["id"] in issued_ids else "Available"
        search_tree.insert("", "end", values=(b["id"], b["title"], b["author"], b.get("genre", ""), status))
    result_label.config(text=f"{len(results)} result(s) found")

btn(top5, "🔍  Search", search_books, BLUE).pack(side="left")
result_label = tk.Label(top5, text="", font=("Arial", 10), bg=BG, fg=GRAY)
result_label.pack(side="left", padx=10)

cols5 = ("ID", "Title", "Author", "Genre", "Status")
search_tree = ttk.Treeview(tab5, columns=cols5, show="headings", height=14)
for col in cols5:
    search_tree.heading(col, text=col)
    search_tree.column(col, width=160, anchor="center")
search_tree.pack(fill="both", expand=True, padx=15, pady=5)

# ── Load initial data ────────────────────────────────────────────────────────
refresh_books()
refresh_return()

root.mainloop()