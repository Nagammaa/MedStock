# MedStock – Medicine Inventory and Expiry Management System

MedStock is a healthcare medicine inventory management application developed using Flask and SQLite. It helps manage medicine stock, monitor expiry dates, and identify low-stock medicines.

The project demonstrates the integration of DevOps practices into a web application using Git, GitHub, GitHub Actions, Docker, and automated testing.

## 1. Features

- Admin login and logout
- Add, update, view, and delete medicines
- Manage stock-in and stock-out transactions
- Track medicine expiry dates
- Identify expired and near-expiry medicines
- Low-stock alerts
- Dashboard with inventory statistics
- Transaction history
- Application health-check endpoint

## 2. Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, CSS, Bootstrap |
| Database | SQLite |
| Version Control | Git, GitHub |
| CI/CD | GitHub Actions |
| Containerization | Docker, Docker Compose |
| Testing | Pytest |
| Deployment | Local deployment using a GitHub Actions self-hosted runner |

## 3. DevOps Implementation

### Git and GitHub
- Used Git for version control.
- Created feature branches for development.
- Used pull requests to merge changes.
- Demonstrated merge conflict resolution.

### Continuous Integration (CI)
- Configured GitHub Actions to run automated tests.
- Validated the application through Pytest.
- Built the Docker image as part of the CI pipeline.

### Docker
- Created a Dockerfile to containerize the application.
- Used Docker Compose to manage the application.
- Configured persistent storage using a Docker volume.

### Continuous Deployment (CD)
- Configured a GitHub Actions self-hosted runner on macOS.
- Automated local deployment when changes are pushed to the development branch.
- Verified deployment using the application health endpoint.

### Monitoring and Recovery
- Monitored container status using Docker Compose.
- Checked application health using the `/health` endpoint.
- Demonstrated stopping and restarting the container.
- Verified database persistence after container restart.

## 4. Project Structure

```text
MedStock/
├── app.py
├── config.py
├── models.py
├── seed.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .gitignore
├── README.md
├── templates/
├── static/
├── tests/
└── .github/
    └── workflows/
        ├── ci.yml
        └── cd.yml
```

## 5. Running the Project Locally

Clone the repository:

```bash
git clone https://github.com/nikhiladevapatla-gif/MedStock.git
cd MedStock
```

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Initialize the database:

```bash
flask --app app init-db
```

Run the application:

```bash
python app.py
```

Open `http://localhost:5000` in your browser.

## 6. Running with Docker

Build and start the application:

```bash
docker compose up -d --build
```

Initialize the database if required:

```bash
docker compose exec medstock flask --app app init-db
```

Seed sample medicines if required:

```bash
docker compose exec medstock python seed.py
```

Check container status:

```bash
docker compose ps
```

Check application health:

```bash
curl http://localhost:5001/health
```

## 7. Automated Testing

Run the test suite:

```bash
python -m pytest -v
```

The project includes eight automated tests covering key application functionality.

## 8. GitHub Repository

https://github.com/nikhiladevapatla-gif/MedStock

## 9. Conclusion

MedStock demonstrates how DevOps practices can be integrated into a healthcare inventory management application. Automated testing, CI/CD pipelines, Docker containerization, health monitoring, recovery procedures, and persistent storage help improve deployment consistency and application reliability.
