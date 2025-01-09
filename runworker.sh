#!/bin/bash

# Start Celery worker in the background
celery -A celery_tasks.celery_app worker --loglevel=INFO &
WORKER_PID=$!

# Wait for Celery worker to initialize
sleep 5

# Start Celery Flower in the background
celery -A celery_tasks.celery_app flower &
FLOWER_PID=$!

# Wait for Flower to initialize
sleep 5

# Start FastAPI application
uvicorn app:app --reload &
UVICORN_PID=$!

# Trap SIGINT (Ctrl+C) to stop all background processes
trap "echo 'Stopping...'; kill $WORKER_PID $FLOWER_PID $UVICORN_PID; exit 0" SIGINT

# Wait indefinitely to keep the script running
wait
