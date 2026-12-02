from tkinter import *
from tkinter import ttk, messagebox
import pymysql
from tkcalendar import DateEntry
from datetime import datetime
class customerClass:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1100x500+220+130")
        self.root.title("Cafe Management System")
        self.root.config(bg="white")
        self.root.focus_force()
        # All Variables##
        self.var_searchby = StringVar()
        self.var_searchtxt = StringVar()
        self.var_cid = StringVar()
        self.var_Name = StringVar()
        self.var_Date = StringVar()
        self.var_Products = StringVar()
        self.var_Price = StringVar()
        self.var_Quantity = StringVar()
        self.var_cid.set(self.generate_cid())# Automatically set the Customer ID
        # SearchFrame #
        SearchFrame = LabelFrame(self.root, text="Search Customer", font=("goudy old style", 12, "bold"), bd=2, relief=RIDGE, bg="white")
        SearchFrame.place(x=250, y=20, width=600, height=70)
        # options #
        cmb_search = ttk.Combobox(SearchFrame, textvariable=self.var_searchby, values=("Select", "cid", "name", "date"), state='readonly', justify=CENTER, font=("goudy old style", 15))
        cmb_search.place(x=10, y=10, width=180)
        cmb_search.current(0)
        txt_search = Entry(SearchFrame, textvariable=self.var_searchtxt, font=("goudy old style", 15), bg="lightyellow").place(x=200, y=10)
        txt_search = Button(SearchFrame, text="Search", command=self.search, font=("goudy old style", 15), bg="#4caf50", fg="white", cursor="hand2").place(x=410, y=9, width=150, height=30)
        # title#
        title = Label(self.root, text="Customer Details", font=("goudy old style", 15), bg="#0f4d7d", fg="white").place(x=50, y=100, width=1000)
        # content #
        lbl_cid = Label(self.root, text="Customer ID", font=("goudy old style", 15), bg="white").place(x=40, y=150)
        txt_cid = Entry(self.root, textvariable=self.var_cid, font=("goudy old style", 15), bg="lightyellow", state="readonly")  # Set state to readonly so it's not editable
        txt_cid.place(x=150, y=150, width=180)
        lbl_Name = Label(self.root, text="Name", font=("goudy old style", 15), bg="white").place(x=350, y=150)
        lbl_Date = Label(self.root, text="Date", font=("goudy old style", 15), bg="white").place(x=750, y=150)
        # Add validation to the Name field to only accept alphabetic characters
        validate_name = self.root.register(self.validate_name)  # Register the validation function
        txt_name = Entry(self.root, textvariable=self.var_Name, font=("goudy old style", 15), bg="lightyellow", validate="key", validatecommand=(validate_name, '%P'))
        txt_name.place(x=500, y=150, width=180)
        txt_Date = DateEntry(self.root, textvariable=self.var_Date, font=("goudy old style", 15),background="darkblue", foreground="white", borderwidth=2, date_pattern="dd/mm/yyyy")
        txt_Date.place(x=850, y=150, width=180)
        lbl_product = Label(self.root, text="Product", font=("goudy old style", 15), bg="white").place(x=50, y=190)
        lbl_price = Label(self.root, text="Price", font=("goudy old style", 15), bg="white").place(x=350, y=190)
        lbl_quantity = Label(self.root, text="Quantity", font=("goudy old style", 15), bg="white").place(x=750, y=190)
        # Product Dropdown
        self.products_dropdown = ttk.Combobox(self.root, textvariable=self.var_Products, font=("goudy old style", 15), state="readonly", values=[])
        self.products_dropdown.place(x=150, y=190, width=180)
        self.products_dropdown.bind("<<ComboboxSelected>>", self.update_price)
        txt_price = Entry(self.root, textvariable=self.var_Price, font=("goudy old style", 15), bg="lightyellow", state="readonly").place(x=500, y=190, width=180)
        txt_quantity = Entry(self.root, textvariable=self.var_Quantity, font=("goudy old style", 15), bg="lightyellow").place(x=850, y=190, width=180)
        # Load products into the dropdown
        self.load_products()
        # Buttons #
        btn_add = Button(self.root, text="Save", command=self.add, font=("goudy old style", 15), bg="#4caf50", fg="white", cursor="hand2").place(x=500, y=305, width=110, height=28)
        btn_update = Button(self.root, text="Update", command=self.update, font=("goudy old style", 15), bg="#4caf50", fg="white", cursor="hand2").place(x=620, y=305, width=110, height=28)
        btn_delete = Button(self.root, text="Delete", command=self.delete, font=("goudy old style", 15), bg="#4caf50", fg="white", cursor="hand2").place(x=740, y=305, width=110, height=28)
        btn_clear = Button(self.root, text="Clear", command=self.clear, font=("goudy old style", 15), bg="#4caf50", fg="white", cursor="hand2").place(x=860, y=305, width=110, height=28)
        # Customer Details
        cid_frame = Frame(self.root, bd=3, relief=RIDGE)
        cid_frame.place(x=0, y=350, relwidth=1, height=150)
        scrolly = Scrollbar(cid_frame, orient=VERTICAL)
        scrollx = Scrollbar(cid_frame, orient=HORIZONTAL)
        self.CustomerTable = ttk.Treeview(cid_frame, columns=("cid", "name", "date", "product", "price", "quantity"), yscrollcommand=scrolly.set, xscrollcommand=scrollx.set)
        scrollx.pack(side=BOTTOM, fill=X)
        scrolly.pack(side=RIGHT, fill=Y)
        scrollx.config(command=self.CustomerTable.xview)
        scrolly.config(command=self.CustomerTable.yview)
        self.CustomerTable.heading("cid", text="Customer ID")
        self.CustomerTable.heading("name", text="Name")
        self.CustomerTable.heading("date", text="Date")
        self.CustomerTable.heading("product", text="Product")
        self.CustomerTable.heading("price", text="Price")
        self.CustomerTable.heading("quantity", text="Quantity")
        self.CustomerTable["show"] = "headings"
        self.CustomerTable.column("cid", width=90)
        self.CustomerTable.column("name", width=90)
        self.CustomerTable.column("date", width=90)
        self.CustomerTable.column("product", width=90)
        self.CustomerTable.column("price", width=90)
        self.CustomerTable.column("quantity", width=90)
        self.CustomerTable.pack(fill=BOTH, expand=1)
        self.CustomerTable.bind("<ButtonRelease-1>", self.get_data)

        self.show()
    def validate_name(self, input_value):
        """Allow only alphabetic characters in the Name field."""
        if input_value.isalpha() or input_value == "":  # Allow letters and empty string
            return True
        else:
            messagebox.showwarning("Invalid Input", "Name can only contain letters.", parent=self.root)
            return False
        
    def load_products(self):
        """Load products and their prices into the dropdown."""
        con = self.connect_db()
        if con:
            try:
                cur = con.cursor()
                cur.execute("SELECT product_name FROM products")  # Ensure table name matches
                products = cur.fetchall()
                if products:
                    product_list = [product[0] for product in products]
                    self.products_dropdown['values'] = product_list
                else:
                    messagebox.showinfo("Info", "No products found in the database.")
            except Exception as e:
                messagebox.showerror("Error", f"Error loading products: {str(e)}")
            finally:
                con.close()

    def update_price(self, event):
        """Update the price field when a product is selected."""
        selected_product = self.var_Products.get().strip()  # Get the selected product and remove extra spaces
        if not selected_product:
            messagebox.showwarning("Select a Product", "Please select a valid product.")
            return
        con = self.connect_db()  # Establish database connection
        if con:
            try:
                cur = con.cursor()
                cur.execute("SELECT price FROM products WHERE product_name=%s", (selected_product,))
                result = cur.fetchone()
                if result:
                    self.var_Price.set(result[0])  # Set the price field based on selected product
                else:
                    messagebox.showwarning("Product Not Found", f"Price for '{selected_product}' not found.")
            except Exception as e:
                messagebox.showerror("Error", f"Error fetching price: {str(e)}")
            finally:
                con.close()

    def connect_db(self):
        """Establish connection to the MySQL database."""
        try:
            con = pymysql.connect(host="localhost", user="root", password="123456", database="cafe_system")
            return con
        except pymysql.MySQLError as e:
            messagebox.showerror("Error", f"Database connection error: {e}")
            return None

    def generate_cid(self):
        """Generate a new customer ID."""
        con = self.connect_db()
        if con:
            try:
                cur = con.cursor()
                cur.execute("SELECT MAX(cid) FROM customer")  # Get the highest customer ID
                result = cur.fetchone()
                if result[0] is None:
                    return "1"  # If no customers exist, return "1"
                else:
                    return str(int(result[0]) + 1)  # Increment the last ID
            except Exception as e:
                messagebox.showerror("Error", f"Error generating customer ID: {str(e)}")
            finally:
                con.close()
        return "1"

    def add(self):
        """Save new customer details."""
        con = self.connect_db()
        if con:
            try:
                if not self.var_Name.get():
                    messagebox.showerror("Error", "Name is required", parent=self.root)
                else:
                    customer_id = self.generate_cid()  # Generate customer ID here
                    self.var_cid.set(customer_id)
                    # Convert the date to the correct format (YYYY-MM-DD)
                    date_str = self.var_Date.get()  # Get the date from the DateEntry widget
                    try:
                        # Attempt to parse the date to the correct format (DD/MM/YYYY)
                        date_obj = datetime.strptime(date_str, "%d/%m/%Y")  # Parse using the DD/MM/YYYY format
                        formatted_date = date_obj.strftime("%Y-%m-%d")  # Convert to YYYY-MM-DD format
                    except ValueError:
                        messagebox.showerror("Error", "Invalid date format. Please use DD/MM/YYYY.", parent=self.root)
                        return
                    # Insert the data into the database
                    cur = con.cursor()
                    cur.execute("INSERT INTO customer (cid, name, date, product, price, quantity) VALUES (%s, %s, %s, %s, %s, %s)",
                                (customer_id, self.var_Name.get(), formatted_date, self.var_Products.get(), self.var_Price.get(), self.var_Quantity.get()))
                    con.commit()
                    messagebox.showinfo("Success", "Customer Added Successfully", parent=self.root)
                    self.clear()  # Clear the form after saving
            except Exception as e:
                messagebox.showerror("Error", f"Error saving data: {str(e)}", parent=self.root)
            finally:
                con.close()
                
    def show(self):
        """Display all customers in the table."""
        con = self.connect_db()
        if con:
            try:
                cur = con.cursor()
                cur.execute("SELECT * FROM customer")
                rows = cur.fetchall()
                self.CustomerTable.delete(*self.CustomerTable.get_children())
                for row in rows:
                    self.CustomerTable.insert('', END, values=row)
            except Exception as e:
                messagebox.showerror("Error", f"Error fetching data: {str(e)}", parent=self.root)
            finally:
                con.close()

    def search(self):
        """Search for a customer based on selected criteria."""
        con = self.connect_db()
        if con:
            try:
                search_by = self.var_searchby.get()  # Get the search criteria
                search_term = self.var_searchtxt.get()  # Get the search term entered by the user
                 # Check if search criteria and term are provided
                if search_by == "Select":
                    messagebox.showerror("Error", "Please select a search criteria", parent=self.root)
                    return
                if search_term == "":
                    messagebox.showerror("Error", "Please enter a search term", parent=self.root)
                    return
                if search_by == "cid":
                    cur = con.cursor()
                    cur.execute("SELECT * FROM customer WHERE cid = %s", (search_term,))
                elif search_by == "name":
                    cur = con.cursor()
                    cur.execute("SELECT * FROM customer WHERE name LIKE %s", ('%' + search_term + '%',))
                elif search_by == "date":
                    cur = con.cursor()
                    cur.execute("SELECT * FROM customer WHERE date = %s", (search_term,))
                rows = cur.fetchall()
                if rows:
                    self.CustomerTable.delete(*self.CustomerTable.get_children())
                    for row in rows:
                        self.CustomerTable.insert('', 'end', values=row)
                else:
                    messagebox.showinfo("No Results", "No records found for the given search criteria.", parent=self.root)

            except Exception as e:
                messagebox.showerror("Error", f"Error searching: {str(e)}", parent=self.root)
            finally:
                con.close()

    def get_data(self, ev):
        """Get the selected customer data."""
        f = self.CustomerTable.focus()
        content = self.CustomerTable.item(f)
        # Check if the row contains data
        if content['values']:  # Ensure 'values' is not empty
            row = content['values']
            # Now we can safely access the row data
            self.var_cid.set(row[0])
            self.var_Name.set(row[1])
            self.var_Date.set(row[2])
            self.var_Products.set(row[3])
            self.var_Price.set(row[4])
            self.var_Quantity.set(row[5])
        else:
            messagebox.showwarning("Selection Error", "No data selected. Please select a valid customer record.", parent=self.root)

    def update(self):
        """Update customer details."""
        con = self.connect_db()
        if con:
            try:
                if not self.var_cid.get():
                    messagebox.showerror("Error", "Select a customer to update", parent=self.root)
                else:
                    cur = con.cursor()
                    cur.execute("UPDATE customer SET name=%s, date=%s, product=%s, price=%s, quantity=%s WHERE cid=%s",
                                (self.var_Name.get(), self.var_Date.get(), self.var_Products.get(), self.var_Price.get(), self.var_Quantity.get(), self.var_cid.get()))
                    con.commit()
                    messagebox.showinfo("Success", "Customer Updated Successfully", parent=self.root)
                    self.clear()
                    self.show()
            except Exception as e:
                messagebox.showerror("Error", f"Error updating data: {str(e)}", parent=self.root)
            finally:
                con.close()

    def delete(self):
        """Delete customer details."""
        con = self.connect_db()
        if con:
            try:
                if not self.var_cid.get():
                    messagebox.showerror("Error", "Select a customer to delete", parent=self.root)
                else:
                    confirmation = messagebox.askyesno("Delete", "Are you sure you want to delete this customer?", parent=self.root)
                    if confirmation:
                        cur = con.cursor()
                        cur.execute("DELETE FROM customer WHERE cid=%s", (self.var_cid.get(),))
                        con.commit()
                        messagebox.showinfo("Success", "Customer Deleted Successfully", parent=self.root)
                        self.clear()
                        self.show()
            except Exception as e:
                messagebox.showerror("Error", f"Error deleting data: {str(e)}", parent=self.root)
            finally:
                con.close()

    def clear(self):
        """Clear all fields."""
        self.var_cid.set("")
        self.var_Name.set("")
        self.var_Date.set("")
        self.var_Products.set("")
        self.var_Price.set("")
        self.var_Quantity.set("")
        self.show()
        
if __name__ == "__main__":
    root = Tk()
    obj = customerClass(root)
    root.mainloop()
