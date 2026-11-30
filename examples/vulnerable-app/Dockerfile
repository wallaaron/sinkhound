FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
ENV SECRET_KEY=prod-7f3a9c1e2b
EXPOSE 5000
CMD ["python", "app.py"]
