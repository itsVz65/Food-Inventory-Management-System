#  Food Inventory Management System

A desktop-based **Food Inventory Management System** developed using Python, Tkinter, and MySQL.

This application helps manage food stock efficiently by allowing users to add, update, delete, and monitor food items while maintaining separate records of food waste.

##  Features

- **Add Food Items:** Add food products with quantity, unit, category, and expiry date.
- **Update Inventory:** Modify existing food item details.
- **Delete Items:** Remove unwanted inventory records.
- **Live Inventory Table:** View available food items in an organized table.
- **Waste Management:** Record wasted food along with the reason.
- **Automatic Stock Reduction:** Available inventory is automatically reduced when food waste is recorded.
- **Input Validation:** Validates quantities and expiry dates.
- **MySQL Database:** Stores inventory and waste records persistently.

##  Technologies Used

- Python 3
- Tkinter (GUI)
- MySQL
- MySQL Connector for Python

##  Requirements

- Python 3.x
- MySQL Server
- `mysql-connector-python`

Install the required package:

```bash
pip install mysql-connector-python
```

## Database Structure

The project uses a MySQL database named `inventory`, containing two tables:

### 1. Food_items

Stores the details of available food inventory.

| Field | Data Type | Null | Key | Extra |
|---|---|---|---|---|
| f_id | int(11) | NO | PRI | auto_increment |
| f_name | varchar(50) | NO | | |
| quantity | decimal(8,2) | NO | | |
| unit | varchar(10) | NO | | |
| f_expdate | date | YES | | |
| category | varchar(50) | NO | | |

### 2. Waste_records

Stores information about food items that have been wasted.

| Field | Data Type | Null | Key | Extra |
|---|---|---|---|---|
| w_id | int(11) | NO | PRI | auto_increment |
| f_id | int(11) | NO | MUL | |
| w_name | varchar(50) | NO | | |
| quantity | decimal(8,2) | NO | | |
| unit | varchar(10) | NO | | |
| reason | varchar(30) | NO | | |

**Note:** `f_id` in the waste records table identifies the corresponding food item in the inventory table.

##  Database Configuration

Create the database in MySQL:

```sql
CREATE DATABASE inventory;
USE inventory;
```

Create the `food_items` table:

```sql
CREATE TABLE food_items (
    f_id INT(11) NOT NULL AUTO_INCREMENT PRIMARY KEY,
    f_name VARCHAR(50) NOT NULL,
    quantity DECIMAL(8,2) NOT NULL,
    unit VARCHAR(10) NOT NULL,
    f_expdate DATE DEFAULT NULL,
    category VARCHAR(50) NOT NULL
);
```

Create the `waste_record` table:

```sql
CREATE TABLE waste_record (
    w_id INT(11) NOT NULL AUTO_INCREMENT PRIMARY KEY,
    f_id INT(11) NOT NULL,
    w_name VARCHAR(50) NOT NULL,
    quantity DECIMAL(8,2) NOT NULL,
    unit VARCHAR(10) NOT NULL,
    reason VARCHAR(30) NOT NULL,
    INDEX (f_id)
);
```

##  MySQL Connection Setup

Configure your MySQL credentials in the Python source code:

```python
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "YOUR_PASSWORD",
    "database": "inventory",
}
```

Replace the values according to your local MySQL configuration.

**Security:** Do not upload actual database passwords or credentials to a public repository.

## How to Run

1. Clone this repository.
2. Install the required Python package.
3. Start your MySQL server.
4. Create the `inventory` database and required tables.
5. Configure your MySQL connection details.
6. Run the application:

```bash
python main.py
```

## Project Objective

The objective of this project is to demonstrate practical implementation of Python GUI development, MySQL database connectivity, CRUD operations, and inventory management through a real-world desktop application.

## Technologies

**Python | Tkinter | MySQL**

