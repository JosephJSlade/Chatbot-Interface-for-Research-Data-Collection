# set image
FROM python:3.7

# listen to port 5000
EXPOSE 5000/tcp

# set working dir
WORKDIR /app

# copy requirements.txt to wokring dir
COPY requirements.txt .

RUN pip install --upgrade pip

# install requirements.txt
RUN pip install -r requirements.txt

# copy src dir to working dir
COPY app.py .
COPY static/ ./static
COPY templates/ ./templates

# Command to run the application
CMD ["python", "app.py"]