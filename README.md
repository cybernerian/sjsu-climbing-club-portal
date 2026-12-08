# SJSU Climbing Club Portal

A website for the SJSU Climbing Club, backed by a MySQL database. Visitors can see upcoming events, officers, and routesetters. Members can log the climbs they complete on the SRAC wall. Routesetters add and archive climbs on an interactive wall map, and officers manage members, events, officers, and routesetters.

Built with Python, Flask, and MySQL.

## Dependencies

- Python 3.10 or newer
- MySQL 8.0 or newer (local, or a hosted server such as Amazon Aurora)
- The Python packages in `requirements.txt`: Flask, mysql-connector-python, python-dotenv, PyJWT, and cryptography

## How to Install/Run

### Clone the Repository

```bash
git clone https://github.com/cybernerian/sjsu-climbing-club-portal.git
cd sjsu-climbing-club-portal
```

### Install the Python Packages

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows (PowerShell or Command Prompt):

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### Create the Database

MySQL must be installed and running on your computer. Run the two scripts in `db/`, in this order. These commands work in Bash, Zsh, PowerShell, and Command Prompt:

```bash
mysql -u root -p -e "source db/create_schema.sql"
mysql -u root -p -e "source db/initialize_data.sql"
```

Each command asks for a password. Enter your MySQL root password, the one you chose when you installed MySQL. You will use this same password in the `.env` file in the next step.

`create_schema.sql` deletes any existing `climbing_club` database and creates a new one with all of its tables and constraints. `initialize_data.sql` fills every table with at least 15 sample records. To start over, run both commands again. You can also open and run both files in MySQL Workbench or DBeaver.

If your terminal says `mysql` is not recognized, add MySQL's `bin` folder to your PATH (on Windows it is usually `C:\Program Files\MySQL\MySQL Server 8.0\bin`).

### Connect to the Database

Create a file named `.env` in the project folder. Set `DB_PASSWORD` to the same MySQL root password you entered above:

```
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=climbing_club
```

`.env` is ignored by Git, so the password stays on your computer.

The team's live database runs on Amazon Aurora. To use it instead of a local one, put the Aurora host, username, and password in `.env`. Team members share these privately.

Sign-in uses [Clerk](https://clerk.com), and its public key is already in `static/js/clerk-config.js`, so no other setup is needed.

### Run the App

```bash
python app.py
```

Then open http://localhost:8000 and sign in with Google or an email address.

Signing in adds you to the `Members` table. The sample data already has officers, so to manage the club, give your member row officer or routesetter access in MySQL:

```sql
INSERT INTO Officers (member_id, position)
SELECT member_id, 'President' FROM Members WHERE email = 'you@example.com';
```
