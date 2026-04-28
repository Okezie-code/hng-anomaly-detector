FROM python:3.11-slim

WORKDIR /app

COPY . .

RUN apt-get update && apt-get install -y iptables
RUN pip install --no-cache-dir psutil pyyaml flask requests

CMD ["python", "-u", "main.py"]
