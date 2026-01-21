FROM python:3.11.5

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
ENV POETRY_VIRTUALENVS_CREATE=false

RUN apt-get update && \
    apt-get install -y libpq-dev postgresql-client dos2unix

WORKDIR /usr/src/app

COPY pyproject.toml poetry.lock /usr/src/app/

RUN pip install poetry

COPY . /usr/src/app

RUN poetry install

# Copy the .env file and set the environment variables
COPY ./.env /usr/src/app/.env

# Set Django settings module
ENV DJANGO_SETTINGS_MODULE=config.settings

# Install django-extensions
RUN pip install django-extensions

# Copy entrypoint.sh and make it executable
COPY entrypoint.sh /usr/src/app/entrypoint.sh
RUN dos2unix /usr/src/app/entrypoint.sh
RUN chmod +x /usr/src/app/entrypoint.sh

# Set entrypoint
ENTRYPOINT ["/usr/src/app/entrypoint.sh"]
