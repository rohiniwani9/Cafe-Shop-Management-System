from tkinter import *
from PIL import Image, ImageTk
from tkinter import ttk, messagebox
import pymysql
import time
import os
import re
import webbrowser
from urllib.parse import quote


class billClass:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1350x700+0+0")
        self.root.title("Cafe Management System")
        self.root.config(bg="white")

        if not os.path.exists("bill"):
            os.makedirs("bill")

        self.cart_list = []
        self.chk_print = 0
        self.bill_amnt = 0
        self.invoice = 0

        # ---------- IMAGE ----------
        img_path = r"C:\Users\HP\Downloads\cafe (1).png"
        try:
            img = Image.open(img_path)
            self.icon_title = ImageTk.PhotoImage(img)
        except Exception:
            self.icon_title = PhotoImage(width=1, height=1)

        title = Label(self.root, text="Cafe Management System", image=self.icon_title,
                      compound=LEFT, font=("times new roman", 40, "bold"),
                      bg="#010c48", fg="white", anchor="w", padx=20)
        title.place(x=0, y=0, relwidth=1, height=70)

        # CLOCK
        self.lbl_clock = Label(self.root,
                               text="Welcome to Green Grape Cafe \t\t Date: DD-MM-YYYY\t\t Time: HH:MM:SS",
                               font=("times new roman", 15), bg="#4d636d", fg="white")
        self.lbl_clock.place(x=0, y=70, relwidth=1, height=30)

        # ---------------- PRODUCT FRAME ----------------
        ProductFrame1 = Frame(self.root, bd=4, relief=RIDGE, bg="white")
        ProductFrame1.place(x=6, y=110, width=410, height=550)

        pTitle = Label(ProductFrame1, text="All Products",
                       font=("goudy old style", 20, "bold"), bg="#262626", fg="white")
        pTitle.pack(side=TOP, fill=X)

        self.var_search = StringVar()

        ProductFrame2 = Frame(ProductFrame1, bd=2, relief=RIDGE, bg="white")
        ProductFrame2.place(x=2, y=42, width=398, height=90)

        Label(ProductFrame2, text="Search Product | By Name",
              font=("times new roman", 15, "bold"), bg="white", fg="green").place(x=2, y=5)

        Label(ProductFrame2, text="Product Name", font=("times new roman", 15, "bold"),
              bg="white").place(x=2, y=45)

        Entry(ProductFrame2, textvariable=self.var_search,
              font=("times new roman", 15), bg="lightyellow").place(x=128, y=47, width=150, height=22)

        Button(ProductFrame2, text="Search", command=self.search,
               font=("goudy old style", 15), bg="#2196f3", fg="white").place(x=285, y=45, width=100, height=25)

        Button(ProductFrame2, text="Show All", command=self.show,
               font=("goudy old style", 15), bg="#083531", fg="white").place(x=285, y=10, width=100, height=25)

        # Product Table
        ProductFrame3 = Frame(ProductFrame1, bd=3, relief=RIDGE)
        ProductFrame3.place(x=2, y=140, width=398, height=375)

        scrolly = Scrollbar(ProductFrame3, orient=VERTICAL)
        scrollx = Scrollbar(ProductFrame3, orient=HORIZONTAL)

        self.ProductTable = ttk.Treeview(ProductFrame3,
                                         columns=("Pid", "Product Name", "Price"),
                                         yscrollcommand=scrolly.set,
                                         xscrollcommand=scrollx.set)
        scrollx.pack(side=BOTTOM, fill=X)
        scrolly.pack(side=RIGHT, fill=Y)

        scrollx.config(command=self.ProductTable.xview)
        scrolly.config(command=self.ProductTable.yview)

        self.ProductTable.heading("Pid", text="Pid")
        self.ProductTable.heading("Product Name", text="Product Name")
        self.ProductTable.heading("Price", text="Price")

        self.ProductTable["show"] = "headings"

        self.ProductTable.column("Pid", width=70)
        self.ProductTable.column("Product Name", width=150)
        self.ProductTable.column("Price", width=100)

        self.ProductTable.pack(fill=BOTH, expand=True)
        self.ProductTable.bind("<ButtonRelease-1>", self.get_data)

        # ---------------- CUSTOMER FRAME ----------------
        self.var_name = StringVar()
        self.var_contact = StringVar()

        CustomerFrame = Frame(self.root, bd=4, relief=RIDGE, bg="white")
        CustomerFrame.place(x=420, y=110, width=530, height=70)

        Label(CustomerFrame, text="Customer Details", font=("goudy old style", 15),
              bg="lightgray").pack(side=TOP, fill=X)

        Label(CustomerFrame, text="Name", font=("times new roman", 15),
              bg="white").place(x=5, y=35)
        Entry(CustomerFrame, textvariable=self.var_name, font=("times new roman", 13),
              bg="lightyellow").place(x=80, y=35, width=180)

        Label(CustomerFrame, text="Contact No.", font=("times new roman", 15),
              bg="white").place(x=270, y=35)
        Entry(CustomerFrame, textvariable=self.var_contact, font=("times new roman", 13),
              bg="lightyellow").place(x=380, y=35, width=140)

        # ---------------- CART FRAME ----------------
        Cal_Cart_Frame = Frame(self.root, bd=4, relief=RIDGE, bg="white")
        Cal_Cart_Frame.place(x=420, y=190, width=530, height=350)

        cart_Frame = Frame(Cal_Cart_Frame, bd=5, relief=RIDGE)
        cart_Frame.place(x=80, y=5, width=400, height=340)

        self.cartTitle = Label(cart_Frame, text="Total Products: [0]",
                               font=("goudy old style", 18, "bold"), bg="lightgray")
        self.cartTitle.pack(side=TOP, fill=X)

        self.CartTable = ttk.Treeview(cart_Frame,
                                      columns=("Pid", "Product Name", "Price", "quantity"))
        self.CartTable.heading("Pid", text="Pid")
        self.CartTable.heading("Product Name", text="Product Name")
        self.CartTable.heading("Price", text="Price")
        self.CartTable.heading("quantity", text="Qty")
        self.CartTable["show"] = "headings"
        self.CartTable.pack(fill=BOTH, expand=1)
        self.CartTable.bind("<ButtonRelease-1>", self.get_data_cart)

        # ------------ VARIABLES ------------
        self.var_pname = StringVar()
        self.var_price = StringVar()
        self.var_qty = StringVar()
        self.var_pid = StringVar()

        # ADD / UPDATE PRODUCT WIDGETS
        Add_ProductWidgetsFrame = Frame(self.root, bd=2, relief=RIDGE, bg="white")
        Add_ProductWidgetsFrame.place(x=420, y=550, width=530, height=110)

        Label(Add_ProductWidgetsFrame, text="Product Name", font=("times new roman", 15),
              bg="white").place(x=5, y=5)
        Entry(Add_ProductWidgetsFrame, textvariable=self.var_pname,
              font=("times new roman", 15), bg="lightyellow", state='readonly').place(x=5, y=35, width=190)

        Label(Add_ProductWidgetsFrame, text="Price Per Qty", font=("times new roman", 15),
              bg="white").place(x=230, y=5)
        Entry(Add_ProductWidgetsFrame, textvariable=self.var_price,
              font=("times new roman", 15), bg="lightyellow", state='readonly').place(x=230, y=35, width=150)

        Label(Add_ProductWidgetsFrame, text="Quantity", font=("times new roman", 15),
              bg="white").place(x=390, y=5)
        Entry(Add_ProductWidgetsFrame, textvariable=self.var_qty,
              font=("times new roman", 15), bg="lightyellow").place(x=390, y=35, width=120)

        Button(Add_ProductWidgetsFrame, text="Clear", command=self.clear_cart,
               font=("times new roman", 15, "bold"), bg="lightgray").place(x=180, y=70, width=150, height=30)

        Button(Add_ProductWidgetsFrame, text="Add | Update", command=self.add_cart,
               font=("times new roman", 15, "bold"), bg="orange").place(x=340, y=70, width=180, height=30)

        # ---------------- BILLING AREA ----------------
        billFrame = Frame(self.root, bd=2, relief=RIDGE, bg='white')
        billFrame.place(x=953, y=110, width=410, height=410)

        Label(billFrame, text="Customer Area Bill", font=("goudy old style", 20, "bold"),
              bg="orange", fg="white").pack(side=TOP, fill=X)

        scrolly = Scrollbar(billFrame, orient=VERTICAL)
        scrolly.pack(side=RIGHT, fill=Y)

        self.txt_bill_area = Text(billFrame, yscrollcommand=scrolly.set)
        self.txt_bill_area.pack(fill=BOTH, expand=1)
        scrolly.config(command=self.txt_bill_area.yview)

        # Bill Buttons
        billMenuFrame = Frame(self.root, bd=2, relief=RIDGE, bg='white')
        billMenuFrame.place(x=953, y=520, width=410, height=140)

        self.lbl_amnt = Label(billMenuFrame, text='Bill Amount\n[0]',
                              font=("goudy old style", 15, "bold"),
                              bg="#3f51b5", fg="white")
        self.lbl_amnt.place(x=7, y=5, width=150, height=70)

        Button(billMenuFrame, text="Print", command=self.print_bill,
               font=("goudy old style", 15, "bold"), bg="#3f51b5", fg="white") \
            .place(x=2, y=80, width=120, height=50)

        Button(billMenuFrame, text="Clear All", command=self.clear_all,
               font=("goudy old style", 15, "bold"), bg="#8bc34a", fg="white") \
            .place(x=124, y=80, width=120, height=50)

        Button(billMenuFrame, text="Generate Bill", command=self.generate_bill,
               font=("goudy old style", 15, "bold"), bg="#607d8b", fg="white") \
            .place(x=246, y=80, width=160, height=50)

        # Send WhatsApp button
        Button(billMenuFrame, text="WhatsApp", command=self.send_whatsapp,
               font=("goudy old style", 15, "bold"), bg="#25D366", fg="white") \
            .place(x=246, y=10, width=160, height=50)

        # INITIAL DATA
        self.root.lift()
        self.root.focus_force()
        self.show()
        self.update_date_time()

    # ----------------- MESSAGE BOX (attached to THIS window) -----------------
    def msg(self, kind, title, message):
        result = getattr(messagebox, kind)(title, message, parent=self.root)
        self.root.lift()
        self.root.focus_force()
        return result

    # ----------------- DATABASE FUNCTIONS -----------------
    def show(self):
        try:
            con = pymysql.connect(host="localhost", user="root",
                                  password="123456", database="cafe_system")
            cur = con.cursor()
            cur.execute("SELECT product_id, product_name, price FROM products")
            rows = cur.fetchall()
            self.ProductTable.delete(*self.ProductTable.get_children())
            for row in rows:
                self.ProductTable.insert('', 'end', values=row)
            con.close()
        except Exception as ex:
            self.msg("showerror", "Error", f"Database Error: {str(ex)}")

    def search(self):
        try:
            if self.var_search.get() == "":
                self.msg("showerror", "Error", "Enter product name to search")
                return

            con = pymysql.connect(host="localhost", user="root",
                                  password="123456", database="cafe_system")
            cur = con.cursor()
            cur.execute("SELECT product_id, product_name, price FROM products WHERE product_name LIKE %s",
                        ("%" + self.var_search.get() + "%",))
            rows = cur.fetchall()

            self.ProductTable.delete(*self.ProductTable.get_children())
            for row in rows:
                self.ProductTable.insert('', 'end', values=row)

            con.close()

            if len(rows) == 0:
                self.msg("showinfo", "Info", "No product found")

        except Exception as ex:
            self.msg("showerror", "Error", f"Database Error: {str(ex)}")

    # ----------------- GET SELECTED PRODUCT -----------------
    def get_data(self, ev):
        selected = self.ProductTable.focus()
        content = self.ProductTable.item(selected)
        row = content['values']
        if row:
            self.var_pid.set(row[0])
            self.var_pname.set(row[1])
            self.var_price.set(row[2])
            self.var_qty.set('1')

    # GET SELECTED CART ITEM
    def get_data_cart(self, ev):
        selected = self.CartTable.focus()
        content = self.CartTable.item(selected)
        row = content['values']
        if row:
            self.var_pid.set(row[0])
            self.var_pname.set(row[1])
            self.var_price.set(row[2])
            self.var_qty.set(row[3])

    # ----------------- CART FUNCTIONS -----------------
    def add_cart(self):
        if self.var_pid.get() == '':
            self.msg("showerror", 'Error', "Select a product first")
            return
        if self.var_qty.get() == '':
            self.msg("showerror", 'Error', "Enter quantity")
            return

        qty = self.var_qty.get()
        if not qty.isdigit() or int(qty) <= 0:
            self.msg("showerror", 'Error', "Invalid quantity")
            return

        cart_data = (
            self.var_pid.get(),
            self.var_pname.get(),
            self.var_price.get(),
            qty
        )

        # Check if product already in cart
        present = False
        index_ = 0
        for item in self.cart_list:
            if str(self.var_pid.get()) == str(item[0]):
                present = True
                break
            index_ += 1

        if present:
            op = self.msg("askyesno", "Confirm", "Product already in cart.\nUpdate quantity?")
            if op:
                self.cart_list[index_] = cart_data
        else:
            self.cart_list.append(cart_data)

        self.show_cart()
        self.bill_updates()

    def show_cart(self):
        self.CartTable.delete(*self.CartTable.get_children())
        for row in self.cart_list:
            self.CartTable.insert('', 'end', values=row)

    def bill_updates(self):
        self.bill_amnt = 0
        for item in self.cart_list:
            self.bill_amnt += float(item[2]) * int(item[3])

        self.lbl_amnt.config(text=f"Bill Amount\n{self.bill_amnt}")
        self.cartTitle.config(text=f"Total Products: [{len(self.cart_list)}]")

    # ----------------- VALIDATION -----------------
    def validate_contact(self):
        contact_number = self.var_contact.get()
        if not re.match(r'^[0-9]{10}$', contact_number):
            self.msg("showerror", "Error", "Contact must be 10 digits")
            return False
        return True

    def validate_name(self):
        name = self.var_name.get()
        if not re.match(r'^[A-Za-z ]+$', name):
            self.msg("showerror", "Error", "Name must contain only letters and spaces")
            return False
        return True

    # ----------------- BILL GENERATION -----------------
    def generate_bill(self):
        if self.var_name.get() == '' or self.var_contact.get() == '':
            self.msg("showerror", "Error", "Customer details required")
            return

        if not self.validate_name() or not self.validate_contact():
            return

        if len(self.cart_list) == 0:
            self.msg("showerror", "Error", "Cart is empty")
            return

        # Generate bill
        self.bill_top()
        self.bill_middle()
        self.bill_bottom()

        # Save bill
        filename = f"bill/{self.invoice}.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(self.txt_bill_area.get("1.0", END))

        self.chk_print = 1

        self.root.update_idletasks()  # bill appears first

        self.msg("showinfo", "Success", "Bill generated successfully!")

    def bill_top(self):
        self.invoice = int(time.strftime("%H%M%S")) + int(time.strftime("%d%m%Y"))
        bill_top = f"""\n
\tGreen Grape Cafe
\tPhone No: 79059*****, Mumbai-226026
{"=" * 47}
Customer Name: {self.var_name.get()}
Contact No: {self.var_contact.get()}
Bill No: {self.invoice}\tDate: {time.strftime('%d/%m/%Y')}
{"=" * 47}
Product Name\t\tQty\tPrice
{"=" * 47}
"""
        self.txt_bill_area.delete("1.0", END)
        self.txt_bill_area.insert("1.0", bill_top)

    def bill_middle(self):
        for item in self.cart_list:
            name = item[1]
            qty = item[3]
            price = float(item[2]) * int(item[3])
            self.txt_bill_area.insert(END, f"\n{name}\t\t{qty}\tRs.{price}")

    def bill_bottom(self):
        bill_bottom = f"""\n
\n{"=" * 47}
Total Bill Amount:\t\tRs.{self.bill_amnt}
{"=" * 47}
"""
        self.txt_bill_area.insert(END, bill_bottom)

    # ----------------- CLEAR FUNCTIONS -----------------
    def clear_cart(self):
        self.var_pid.set('')
        self.var_pname.set('')
        self.var_price.set('')
        self.var_qty.set('')

    def clear_all(self):
        self.cart_list.clear()
        self.clear_cart()
        self.var_name.set('')
        self.var_contact.set('')
        self.var_search.set('')
        self.txt_bill_area.delete('1.0', END)
        self.cartTitle.config(text="Total Products: [0]")
        self.bill_amnt = 0
        self.chk_print = 0
        self.show()
        self.show_cart()
        self.lbl_amnt.config(text="Bill Amount\n[0]")

    # ----------------- PRINT FUNCTION -----------------
    def print_bill(self):
        if self.chk_print == 0:
            self.msg("showerror", "Error", "Please generate bill first")
            return
        filename = f"bill/{self.invoice}.txt"
        os.startfile(filename, "print")

    # ----------------- SEND WHATSAPP FUNCTION -----------------
    def send_whatsapp(self):
        if self.chk_print == 0:
            self.msg("showerror", "Error", "Please generate bill first")
            return

        if not self.validate_contact():
            return

        number = "91" + self.var_contact.get()  # country code + 10 digits, no +

        lines = [
            "*Green Grape Cafe*",
            f"Customer: {self.var_name.get()}",
            f"Bill No: {self.invoice}",
            f"Date: {time.strftime('%d/%m/%Y')}",
            "-----------------------",
        ]
        for item in self.cart_list:
            total = float(item[2]) * int(item[3])
            lines.append(f"{item[1]} x {item[3]} = Rs.{total}")
        lines.append("-----------------------")
        lines.append(f"*Total: Rs.{self.bill_amnt}*")
        lines.append("Thank you for visiting! Visit again.")

        message = "\n".join(lines)
        url = f"https://wa.me/{number}?text={quote(message)}"
        webbrowser.open(url)

    # ----------------- CLOCK -----------------
    def update_date_time(self):
        time_string = time.strftime("%H:%M:%S")
        date_string = time.strftime("%d-%m-%Y")
        self.lbl_clock.config(
            text=f"Welcome to Green Grape Cafe \t\t Date: {date_string}\t\t Time: {time_string}")
        self.lbl_clock.after(1000, self.update_date_time)


# ----------------- MAIN -----------------
if __name__ == "__main__":
    root = Tk()
    obj = billClass(root)
    root.mainloop()
