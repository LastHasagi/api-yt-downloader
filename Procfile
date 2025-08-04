web: gunicorn --config config/gunicorn.conf.py "app:create_app()"

worker: python scripts/worker.py

flower: python scripts/flower.py