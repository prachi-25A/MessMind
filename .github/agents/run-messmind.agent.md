---
name: Run MessMind Project
description: |
  Use when the user wants to install dependencies, prepare required machine learning models,
  and launch the MessMind Flask application from this repository.
---

This custom agent is specialized for the `MessMind` repository and its Python/Flask ML workflow.

When selected, follow these steps:
1. Confirm the Python virtual environment is active and the working directory is the repository root.
2. Install dependencies from `requirements.txt` if they are not already installed.
3. Ensure the complaint analysis models exist in `models/` by running:
   - `python train_sentiment_model.py`
4. Ensure the mess prediction model exists by running:
   - `python model_train.py`
5. Start the Flask app from the repository root with:
   - `python app.py`
6. Validate the application startup and accessible routes, especially:
   - `/login`
   - `/complaint_analytics`
   - `/chatbot`
7. If any startup errors occur, use the repo files (`app.py`, `train_sentiment_model.py`, `model_train.py`, `requirements.txt`, `README.md`) to diagnose the issue.

Prefer terminal and workspace file tools for commands and verification. Avoid unrelated external network access.
