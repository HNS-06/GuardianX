FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p guardianx_data/devices guardianx_data/evidence guardianx_data/logs

EXPOSE 8443 8444

ENTRYPOINT ["python", "-m", "guardianx.main"]