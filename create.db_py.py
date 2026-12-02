import pymysql
def create_db():
    con=pymysql.connect(host="localhost",
                        user="root",
                        password="123456",
                        database="cafe_system")
    cur=con.cursor()
                 
    
    cur.execute("CREATE TABLE IF NOT EXISTS customer(cid INTEGER PRIMARY KEY,name VARCHAR(100),date DATE,product VARCHAR(100),price DECIMAL(10,2),quantity INT)")
    con.commit()
    
    #cur.execute("""CREATE TABLE IF NOT EXISTS product (Pid INT AUTO_INCREMENT PRIMARY KEY,supplier VARCHAR(255),product_name VARCHAR(255),Price DECIMAL(10, 2),quantity INT)""")
    #con.commit()
    #cur.execute("""CREATE TABLE IF NOT EXISTS product (pid INT AUTO_INCREMENT PRIMARY KEY,product_name VARCHAR(255),price DECIMAL(10, 2))""")
    #con.commit()
    #for id name price
    cur.execute("CREATE TABLE IF NOT EXISTS products (pid INT AUTO_INCREMENT PRIMARY KEY,product_name VARCHAR(255),price DECIMAL(10, 2))");
    con.commit()

    


    cur.execute("""CREATE TABLE IF NOT EXISTS product (pid INT AUTO_INCREMENT PRIMARY KEY,supplier VARCHAR(255),product_name VARCHAR(255),price DECIMAL(10, 2))""")
    con.commit()

   

    



    

    cur.execute("CREATE TABLE IF NOT EXISTS supplier(invoice INTEGER PRIMARY KEY,name text,contact varchar(10),descr varchar(100))")
    con.commit()
    

    cur.execute("""CREATE TABLE IF NOT EXISTS sale (
        id INT AUTO_INCREMENT PRIMARY KEY,
        sale_date DATE NOT NULL,  -- Corrected column name
        product_name VARCHAR(255) NOT NULL,  -- Corrected column name
        quantity_sold INT NOT NULL,
        sale_amount DECIMAL(10, 2) NOT NULL
    )
    """)
    con.commit()


    



create_db()
