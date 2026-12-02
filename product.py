from tkinter import *
from tkinter import ttk, messagebox
import pymysql
import re
class productClass:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1100x500+220+130")
        self.root.title("Cafe Management System")
        self.root.config(bg="white")
        self.root.focus_force()
        #variables
        self.var_pname = StringVar()
        self.var_price = StringVar()
        self.var_pid = StringVar()
        self.var_searchtxt = StringVar()
        self.var_searchby = StringVar()
        # Frame
        product_Frame = Frame(self.root, bd=2, relief=RIDGE, bg="white")
        product_Frame.place(x=10, y=10, width=450, height=480)
        #title
        title = Label(product_Frame, text="Product Details", font=("goudy old style", 18), bg="#0f4d7d", fg="white").pack(side=TOP, fill=X)
        # Labels and Entry widgets
        lbl_product_name = Label(product_Frame, text="Product Name", font=("goudy old style", 18), bg="white").place(x=30, y=160)
        lbl_price = Label(product_Frame, text="Price", font=("goudy old style", 18), bg="white").place(x=30, y=210)
        # Entry fields
        txt_Name = Entry(product_Frame, textvariable=self.var_pname, font=("goudy old style", 15), bg="lightyellow").place(x=190, y=160, width=200)
        txt_price = Entry(product_Frame, textvariable=self.var_price, font=("goudy old style", 15), bg="lightyellow").place(x=190, y=210, width=200)
        # Buttons
        add_btn = Button(self.root, text="Save", command=self.add, font=("goudy old style", 15), bg="#4caf50", fg="white", cursor="hand2").place(x=10, y=400, width=100, height=40)
        btn_update = Button(self.root, text="Update", command=self.update, font=("goudy old style", 15), bg="#4caf50", fg="white", cursor="hand2").place(x=120, y=400, width=100, height=40)
        btn_delete = Button(self.root, text="Delete", command=self.delete, font=("goudy old style", 15), bg="#4caf50", fg="white", cursor="hand2").place(x=230, y=400, width=100, height=40)
        btn_clear = Button(self.root, text="Clear", command=self.clear, font=("goudy old style", 15), bg="#4caf50", fg="white", cursor="hand2").place(x=340, y=400, width=100, height=40)
       # Search Frame
        SearchFrame = LabelFrame(self.root, text="Search Product", font=("goudy old style", 12, "bold"), bd=2, relief=RIDGE, bg="white")
        SearchFrame.place(x=480, y=10, width=600, height=80)
        cmb_search = ttk.Combobox(SearchFrame, textvariable=self.var_searchby, values=("Select", "Product Name", "Price"), state='readonly', justify=CENTER, font=("goudy old style", 15))
        cmb_search.place(x=10, y=10, width=180)
        cmb_search.current(0)
        txt_search = Entry(SearchFrame, textvariable=self.var_searchtxt, font=("goudy old style", 15), bg="lightyellow").place(x=200, y=10)
        search_btn = Button(SearchFrame, text="Search", command=self.search, font=("goudy old style", 15), bg="#4caf50", fg="white", cursor="hand2").place(x=410, y=9, width=150, height=30)
       # Product Table Frame
        product_frame = Frame(self.root, bd=3, relief=RIDGE)
        product_frame.place(x=480, y=100, width=600, height=390)
        scrolly = Scrollbar(product_frame, orient=VERTICAL)
        scrollx = Scrollbar(product_frame, orient=HORIZONTAL)
        self.ProductTable = ttk.Treeview(product_frame, columns=("Pid", "Product Name", "Price"), yscrollcommand=scrolly.set, xscrollcommand=scrollx.set)
        scrollx.pack(side=BOTTOM, fill=X)
        scrolly.pack(side=RIGHT, fill=Y)
        scrollx.config(command=self.ProductTable.xview)
        scrolly.config(command=self.ProductTable.yview)
        self.ProductTable.heading("Pid", text="Pid")
        self.ProductTable.heading("Product Name", text="Product Name")
        self.ProductTable.heading("Price", text="Price")
        self.ProductTable["show"] = "headings"
        self.ProductTable.column("Pid", width=90)
        self.ProductTable.column("Product Name", width=100)
        self.ProductTable.column("Price", width=100)
        self.ProductTable.pack(fill=BOTH, expand=1)
        self.ProductTable.bind("<ButtonRelease-1>", self.get_data)
        self.show()

    def validate_name(self, name):
        if not re.match(r"^[A-Za-z\s]+$", name):  # Use raw string to prevent escape sequence warning
            messagebox.showerror("Error", "Product Name must only contain alphabets", parent=self.root)
            return False
        return True

    def validate_price(self, price):
        if not re.match(r"^\d+(\.\d{1,2})?$", price):  # Ensures the price is a valid number (with optional 2 decimals)
            messagebox.showerror("Error", "Price must be a valid number", parent=self.root)
            return False
        return True

    def show(self):
        con = pymysql.connect(host="localhost", user="root", password="123456", database="cafe_system")
        cur = con.cursor()
        try:
            cur.execute("SELECT * FROM products")  # Ensure correct table name
            rows = cur.fetchall()
            self.ProductTable.delete(*self.ProductTable.get_children())  # Clear previous data
            for row in rows:
                # Ensure correct column mapping: product_id is row[0], product_name is row[1], and price is row[2]
                self.ProductTable.insert('', 'end', values=(row[0], row[1], row[2]))  # (product_id, product_name, price)
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
            
    def add(self):
        con = pymysql.connect(host="localhost", user="root", password="123456", database="cafe_system")
        cur = con.cursor()
        try:
            if self.var_pname.get() == "" or self.var_price.get() == "":
                messagebox.showerror("Error", "All fields are required", parent=self.root)
            else:
                if not self.validate_name(self.var_pname.get()):  # Validate product name
                    return
                if not self.validate_price(self.var_price.get()):  # Validate price
                    return
                cur.execute("SELECT * FROM products WHERE product_name=%s", (self.var_pname.get(),))
                row = cur.fetchone()
                if row is not None:
                    messagebox.showerror("Error", "Product already present, try a different one", parent=self.root)
                else:
                    # Insert the data into the correct table
                    cur.execute("INSERT INTO products (product_name, price) VALUES (%s, %s)", (
                        self.var_pname.get(),
                        self.var_price.get(),
                    ))
                    con.commit()
                    messagebox.showinfo("Success", "Product added successfully", parent=self.root)
                    self.show()  # Refresh the table view
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
    
    def get_data(self, ev):
        f = self.ProductTable.focus()  # Get the focused item
        content = self.ProductTable.item(f)  # Get item details (values)
        row = content['values']  # Extract values (Product ID, Name, Price)
        print(f"Selected row: {row}")  #
        if len(row) > 0:  # Ensure there is data in the row before accessing it
            self.var_pid.set(row[0])  # Product ID
            self.var_pname.set(row[1])  # Product Name
            self.var_price.set(row[2])  # Price
        else:
            messagebox.showerror("Error", "No data selected or available", parent=self.root)

    def update(self):
        con = pymysql.connect(host="localhost", user="root", password="123456", database="cafe_system")
        cur = con.cursor()
        try:
            if self.var_pid.get() == "":
                messagebox.showerror("Error", "Please select a product from the list", parent=self.root)
            else:
                if not self.validate_name(self.var_pname.get()):  # Validate product name
                    return
                if not self.validate_price(self.var_price.get()):  # Validate price
                    return
                # Change the table name to `products`
                cur.execute("SELECT * FROM products WHERE product_id=%s", (self.var_pid.get(),))
                row = cur.fetchone()
                if row is None:
                    messagebox.showerror("Error", "Invalid Product", parent=self.root)
                else:
                    cur.execute("UPDATE products SET product_name=%s, price=%s WHERE product_id=%s", (
                        self.var_pname.get(),
                        self.var_price.get(),
                        self.var_pid.get()
                    ))
                    con.commit()
                    messagebox.showinfo("Success", "Product updated successfully", parent=self.root)
                    self.show()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
            
    def delete(self):
        con = pymysql.connect(host="localhost", user="root", password="123456", database="cafe_system")
        cur = con.cursor()
        try:
            if self.var_pid.get() == "":
                messagebox.showerror("Error", "Select product from the list", parent=self.root)
            else:
                # Check if the product exists
                cur.execute("SELECT * FROM products WHERE product_id=%s", (self.var_pid.get(),))
                row = cur.fetchone()
                if row is None:
                    messagebox.showerror("Error", "Invalid Product", parent=self.root)
                else:
                    # Confirm before deleting
                    op = messagebox.askyesno("Confirm", "Do you really want to delete this product?", parent=self.root)
                    if op == True:
                        cur.execute("DELETE FROM products WHERE product_id=%s", (self.var_pid.get(),))
                        con.commit()
                        messagebox.showinfo("Delete", "Product deleted successfully", parent=self.root)
                        
                        # After deleting the product, check if the table is empty
                        cur.execute("SELECT COUNT(*) FROM products")
                        row_count = cur.fetchone()[0]
                        if row_count == 0:  # If no products remain, reset the auto_increment to 1
                            cur.execute("ALTER TABLE products AUTO_INCREMENT = 1")
                            con.commit()
                        
                        self.clear()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
    def clear(self):
        self.var_pname.set("")
        self.var_price.set("")
        self.var_pid.set("")
        self.var_searchtxt.set("")
        self.var_searchby.set("Select")
        self.show()

    def search(self):
        con = pymysql.connect(host="localhost", user="root", password="123456", database="cafe_system")
        cur = con.cursor()
        try:
            if self.var_searchby.get() == "Select":
                messagebox.showerror("Error", "Select Search By Option", parent=self.root)
            elif self.var_searchtxt.get() == "":
                messagebox.showerror("Error", "Search input should be required", parent=self.root)
            else:
                search_term = self.var_searchtxt.get()  # Get the raw search term
                if self.var_searchby.get() == "Product Name":
                    # For searching by product name
                    search_term = "%" + search_term.lower() + "%"  # Make it case-insensitive
                    cur.execute("SELECT * FROM products WHERE product_name LIKE %s", (search_term,))
                elif self.var_searchby.get() == "Price":
                    # For searching by price (convert to float)
                    try:
                        search_term = float(search_term)  # Convert to float for price comparison
                        cur.execute("SELECT * FROM products WHERE price = %s", (search_term,))
                    except ValueError:
                        messagebox.showerror("Error", "Invalid price format", parent=self.root)
                        return
                rows = cur.fetchall()
                if rows:
                    self.ProductTable.delete(*self.ProductTable.get_children())
                    for row in rows:
                        self.ProductTable.insert('', 'end', values=row)
                else:
                    messagebox.showerror("Error", "No record found", parent=self.root)
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)

if __name__ == "__main__":
    root = Tk()
    obj = productClass(root)
    root.mainloop()
