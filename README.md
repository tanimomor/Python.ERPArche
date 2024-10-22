## Installation

### Step 1: Clone the Repository

First, clone the repository from GitHub:

```bash
git clone git@github.com:WafiSolutions/Python.WafiArche.git
cd Python.WafiArche
```
### Step 2: Set Up a Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```
### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```
### Step 4: Environment Variables
Edit the .env file to ensure your database credentials and settings are correct. It should look like this:
```bash
# .env
DB_USER=postgres
DB_PASSWORD=test1234!
DB_HOST=localhost
DB_PORT=5432
DB_NAME=WafiArche
DB_DRIVER=postgresql
```

### Step 5: Running the FastAPI Server

To start the FastAPI server, run the following command:

```bash
uvicorn main:app --reload
