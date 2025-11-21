FROM python:3.12-slim

WORKDIR /app
COPY . /app

# Instalar dependências Python
RUN pip install -r requirements.txt

# Comando por omissão: arrancar o servidor na segunda container
CMD ["python", "server.py"]

