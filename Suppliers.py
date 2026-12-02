from tkinter import*
from PIL import Image,ImageTk
from tkinter import ttk
from tkinter import messagebox
import re
import pymysql
class supplierClass:
    def __init__(self,root):
        self.root=root
        self.root.geometry("1100x500+220+130")
        self.root.title("Cafe Management System")
        self.root.config(bg="white")
        self.root.focus_force()
        # All Variables##
        self.var_searchby=StringVar()
        self.var_searchtxt=StringVar()
        self.var_sup_invoice=StringVar()
        self.var_name=StringVar()
        self.var_contact=StringVar()
        lbl_search=Label(self.root,text="Search By Invoice No.",font=("goudy old style",10))
        lbl_search.place(x=670,y=80)
        txt_search=Entry(self.root,textvariable=self.var_searchtxt,font=("goudy old style",15),bg="lightyellow").place(x=800,y=80,width=160)
        txt_search=Button(self.root,text="Search",command=self.search,font=("goudy old style",15),bg="#4caf50",fg="white",cursor="hand2").place(x=980,y=79,width=100,height=30)
        #title#
        title=Label(self.root,text="Supplier Details",font=("goudy old style",20,"bold"),bg="#0f4d7d",fg="white",).place(x=50,y=10,width=1000,height=40)
        #content#
        lbl_supplier_invoice=Label(self.root,text="Invoice No.",font=("goudy old style",15),bg="white").place(x=50,y=80)
        txt_supplier_invoice=Entry(self.root,textvariable=self.var_sup_invoice,font=("goudy old style",15),bg="lightyellow").place(x=180,y=80,width=180)
        lbl_name=Label(self.root,text="Name",font=("goudy old style",15),bg="white").place(x=50,y=120)
        txt_name=Entry(self.root,textvariable=self.var_name,font=("goudy old style",15),bg="lightyellow").place(x=180,y=120,width=180)
        lbl_contact=Label(self.root,text="Contact",font=("goudy old style",15),bg="white").place(x=50,y=160)
        txt_contact=Entry(self.root,textvariable=self.var_contact,font=("goudy old style",15),bg="lightyellow").place(x=180,y=160,width=180)
        lbl_desc=Label(self.root,text="Description",font=("goudy old style",15),bg="white").place(x=50,y=200)
        self.txt_desc = Text(self.root, font=("gody old style", 15), bg="lightyellow", height=6, width=55)
        self.txt_desc.place(x=180, y=200, width=470, height=120)
        #buttons#
        btn_add=Button(self.root,text="Add",command=self.add,font=("goudy old style",15),bg="#4caf50",fg="white",cursor="hand2",).place(x=180,y=370,width=110,height=35)
        btn_update=Button(self.root,text="Update",command=self.update,font=("goudy old style",15),bg="#4caf50",fg="white",cursor="hand2",).place(x=300,y=370,width=110,height=35)
        btn_delete=Button(self.root,text="Delete",command=self.delete,font=("goudy old style",15),bg="#4caf50",fg="white",cursor="hand2").place(x=420,y=370,width=110,height=35)
        btn_clear=Button(self.root,text="Clear",command=self.clear,font=("goudy old style",15),bg="#4caf50",fg="white",cursor="hand2").place(x=540,y=370,width=110,height=35)
        #customer Details#
        cid_frame = Frame(self.root, bd=3, relief=RIDGE)
        cid_frame.place(x=700, y=120, width=380, height=350)
        scrolly = Scrollbar(cid_frame, orient=VERTICAL)
        scrollx = Scrollbar(cid_frame, orient=HORIZONTAL)
        # Update the yscrollcommand and xscrollcommand to link with the scrollbars
        self.supplierTable = ttk.Treeview(cid_frame, columns=("invoice", "name", "contact", "descr"), yscrollcommand=scrolly.set, xscrollcommand=scrollx.set)
        scrollx.pack(side=BOTTOM, fill=X)
        scrolly.pack(side=RIGHT, fill=Y)
        scrollx.config(command=self.supplierTable.xview)  # Linking the scrollbar to the Treeview
        scrolly.config(command=self.supplierTable.yview)  # Linking the scrollbar to the Treeview
        self.supplierTable.heading("invoice", text="Invoice No.")
        self.supplierTable.heading("name", text="Name")
        self.supplierTable.heading("contact", text="Contact")
        self.supplierTable.heading("descr", text="Description")
        self.supplierTable["show"] = "headings"
        self.supplierTable.column("invoice", width=90)
        self.supplierTable.column("name", width=100)
        self.supplierTable.column("contact", width=100)
        self.supplierTable.column("descr", width=200)
        self.supplierTable.pack(fill=BOTH, expand=1)
        self.supplierTable.bind("<ButtonRelease-1>",self.get_info)
        self.show()

       #functions#

    def validate_name(self, name):
        # Ensure name contains only alphabetic characters and spaces
        if not name.strip():
            messagebox.showerror("Error", "Name cannot be empty.", parent=self.root)
            return False
        # Regular expression to ensure the name has only letters and spaces
        if not re.match("^[A-Za-z ]+$", name):  # Added '+' to ensure that the name is not empty and contains only letters and spaces
            messagebox.showerror("Error", "Name must contain only letters and spaces.", parent=self.root)
            return False
        return True
    def validate_invoice(self, invoice):
        # Ensure invoice contains only numeric values
        if not invoice.isdigit():
            messagebox.showerror("Error", "Invoice number must be numeric.", parent=self.root)
            return False
        return True

    def validate_contact(self, contact):
    # Check if the contact number is 10 digits long
      if len(contact) != 10:
        messagebox.showerror("Error", "Contact number must be 10 digits long.", parent=self.root)
        return False
    # Check if the contact number contains only digits
      if not contact.isdigit():
        messagebox.showerror("Error", "Contact number must contain only digits.", parent=self.root)
        return False
    # Check if the contact number starts with 7, 8, or 9
      if contact[0] not in '789':
        messagebox.showerror("Error", "Contact number must start with 7, 8, or 9.", parent=self.root)
        return False
      return True

    def add(self):
        con = pymysql.connect(host="localhost", user="root", password="123456", database="cafe_system")
        cur = con.cursor()
        try:
            # Ensure name is validated first
            if self.var_name.get() == "":
                messagebox.showerror("Error", "Name must be required", parent=self.root)
            elif not self.validate_name(self.var_name.get()):  # Name validation
                return
            elif self.var_sup_invoice.get() == "":
                messagebox.showerror("Error", "Invoice must be required", parent=self.root)
            elif self.var_contact.get() == "":
                messagebox.showerror("Error", "Contact must be required", parent=self.root)
            elif not self.validate_contact(self.var_contact.get()):  # Contact validation
                return
            else:
                cur.execute("Select * from supplier where invoice=%s", (self.var_sup_invoice.get(),))
                row = cur.fetchone()
                if row != None:
                    messagebox.showerror("Error", "Invoice no. already assigned, try different", parent=self.root)
                else:
                    cur.execute("Insert into supplier (invoice, name, contact, descr) values (%s, %s, %s, %s)", (
                                self.var_sup_invoice.get(),
                                self.var_name.get(),
                                self.var_contact.get(),
                                self.txt_desc.get('1.0', END)
                    ))

                con.commit()
                messagebox.showinfo("Success", "Supplier added Successfully", parent=self.root)
                self.clear()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
            
    def show(self):
        con=pymysql.connect(host="localhost",
                            user="root",
                            password="123456",
                            database="cafe_system")
        cur=con.cursor()
        try:
            cur.execute("Select * from supplier")
            rows=cur.fetchall()
            self.supplierTable.delete(*self.supplierTable.get_children())
            for row in rows:
                self.supplierTable.insert("",END,values=row)
        except Exception as ex:
                    messagebox.showerror("Error",f"Error due to:{str(ex)}",parent=self.root)

    def get_info(self,ev):
        f=self.supplierTable.focus()
        contents=(self.supplierTable.item(f))
        row=contents['values']
        self.var_sup_invoice.set(row[0])
        self.var_name.set(row[1])
        self.var_contact.set(row[2])
        self.txt_desc.delete('1.0',END)
        self.txt_desc.insert(END,row[3])

    def update(self):
        con = pymysql.connect(host="localhost", user="root", password="123456", database="cafe_system")
        cur = con.cursor()
        try:
            # Ensure name is validated first
            if self.var_sup_invoice.get() == "":
                messagebox.showerror("Error", "Invoice no. must be required", parent=self.root)
            elif self.var_name.get() == "":
                messagebox.showerror("Error", "Name must be required", parent=self.root)
            elif not self.validate_name(self.var_name.get()):  # Name validation
                return
            elif self.var_contact.get() == "":
                messagebox.showerror("Error", "Contact must be required", parent=self.root)
            elif not self.validate_contact(self.var_contact.get()):  # Contact validation
                return
            else:
                cur.execute("Select * from Supplier where invoice=%s", (self.var_sup_invoice.get(),))
                row = cur.fetchone()
                if row == None:
                    messagebox.showerror("Error", "Invalid Supplier", parent=self.root)
                else:
                    cur.execute("Update supplier set name=%s, contact=%s, descr=%s where invoice=%s", (
                                self.var_name.get(),
                                self.var_contact.get(),
                                self.txt_desc.get('1.0', END),
                                self.var_sup_invoice.get()
                    ))

                con.commit()
                messagebox.showinfo("Success", "Supplier updated Successfully", parent=self.root)
                self.clear()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
            
    def delete(self):
        con=pymysql.connect(host="localhost",
                            user="root",
                            password="123456",
                            database="cafe_system")
        cur=con.cursor()
        try:
            if self.var_sup_invoice.get=="":
                messagebox.showerror("Error","Invoice no. must be required",parent=self.root)
            else:
                cur.execute("Select * from Supplier where invoice=%s",(self.var_sup_invoice.get(),))
                row=cur.fetchone()
                if row==None:
                        messagebox.showerror("Error","Invalid Invoice NO",parent=self.root)
                else:
                    op=messagebox.askyesno("Confirm","Do you really want to delete",parent=self.root)
                    if op==True:
                        cur.execute("delete from supplier where Invoice=%s",(self.var_sup_invoice.get(),))
                        con.commit()
                        messagebox.showinfo("Delete","Supplier deleted Successfully",parent=self.root)
                        self.clear()
        except Exception as ex:
                    messagebox.showerror("Error",f"Error due to:{str(ex)}",parent=self.root)
                    
    def clear(self):
        self.var_sup_invoice.set("")
        self.var_name.set("")
        self.var_contact.set("")
        self.txt_desc.delete('1.0',END)
        self.var_searchtxt.set("")
        self.show()

    def search(self):
        con=pymysql.connect(host="localhost",
                            user="root",
                            password="123456",
                            database="cafe_system")
        cur=con.cursor()
        try:
            if self.var_searchtxt.get()=="":
                messagebox.showerror("Error","Invoice No.should be required",parent=self.root)
            else:
                cur.execute("Select * from Supplier where invoice=%s",(self.var_searchtxt.get(),))
                row=cur.fetchone()
                if row!=None:
                    self.supplierTable.delete(*self.supplierTable.get_children())
                    self.supplierTable.insert("",END,values=row)
                else:
                        messagebox.showerror("Error","No record found",parent=self.root)
        except Exception as ex:
                    messagebox.showerror("Error",f"Error due to:{str(ex)}",parent=self.root)

if __name__=="__main__":
            root=Tk()
            obj=supplierClass(root)
            root.mainloop()

