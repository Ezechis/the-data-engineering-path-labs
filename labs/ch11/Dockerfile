# The box for the program that fetches a day of rates.
FROM python:3.13.18-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ src/
RUN useradd --uid 1000 app && chown app /app
USER app
ENTRYPOINT ["python", "src/cbn_day.py"]
