FROM python:3.13-slim

WORKDIR /opt

COPY requirements.txt srt.py ./

RUN pip install --no-cache-dir --upgrade -r requirements.txt

CMD ["fastapi", "run", "srt.py", "--port", "8000"]
