import tkinter as tk
import customtkinter as ctk
from tkinter import ttk, messagebox

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")

class Product:
    def __init__(self, name, qty):
        self.name = name
        self.qty = qty
        self.next = None

class Inventory:
    def __init__(self):
        self.head = None

    def add(self, name, qty):
        if qty <= 0:
            messagebox.showerror("Invalid Quantity", "Quantity must be a positive number.")
            return

        curr = self.head
        while curr:
            if curr.name.lower() == name.lower():
                curr.qty += qty  # Update existing product
                return
            curr = curr.next

        new = Product(name, qty)
        new.next = self.head
        self.head = new

    def delete(self, name):
        curr, prev = self.head, None
        while curr:
            if curr.name.lower() == name.lower():
                if prev:
                    prev.next = curr.next
                else:
                    self.head = curr.next
                return True
            prev, curr = curr, curr.next
        return False

    def get_list(self):
        lst, curr = [], self.head
        while curr:
            lst.append((curr.name, curr.qty))
            curr = curr.next
        return lst

    def merge_sort(self, key='name'):
        def sort(node):
            if not node or not node.next: return node
            slow, fast = node, node.next
            while fast and fast.next:
                slow, fast = slow.next, fast.next.next
            mid, right = slow.next, slow
            right.next = None
            return merge(sort(node), sort(mid))

        def merge(a, b):
            if not a:
                return b
            if not b:
                return a
            cond = a.name.lower() <= b.name.lower() if key == 'name' else a.qty >= b.qty
            if cond:
                a.next = merge(a.next, b)
                return a
            else:
                b.next = merge(a, b.next)
                return b

        self.head = sort(self.head)

    def search(self, name):
        items = sorted(self.get_list(), key=lambda x: x[0].lower())
        l, r = 0, len(items) - 1
        while l <= r:
            m = (l + r) // 2
            if items[m][0].lower() == name.lower(): return items[m]
            if items[m][0].lower() < name.lower(): l = m + 1
            else: r = m - 1
        return None

class OrderQueue:
    def __init__(self):
        self.q = []

    def add(self, name, qty): self.q.append((name, qty))
    def process(self): return self.q.pop(0) if self.q else None

# --- GUI Setup ---
inv = Inventory()
orders = OrderQueue()
sold_out_items = set()

root = ctk.CTk()
root.title("✨ Inventory Manager ✨")
root.geometry("880x580")
root.configure(bg="#FFF4E6")

main_frame = ctk.CTkFrame(root, fg_color="#C7A07A")
main_frame.pack(pady=20, padx=20, fill="both", expand=True)

panel_color = "#F5E8D5"
card_color = "#FFF5F5"

product_frame = ctk.CTkFrame(main_frame, fg_color=panel_color, corner_radius=20)
control_frame = ctk.CTkFrame(main_frame, fg_color=panel_color, corner_radius=20)
order_frame = ctk.CTkFrame(main_frame, fg_color=panel_color, corner_radius=20)

main_frame.grid_rowconfigure(0, weight=1)
main_frame.grid_columnconfigure((0, 1, 2), weight=1, uniform="panel")

product_frame.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")
control_frame.grid(row=0, column=1, padx=15, pady=15, sticky="nsew")
order_frame.grid(row=0, column=2, padx=15, pady=15, sticky="nsew")

# Treeview Display
tree_heading = ctk.CTkFrame(product_frame, fg_color="#C89F7C", corner_radius=12)
tree_heading.pack(pady=(15, 5), padx=20, fill="x")
ctk.CTkLabel(tree_heading, text="📦 Product List", font=("Segoe UI Semibold", 16), text_color="#000000").pack(pady=8)

tree_canvas = tk.Canvas(product_frame, bg="#fff9e6", bd=0, highlightthickness=0)
tree_canvas.pack(padx=20, pady=(0, 15), fill="both", expand=True)

tree_holder = tk.Frame(tree_canvas, bg="#ffffff", bd=0)
columns = ("Name", "Quantity")
tree = ttk.Treeview(tree_holder, columns=columns, show="headings", style="Custom.Treeview")

style = ttk.Style()
style.theme_use("default")
style.configure("Custom.Treeview", borderwidth=0, relief="flat")
style.layout("Custom.Treeview", [('Treeview.treearea', {'sticky': 'nswe'})])
style.configure("Treeview", background="#ffffff", foreground="#222222", rowheight=36, font=("Segoe UI", 14))
style.configure("Treeview.Heading", font=("Segoe UI Semibold", 14, "bold"), background="#e0f2f1", foreground="#00796b", relief="flat", padding=(10, 5))

tree.heading("Name", text="Name", anchor="center")
tree.heading("Quantity", text="Quantity", anchor="center")
tree.column("Name", anchor="center", width=140)
tree.column("Quantity", anchor="center", width=140)
tree.pack(fill="both", expand=True)

def on_canvas_configure(event):
    tree_canvas.itemconfig("tree_holder_window", width=event.width-20, height=event.height-20)

tree_canvas.bind("<Configure>", on_canvas_configure)
tree_holder_window = tree_canvas.create_window(10, 10, anchor="nw", window=tree_holder, width=tree_canvas.winfo_width()-20, height=tree_canvas.winfo_height()-20, tags="tree_holder_window")

def refresh():
    for row in tree.get_children(): tree.delete(row)
    for name, qty in inv.get_list():
        tree.insert("", tk.END, values=(name, qty))

def prompt_input(title, prompt, type_="str"):
    win = ctk.CTkInputDialog(title=title, text=prompt)
    result = win.get_input()
    if type_ == "int":
        try: return int(result)
        except: return None
    return result

def add_item():
    name = prompt_input("Add Product", "Enter product name:")
    if not name: return
    qty = prompt_input("Quantity", f"Enter quantity for {name}:", "int")
    if qty is not None:
        inv.add(name, qty)
        refresh()

def delete_item():
    name = prompt_input("Delete Product", "Enter name to delete:")
    if name and inv.delete(name): refresh()
    else: messagebox.showerror("Error", "Product not found!")

def sort_inventory(by):
    inv.merge_sort(key=by)
    refresh()

def search_item():
    name = prompt_input("Search", "Enter product name:")
    res = inv.search(name)
    if res:
        messagebox.showinfo("Found", f"Name: {res[0]} | Quantity: {res[1]}")
    else:
        messagebox.showerror("Not Found", "Product not found!")

def add_order():
    name = prompt_input("New Order", "Product name:")
    if not name: return
    qty = prompt_input("Order Quantity", f"Quantity for {name}:", "int")
    if qty:
        orders.add(name, qty)
        messagebox.showinfo("Order", f"Order placed: {name} x{qty}")

def update_sold_out_display():
    sold_out_display.configure(state="normal")
    sold_out_display.delete("1.0", tk.END)
    for item in sorted(sold_out_items):
        sold_out_display.insert(tk.END, f"{item}\n")
    sold_out_display.configure(state="disabled")

def process_order():
    try:
        order = orders.process()
        if not order:
            messagebox.showinfo("Queue", "No pending orders!")
            return

        name, qty = order
        product = inv.search(name)

        if product:
            current_qty = product[1]
            if current_qty >= qty:
                inv.delete(name)
                if current_qty - qty > 0:
                    inv.add(name, current_qty - qty)
                else:
                    sold_out_items.add(name)
                    update_sold_out_display()
                refresh()
                messagebox.showinfo("Processed", f"Processed Order: {name} x{qty}")
            else:
                messagebox.showwarning("Stock Error", f"Not enough {name} in stock! (Available: {current_qty})")
        else:
            raise ValueError(f"{name} not found in inventory!")
    except Exception as e:
        messagebox.showerror("Error", str(e))
def quick_add():
    name = name_entry.get().strip()
    try: qty = int(qty_entry.get())
    except: qty = None
    if name and qty is not None:
        inv.add(name, qty)
        refresh()
        name_entry.delete(0, tk.END)
        qty_entry.delete(0, tk.END)
    else:
        messagebox.showerror("Invalid", "Enter valid name and quantity.")

# --- Control Panel Widgets ---
heading_card = ctk.CTkFrame(control_frame, fg_color="#C89F7C", corner_radius=12)
heading_card.pack(pady=(10, 0), padx=10, fill="x")
ctk.CTkLabel(heading_card, text="🔨 Inventory Controls", font=("Segoe UI Semibold", 16), text_color="#000000").pack(pady=8)

add_card = ctk.CTkFrame(control_frame, fg_color=card_color, corner_radius=12)
add_card.pack(pady=10, padx=10, fill="x")
ctk.CTkLabel(add_card, text="➕ Add Product", font=("Segoe UI Semibold", 14)).pack(pady=(10, 5))
name_entry = ctk.CTkEntry(add_card, placeholder_text="Product Name")
name_entry.pack(pady=5, padx=10, fill="x")
qty_entry = ctk.CTkEntry(add_card, placeholder_text="Quantity")
qty_entry.pack(pady=5, padx=10, fill="x")

ctk.CTkButton(add_card, text="Add", command=quick_add, fg_color="#A6734F").pack(pady=(10, 10))

del_card = ctk.CTkFrame(control_frame, fg_color=card_color, corner_radius=12)
del_card.pack(pady=10, padx=10, fill="x")
ctk.CTkLabel(del_card, text="🗑 Delete Product", font=("Segoe UI Semibold", 14)).pack(pady=(10, 5))
ctk.CTkButton(del_card, text="Delete", command=delete_item, fg_color="#A6734F").pack(pady=(5, 10), padx=10)

sort_card = ctk.CTkFrame(control_frame, fg_color=card_color, corner_radius=12)
sort_card.pack(pady=10, padx=10, fill="x")
ctk.CTkLabel(sort_card, text="📊 Sort Inventory", font=("Segoe UI Semibold", 14)).pack(pady=(10, 5))
ctk.CTkButton(sort_card, text="Sort by Name", command=lambda: sort_inventory('name'), fg_color="#A6734F").pack(pady=4, padx=10, fill="x")
ctk.CTkButton(sort_card, text="Sort by Quantity", command=lambda: sort_inventory('qty'), fg_color="#A6734F").pack(pady=(0, 10), padx=10, fill="x")

search_card = ctk.CTkFrame(control_frame, fg_color=card_color, corner_radius=12)
search_card.pack(pady=10, padx=10, fill="x")
ctk.CTkLabel(search_card, text="🔍 Search Product", font=("Segoe UI Semibold", 14)).pack(pady=(10, 5))
ctk.CTkButton(search_card, text="Search", command=search_item, fg_color="#A6734F").pack(pady=(5, 10), padx=10)

# --- Orders Panel ---
order_heading = ctk.CTkFrame(order_frame, fg_color="#C89F7C", corner_radius=12)
order_heading.pack(pady=10, padx=10, fill="x")
ctk.CTkLabel(order_heading, text="🧾 Orders", font=("Segoe UI Semibold", 16), text_color="#000000").pack(pady=8)
ctk.CTkButton(order_frame, text="Add Order", command=add_order, fg_color="#A6734F", width=160).pack(pady=10)
ctk.CTkButton(order_frame, text="Process Order", command=process_order, fg_color="#A6734F", width=160).pack(pady=10)

sold_out_heading = ctk.CTkFrame(order_frame, fg_color="#C89F7C", corner_radius=12)
sold_out_heading.pack(pady=(20, 5), padx=10, fill="x")
ctk.CTkLabel(sold_out_heading, text="❌ Sold Out Items", font=("Segoe UI Semibold", 16), text_color="#000000").pack(pady=8)

sold_out_box = ctk.CTkFrame(order_frame, fg_color=card_color, corner_radius=12)
sold_out_box.pack(pady=10, padx=10, fill="both", expand=True)
sold_out_display = ctk.CTkTextbox(sold_out_box, height=120, font=("Segoe UI", 16), wrap="word")
sold_out_display.pack(padx=10, pady=(0, 10), fill="both", expand=True)
sold_out_display.configure(state="disabled")

refresh()
root.mainloop()