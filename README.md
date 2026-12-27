# Intelligent Delivery Promise Optimizer

An end-to-end Machine Learning application that predicts e-commerce delivery durations and generates reliable, customer-facing delivery promises.

The project combines **CatBoost regression, quantile prediction, residual-based calibration, FastAPI, Streamlit, Docker, and automated CI/CD** to turn historical e-commerce delivery data into actionable delivery estimates.

## Live Application

| Component | Link |
|---|---|
| Streamlit Frontend | [Open Application](https://delivery-promise-optimization.streamlit.app/) |
| FastAPI Backend | [API Base URL](https://delivery-promise-optimization.onrender.com) |
| Interactive API Documentation | [Swagger UI](https://delivery-promise-optimization.onrender.com/docs) |
| API Health Check | [Health Endpoint](https://delivery-promise-optimization.onrender.com/health) |

**Try the application:** Enter seller, product, purchase, and shipping information to generate a delivery estimate and customer-facing delivery promise.

---

## 1. Project Overview

E-commerce platforms need to communicate realistic delivery expectations to customers. Underestimating delivery times can lead to missed promises, poor customer experience, and reduced trust. Overestimating them can make delivery estimates unnecessarily conservative.

This project addresses the problem by developing a machine learning pipeline that:

- Predicts expected delivery duration.
- Estimates an upper delivery-time quantile using a separate model.
- Calibrates the upper quantile using validation residuals.
- Generates a customer-facing delivery promise.
- Exposes predictions through a REST API.
- Provides an interactive frontend for generating predictions.
- Automates testing and backend deployment through GitHub Actions.

The project uses the Brazilian E-Commerce Public Dataset by Olist.

## 2. Dataset

**Dataset:** [Brazilian E-Commerce Public Dataset by Olist – Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

The dataset contains historical e-commerce transactions and related information, including:

- Orders
- Order items
- Products
- Sellers
- Customers
- Product categories
- Geolocation
- Payments
- Reviews

These datasets provide information about purchasing patterns, product characteristics, seller activity, and delivery outcomes.

## 3. Machine Learning Approach

### Feature Engineering

The prediction pipeline uses 18 engineered features representing different aspects of an order.

Feature groups include:

- Seller and product information
- Total items and unique products
- Product category information
- Product weight and dimensions
- Shipping distance
- Purchase hour
- Purchase month
- Purchase weekday

The features are designed to represent information available when making a delivery estimate.

### Models

Two CatBoost models are used.

**1. CatBoost Regression Model**

Predicts expected delivery duration using Mean Absolute Error (MAE) as the optimization objective.

**2. CatBoost Quantile Regression Model**

Estimates the 90th percentile (P90) of delivery duration to support a more conservative delivery promise.

### Calibration

The raw P90 prediction is calibrated using residual-based calibration.

The purpose is to improve empirical coverage so that the customer-facing promise is more likely to account for delivery-time uncertainty.

### Prediction Pipeline

1. Receive order and shipping information.
2. Apply feature preprocessing.
3. Generate the MAE-based delivery estimate.
4. Generate the raw P90 prediction.
5. Apply residual-based calibration.
6. Convert the calibrated estimate into a whole-day delivery promise.
7. Return the complete prediction output.

## 4. Model Performance

The following metrics were obtained on the held-out test dataset.

| Metric | Result |
|---|---:|
| Mean Absolute Error (MAE) | 3.85 days |
| Empirical Promise Coverage | 97.33% |
| Average Promised Delivery | 20.04 days |
| Average Actual Delivery | 8.80 days |

### Interpretation

- **MAE:** Measures the average absolute prediction error of the regression model.
- **Empirical promise coverage:** Measures the proportion of actual deliveries completed within the generated promises.
- **Average promised delivery:** Indicates the average number of days communicated to customers.
- **Average actual delivery:** Indicates the average observed delivery duration.

**Important:** The high coverage indicates conservative delivery promises. It does not automatically mean that the promises are optimal. The average promised duration is considerably higher than the average actual delivery duration. Further optimization could focus on reducing unnecessary buffer days while maintaining a desired coverage level.

## 5. Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.10 |
| Data Processing | Pandas, NumPy |
| Machine Learning | CatBoost, Scikit-learn |
| Model Explainability | SHAP |
| Experiment Tracking | MLflow |
| Backend | FastAPI |
| API Server | Uvicorn |
| Data Validation | Pydantic |
| Frontend | Streamlit |
| Containerization | Docker |
| Multi-container Orchestration | Docker Compose |
| Automated Testing | Pytest |
| CI/CD | GitHub Actions |
| Version Control | Git, GitHub |
| Backend Deployment | Render |
| Frontend Deployment | Streamlit Community Cloud |

## 6. System Architecture

The application uses a decoupled frontend and backend architecture.

```text
                       USER
                         |
                         v
               STREAMLIT FRONTEND
             Streamlit Community Cloud
                         |
                         | HTTPS / REST API
                         v
                  FASTAPI BACKEND
                       Render
                         |
                         v
                  INPUT VALIDATION
                      Pydantic
                         |
                         v
                  FEATURE PROCESSING
                         |
                    +----+----+
                    |         |
                    v         v
              CATBOOST MAE  CATBOOST P90
                 MODEL        MODEL
                    |         |
                    +----+----+
                         |
                         v
                RESIDUAL CALIBRATION
                         |
                         v
                 DELIVERY PROMISE
                         |
                         v
                  JSON API RESPONSE
                         |
                         v
                 STREAMLIT RESULTS
```

### Deployment Architecture

- The FastAPI backend is packaged using Docker and deployed on Render.
- The Streamlit frontend is deployed separately using Streamlit Community Cloud.
- Streamlit sends HTTP requests to the publicly accessible FastAPI backend.
- The backend loads the packaged CatBoost models and returns predictions.
- GitHub Actions automates API testing and triggers backend deployment after successful tests.

## 7. API Endpoints

The FastAPI backend exposes the following endpoints.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Check backend health |
| POST | `/predict` | Generate a single delivery prediction |
| POST | `/predict/batch` | Generate multiple delivery predictions |

### Health Check

```http
GET /health
```

### Single Prediction

```http
POST /predict
Content-Type: application/json
```

Accepts order and shipping features and returns the delivery prediction.

### Batch Prediction

```http
POST /predict/batch
Content-Type: application/json
```

Accepts multiple prediction records and returns their corresponding predictions.

For the exact request and response schemas, visit the [interactive Swagger documentation](https://delivery-promise-optimization.onrender.com/docs).

### Example Prediction Output

```json
{
  "mae_estimate_days": 14.7687,
  "raw_p90_days": 25.0012,
  "calibrated_p90_days": 26.2849,
  "promised_delivery_days": 27
}
```

## 8. Application Interface

The Streamlit application provides an interactive interface for entering delivery-related information.

Users can provide:

- Seller ID
- Total items
- Unique products
- Unique categories
- Total product weight
- Maximum product weight
- Product dimensions
- Shipping distance
- Purchase hour
- Purchase month
- Purchase weekday

The application communicates with the FastAPI backend and displays:

- MAE-based delivery estimate
- Raw P90 estimate
- Calibrated P90 estimate
- Final customer-facing delivery promise

## 9. Automated Testing and CI/CD

The project uses **GitHub Actions** to automate API testing and backend deployment.

### Continuous Integration (CI)

The API testing workflow runs when code is pushed to the `main` branch or when a pull request targets `main`.

The workflow:

1. Checks out the repository.
2. Sets up Python 3.10.
3. Installs development dependencies.
4. Runs automated tests using Pytest.

### Automated API Tests

The current test suite covers five API scenarios:

| Test | Expected Behaviour |
|---|---|
| Health endpoint | Returns HTTP 200 |
| Valid prediction | Returns a valid prediction |
| Invalid prediction input | Returns HTTP 422 |
| Batch prediction | Processes multiple records |
| Empty batch input | Rejects the request |

### Continuous Deployment (CD)

The deployment workflow is triggered after the API Tests workflow completes successfully.

The deployment process:

1. Checks whether the CI workflow succeeded.
2. Triggers a Render deployment using a secure GitHub Actions secret.
3. Waits for the deployment to start.
4. Checks the backend health endpoint.
5. Reports success if the health check passes within the configured retry period.

This creates a basic automated CI/CD pipeline in which successful tests are a prerequisite for deployment.

### Workflow

```text
          CODE PUSH / PULL REQUEST
                     |
                     v
              GITHUB ACTIONS
                     |
                     v
             INSTALL DEPENDENCIES
                     |
                     v
                RUN PYTEST
                     |
               +-----+-----+
               |           |
             PASS         FAIL
               |           |
               v           v
          TRIGGER CD     STOP
               |
               v
        RENDER DEPLOY HOOK
               |
               v
        BACKEND DEPLOYMENT
               |
               v
          HEALTH CHECK
               |
               v
         DEPLOYMENT RESULT
```

## 10. Project Structure

```text
delivery-promise-optimization/
│
├── .github/
│   └── workflows/
│       ├── tests.yml
│       └── deploy.yml
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   └── ...
│
├── models/
│   ├── delivery_mae_model.cbm
│   ├── delivery_p90_model.cbm
│   └── delivery_model_metadata.joblib
│
├── data/
│   └── raw/
│       └── olist_sellers_dataset.csv
│
├── tests/
│   ├── test_health.py
│   ├── test_predict.py
│   └── test_batch.py
│
├── Dockerfile
├── Dockerfile.streamlit
├── .dockerignore
├── .gitignore
├── compose.yaml
│
├── requirements.txt
├── requirements-api.txt
├── requirements-streamlit.txt
├── requirements-full.txt
├── requirements-dev.txt
│
├── streamlit_app.py
└── README.md
```

## 11. Run Locally

### Prerequisites

- Python 3.10+
- Git
- Docker Desktop (for containerized execution)

### Clone the Repository

```bash
git clone https://github.com/Durvesh211/Delivery-Optimization.git

cd Delivery-Optimization
```

### Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1
```

### Install Dependencies

For the backend:

```bash
pip install -r requirements-api.txt
```

For the frontend:

```bash
pip install -r requirements-streamlit.txt
```

For development and testing:

```bash
pip install -r requirements-dev.txt
```

### Start FastAPI

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Backend documentation:

`http://127.0.0.1:8000/docs`

### Start Streamlit

In another terminal:

```powershell
$env:API_URL="http://127.0.0.1:8000"

streamlit run streamlit_app.py
```

Frontend:

`http://localhost:8501`

### Run Automated Tests

```bash
python -m pytest -v
```

## 12. Docker Deployment

The backend has a dedicated Dockerfile that packages:

- Python runtime
- Backend dependencies
- FastAPI application
- Trained CatBoost models

### Build the Backend Image

```bash
docker build -t delivery-promise-api -f Dockerfile .
```

### Run the Backend Container

```bash
docker run -d -p 10000:10000 --name delivery-api delivery-promise-api
```

### Check Running Containers

```bash
docker ps
```

### View Container Logs

```bash
docker logs delivery-api
```

Docker Compose is also configured to run the frontend and backend together locally. Ensure the service ports and API URL in `compose.yaml` match the current Dockerfile configuration before using it.

## 13. Cloud Deployment

### Backend – Render

The FastAPI backend is deployed using its Dockerfile.

| Configuration | Value |
|---|---|
| Platform | Render |
| Runtime | Docker |
| Source | GitHub |
| Branch | `main` |
| Health Check | `/health` |
| Application Port | `10000` |

### Frontend – Streamlit Community Cloud

The Streamlit frontend is deployed directly from GitHub.

| Configuration | Value |
|---|---|
| Platform | Streamlit Community Cloud |
| Repository | `Durvesh211/Delivery-Optimization` |
| Branch | `main` |
| Main Application File | `streamlit_app.py` |

### Frontend-to-Backend Communication

The frontend uses the backend's public URL through the `API_URL` environment variable.

```python
import os

API_URL = os.getenv(
    "API_URL",
    "https://delivery-promise-optimization.onrender.com"
)
```

The frontend sends HTTP requests to the backend's individual endpoints, such as `/predict` and `/predict/batch`.

## 14. Engineering Practices

The project incorporates the following machine learning and software engineering practices:

- Chronological train-validation-test splitting.
- Data leakage checks.
- Feature engineering.
- Separate regression and quantile models.
- Residual-based prediction calibration.
- MLflow experiment tracking.
- SHAP-based model explainability.
- Model artifact packaging.
- FastAPI request validation with Pydantic.
- Model loading through the application lifespan.
- Separate frontend and backend services.
- Docker containerization.
- Automated API testing using Pytest.
- GitHub Actions CI workflow.
- Automated Render deployment after successful CI.
- Backend health checks.

## 15. Future Improvements

Potential next steps include:

- Increasing automated test coverage.
- Adding code formatting and linting with Ruff.
- Adding dependency vulnerability and security scanning.
- Automating Docker image builds and validation.
- Implementing structured application logging.
- Adding production monitoring and alerting.
- Implementing API authentication and rate limiting.
- Monitoring model drift and prediction latency.
- Optimizing delivery promise coverage while reducing unnecessary buffer days.
- Exploring Kubernetes-based orchestration.
- Improving deployment verification and rollback capabilities.

## 16. Key Learnings

This project demonstrates an end-to-end ML application workflow, extending beyond model training into practical software engineering and deployment.

It brings together:

1. Data preprocessing and feature engineering.
2. Regression and quantile-based machine learning.
3. Prediction calibration and evaluation.
4. Experiment tracking and explainability.
5. REST API development.
6. Interactive frontend development.
7. Docker-based containerization.
8. Cloud deployment and frontend-backend integration.
9. Automated API testing.
10. CI/CD automation using GitHub Actions.

## 17. Author

**Durvesh Hedau**

GitHub: [@Durvesh211](https://github.com/Durvesh211)

---
