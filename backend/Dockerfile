FROM python:3.12-slim-bookworm AS build
RUN apt-get update && apt-get install -y --no-install-recommends g++ make cmake autoconf automake libtool libcurl4-openssl-dev && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir --target /opt/pkgs awslambdaric
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir --target /opt/pkgs -r /tmp/requirements.txt

FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-eng tesseract-ocr-hin libcurl4 && rm -rf /var/lib/apt/lists/*
ENV PYTHONPATH=/opt/pkgs:/var/task OMP_THREAD_LIMIT=1
COPY --from=build /opt/pkgs /opt/pkgs
COPY src/ /var/task/
WORKDIR /var/task
ENTRYPOINT ["python", "-m", "awslambdaric"]
CMD ["ek_naam.handler.lambda_handler"]
