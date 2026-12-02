import os
import json
import re
from tkinter import *
from tkinter import messagebox
from tkinter import ttk
from datetime import datetime


class SaleClass:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1100x600+220+130")
        self.root.config(bg="white")
        self.root.focus_force()

        # variables
        self.sales = None
        self.list_Box = None
        self.billArea = None
        self.sorting_combobox = None
        self.date_combobox = None
        self.tree = None
        self.daily_sales_label = None
        self.searchEntry = None
        self.bill_folder = "bill"  # Folder where the billing files are stored (make sure this folder exists)
        self.sales_data = []  # Store sales data
        self.dates = set()  # Store unique dates for combobox
        self.processed_files = set()  # To track processed files and avoid duplicates
        self.data_file = 'sales_data.json'  # File to store sales data

        # Load the sales data from the JSON file if it exists
        self.load_sales_data()

    # ----------------- MESSAGE BOX (attached to THIS window) -----------------
    def msg(self, kind, title, message):
        result = getattr(messagebox, kind)(title, message, parent=self.root)
        self.root.lift()
        self.root.focus_force()
        return result

    def clean_up_invalid_dates(self):
        """Clean up the dates set to remove those not in the sales data."""
        valid_dates = set(row[3] for row in self.sales_data)
        invalid_dates = self.dates - valid_dates
        if invalid_dates:
            print(f"Removing invalid dates: {invalid_dates}")  # Debugging
            self.dates -= invalid_dates
        self.update_date_combobox()

    def process_bill(self, content, file_name):
        """Process the bill content and return structured data."""
        lines = content.splitlines()
        data = []
        for line in lines:
            match = re.match(r"([\w\s]+)\s+(\d+)\s+Rs\.(\d+\.\d{1,2})", line.strip())
            if match:
                product_name = match.group(1).strip()
                quantity = int(match.group(2))
                total_sales = float(match.group(3))
                bill_date = self.extract_date_from_content(content)
                print(f"Product: {product_name}, Quantity: {quantity}, Sales: {total_sales}, Date: {bill_date}")
                data.append([product_name, quantity, total_sales, bill_date])
                if bill_date:
                    self.dates.add(bill_date)
        return data

    def billArea_insert(self, event=None):
        """Display the content of the selected bill in the Text widget and process the bill."""
        row_index = self.list_Box.curselection()
        if len(row_index) > 0:
            file_name = self.list_Box.get(row_index)
            file_path = os.path.join(self.bill_folder, file_name)
            try:
                with open(file_path, 'r', encoding="utf-8") as file:
                    file_content = file.read()
                    self.billArea.delete(1.0, END)
                    self.billArea.insert(END, file_content)

                    if file_name not in self.processed_files:
                        some_data = self.process_bill(file_content, file_name)
                        if some_data:
                            self.sales_data.extend(some_data)
                            self.processed_files.add(file_name)
                            self.save_sales_data()
                            self.clean_up_invalid_dates()
            except FileNotFoundError:
                self.msg("showerror", "Error", f"The bill file '{file_name}' was not found.")
            except Exception as e:
                self.msg("showerror", "Error", str(e))

    def load_sales_data(self):
        """Load sales data from a JSON file."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as file:
                    data = json.load(file)
                    self.sales_data = data.get('sales_data', [])
                    self.dates = set(data.get('dates', []))
                    self.processed_files = set(data.get('processed_files', []))
                    print(f"Sales Data Loaded: {self.sales_data}")
                    print(f"Dates Loaded: {self.dates}")
                    print(f"Processed Files Loaded: {self.processed_files}")
                self.clean_up_invalid_dates()
            except Exception as e:
                self.msg("showerror", "Error", f"Failed to load sales data: {e}")
                self.sales_data = []
                self.dates = set()
                self.processed_files = set()
        else:
            self.msg("showinfo", "No data", "No sales data found. Starting fresh.")
            self.sales_data = []
            self.dates = set()
            self.processed_files = set()

    def save_sales_data(self):
        """Save sales data to a JSON file."""
        data = {
            'sales_data': self.sales_data,
            'dates': list(self.dates),
            'processed_files': list(self.processed_files)
        }
        try:
            with open(self.data_file, 'w') as file:
                json.dump(data, file, indent=4)
        except Exception as e:
            self.msg("showerror", "Error", f"Failed to save sales data: {e}")

    # ----------------- BILL LIST (oldest on top, LATEST at the bottom) -----------------
    def get_sorted_bills(self):
        """Return bill files sorted by creation/modified time: oldest first, newest last."""
        files = [f for f in os.listdir(self.bill_folder) if f.endswith('.txt')]
        files.sort(key=lambda f: (os.path.getmtime(os.path.join(self.bill_folder, f)), f))
        return files

    def listBox_addFile(self):
        """Adds invoice files from the 'bill' folder to the Listbox (latest at the bottom)."""
        self.list_Box.delete(0, END)
        if not os.path.exists(self.bill_folder):
            self.msg("showerror", "Error", f"The bill folder '{self.bill_folder}' does not exist.")
            return
        try:
            for file in self.get_sorted_bills():
                self.list_Box.insert(END, file)
            self.list_Box.see(END)  # scroll down to the latest bill
        except FileNotFoundError:
            self.msg("showerror", "Error", "Bill folder not found. Please check the directory.")
        except Exception as e:
            self.msg("showerror", "Error", str(e))

    def auto_refresh_list(self):
        """Every 2 seconds check for new bills and add them at the bottom of the list."""
        try:
            if self.list_Box is not None and self.list_Box.winfo_exists() and os.path.exists(self.bill_folder):
                files = self.get_sorted_bills()
                if list(self.list_Box.get(0, END)) != files:
                    selected = None
                    sel = self.list_Box.curselection()
                    if sel:
                        selected = self.list_Box.get(sel[0])

                    self.list_Box.delete(0, END)
                    for file in files:
                        self.list_Box.insert(END, file)

                    if selected in files:
                        self.list_Box.selection_set(files.index(selected))
                    self.list_Box.see(END)  # show the newest bill at the bottom
                self.root.after(2000, self.auto_refresh_list)
        except Exception as e:
            print(f"[AUTO REFRESH STOPPED] {e}")

    def extract_date_from_content(self, content):
        """Extract the date from the bill content, assuming the date is in the format 'DD/MM/YYYY'."""
        match = re.search(r'(\d{2}/\d{2}/\d{4})', content)
        return match.group(1) if match else None

    def append_to_treeview(self, data):
        """Append new sales data to the Treeview."""
        if not data:
            print("No data to add to the Treeview.")
            return
        for row in data:
            product_name, quantity, total_sales, bill_date = row
            print(f"Processing: {row}")

            existing_item = None
            for item in self.tree.get_children():
                if self.tree.item(item)["values"][0] == product_name:
                    existing_item = item
                    break

            if existing_item:
                old_quantity = self.tree.item(existing_item)["values"][1]
                old_sales = self.tree.item(existing_item)["values"][2]
                old_sales = float(old_sales) if isinstance(old_sales, str) else old_sales
                new_quantity = old_quantity + quantity
                new_sales = old_sales + total_sales
                self.tree.item(existing_item, values=(product_name, new_quantity, new_sales))
            else:
                self.tree.insert("", "end", values=(product_name, quantity, total_sales))

    def update_date_combobox(self):
        """Update the date combobox with valid dates."""
        if self.date_combobox:
            self.date_combobox['values'] = sorted(self.dates)
            self.date_combobox.set('Select Date')
        else:
            print("Date combobox not initialized.")

    def filter_by_date(self):
        """Filter the sales data by the selected date."""
        selected_date = self.date_combobox.get()
        if not selected_date:
            self.append_to_treeview(self.sales_data)
            total_sales_amount = sum(row[2] for row in self.sales_data)
            self.update_total_sales_amount(total_sales_amount)
            return

        filtered_data = [row for row in self.sales_data if row[3] == selected_date]

        for item in self.tree.get_children():
            self.tree.delete(item)

        self.append_to_treeview(filtered_data)

        total_sales_amount = sum(row[2] for row in filtered_data)
        self.update_total_sales_amount(total_sales_amount)

    def calculate_total_sales(self):
        """Calculate the total sales amount."""
        total_sales_amount = sum(row[2] for row in self.sales_data)
        print(f"Total Sales Amount: ₹{total_sales_amount:.2f}")
        self.update_total_sales_amount(total_sales_amount)

    def update_total_sales_amount(self, total_sales_amount):
        """Update the total sales amount label."""
        self.daily_sales_label.config(text=f"Total Sales Amount: ₹{total_sales_amount:.2f}")

    def sort_sales_data(self):
        """Sort the sales data based on the selected option."""
        selected_option = self.sorting_combobox.get()

        if not selected_option:
            return

        def get_quantity(row):
            try:
                return int(row[1])
            except ValueError:
                return 0

        def get_sales_amount(row):
            try:
                return float(row[2])
            except ValueError:
                return 0.0

        if selected_option == "Sort by Quantity Ascending":
            self.sales_data.sort(key=get_quantity)
        elif selected_option == "Sort by Quantity Descending":
            self.sales_data.sort(key=get_quantity, reverse=True)
        elif selected_option == "Sort by Amount Ascending":
            self.sales_data.sort(key=get_sales_amount)
        elif selected_option == "Sort by Amount Descending":
            self.sales_data.sort(key=get_sales_amount, reverse=True)

        for item in self.tree.get_children():
            self.tree.delete(item)

        for row in self.sales_data:
            self.tree.insert('', 'end', values=(row[0], row[1], row[2]))

    def search(self):
        """Search and display a specific bill from the list."""
        search_item = self.searchEntry.get().strip()
        if not search_item:
            self.msg("showerror", 'Error', 'Enter value to search')
        else:
            search_item_lower = search_item.lower()
            all_files = self.list_Box.get(0, END)
            found = False
            for idx, file in enumerate(all_files):
                if file.lower() == f"{search_item_lower}.txt":
                    self.list_Box.selection_clear(0, END)
                    self.list_Box.selection_set(idx)
                    self.list_Box.see(idx)
                    self.billArea_insert(None)
                    found = True
                    break
            if not found:
                self.msg("showerror", 'Error', 'Invoice number not found')

    def reset(self):
        """Reset the window to its initial state."""
        self.listBox_addFile()
        self.billArea.delete(1.0, END)
        self.searchEntry.delete(0, END)
        self.daily_sales_label.config(text="")
        for item in self.tree.get_children():
            self.tree.delete(item)

    def delete_product(self):
        """Delete the selected product from the Treeview and sales data."""
        selected_item = self.tree.selection()
        if not selected_item:
            self.msg("showerror", "Error", "No product selected to delete")
            return

        product_name = self.tree.item(selected_item[0])["values"][0]

        confirm = self.msg("askyesno", "Confirm Deletion",
                           f"Are you sure you want to delete the product '{product_name}'?")
        if not confirm:
            return

        self.tree.delete(selected_item)

        self.sales_data = [row for row in self.sales_data if row[0] != product_name]

        # keep processed_files as a SET (so .add() keeps working later)
        self.processed_files = set(file for file in self.processed_files if product_name not in file)

        self.save_sales_data()
        self.calculate_total_sales()

    def show_sales(self):
        """Show the main sales window."""
        main_frame = Frame(self.root, bd=7, relief=SOLID)
        main_frame.place(x=30, y=30, width=1060, height=560)

        self.sales = Frame(main_frame, width=1070, height=800, bg='white')
        self.sales.place(x=15, y=20)

        titleLabel = Label(self.sales, text='Customer Bill and Sales Analysis',
                           font=('times new roman', 18, 'bold'), bg='black', fg='white')
        titleLabel.place(x=0, y=0, relwidth=1)

        # Search Frame
        searchFrame = Frame(self.sales, bg='white', padx=10, pady=10)
        searchFrame.place(x=20, y=60, width=500)

        invoiceLabel = Label(searchFrame, text='Invoice No.', font=('times new roman', 12), bg='white')
        invoiceLabel.grid(row=0, column=0, padx=20, pady=10)

        self.searchEntry = Entry(searchFrame, font=('times new roman', 12), bg='lightyellow', width=14)
        self.searchEntry.grid(row=0, column=1, pady=10)

        searchButton = Button(searchFrame, text='Search Bill', font=('times new roman', 12, 'bold'),
                              bg='#0f4d7d', fg='white', cursor='hand2', width=10, command=self.search)
        searchButton.grid(row=0, column=2, padx=20, pady=10)

        # Listbox Frame
        listFrame = Frame(self.sales, bg='white', bd=2, relief=SOLID)
        listFrame.place(x=20, y=120, height=300, width=200)

        scrolly = Scrollbar(listFrame, orient=VERTICAL)
        self.list_Box = Listbox(listFrame, font=('times new roman', 12), yscrollcommand=scrolly.set)
        scrolly.pack(side=RIGHT, fill=Y)
        scrolly.config(command=self.list_Box.yview)
        self.list_Box.pack(fill=BOTH, expand=1)
        self.list_Box.bind("<ButtonRelease-1>", self.billArea_insert)

        self.listBox_addFile()  # Load all bills: oldest on top, latest at the bottom

        # Bill Frame
        billFrame = Frame(self.sales, bg='white', bd=2, relief=SOLID)
        billFrame.place(x=240, y=120, height=300, width=420)

        billLabel = Label(billFrame, text='Customer Bill Area', font=('times new roman', 14, 'bold'),
                          bg='#0f4d7d', fg='white')
        billLabel.pack(fill=X)

        scrolly = Scrollbar(billFrame, orient=VERTICAL)
        self.billArea = Text(billFrame, font=('times new roman', 10), yscrollcommand=scrolly.set)
        scrolly.pack(side=RIGHT, fill=Y)
        scrolly.config(command=self.billArea.yview)
        self.billArea.pack(fill=BOTH, expand=1)

        # Sales Data Frame (Treeview)
        rightFrame = Frame(self.sales, bg='white', bd=2, relief=SOLID)
        rightFrame.place(x=680, y=60, width=350)

        sorting_options = [
            'Sort by Quantity Ascending',
            'Sort by Quantity Descending',
            'Sort by Amount Ascending',
            'Sort by Amount Descending'
        ]
        self.sorting_combobox = ttk.Combobox(rightFrame, values=sorting_options,
                                             font=('times new roman', 12), width=25)
        self.sorting_combobox.set('Select Sorting Option')
        self.sorting_combobox.pack(pady=10)
        self.sorting_combobox.bind("<<ComboboxSelected>>", lambda event: self.sort_sales_data())

        self.date_combobox = ttk.Combobox(rightFrame, font=('times new roman', 12), width=25)
        self.date_combobox.set('Select Date to view sales')
        self.date_combobox.pack(pady=5)

        filterButton = Button(rightFrame, text='Filter by Date', font=('times new roman', 12, 'bold'),
                              bg='#0f4d7d', fg="white", cursor='hand2', width=15, command=self.filter_by_date)
        filterButton.pack(pady=5)

        self.daily_sales_label = Label(rightFrame, text="", font=("times new roman", 12), bg='white')
        self.daily_sales_label.pack(pady=10)

        frame = Frame(rightFrame, bg='white')
        frame.pack(fill=BOTH, expand=1)

        columns = ('Product Name', 'Quantity', 'Sales Amount')
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", height=12)
        self.tree.pack(fill=BOTH, expand=1)

        self.tree.heading('Product Name', text='Product Name')
        self.tree.heading('Quantity', text='Quantity')
        self.tree.heading('Sales Amount', text='Sales Amount')

        self.tree.column('Product Name', width=150)
        self.tree.column('Quantity', width=90)
        self.tree.column('Sales Amount', width=120)

        self.append_to_treeview(self.sales_data)
        self.update_date_combobox()

        total_sales_amount = sum(row[2] for row in self.sales_data)
        self.update_total_sales_amount(total_sales_amount)

        deleteButton = Button(rightFrame, text='Delete Product', font=('times new roman', 12, 'bold'),
                              bg='black', fg="white", cursor='hand2', width=15, command=self.delete_product)
        deleteButton.pack(pady=5)

        # Start watching the bill folder: new bills appear at the bottom automatically
        self.root.after(2000, self.auto_refresh_list)

    def test_treeview_insertion(self):
        test_data = [
            ("Test Product 1", 2, 300.00),
            ("Test Product 2", 3, 450.00),
            ("Test Product 3", 5, 750.00)
        ]
        self.append_to_treeview(test_data)


if __name__ == "__main__":
    root = Tk()
    app = SaleClass(root)
    app.show_sales()
    root.mainloop()
