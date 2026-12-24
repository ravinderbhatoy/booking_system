# 1. Which base image to use
FROM python:3.14-slim

# 2. Set the working directory inside the container
# everything is being done inside this directory
WORKDIR /app

# 3. Install uv
RUN pip install --no-cache-dir uv

# 4. While building image docker uses something called 'build context'
# we want these files to exist in our image
# bcz these files contain information regarding the project (dependencies)
# it's similar to package.json (that will help install node_modules)
# - pyproject.toml contains project metadata and dependency declarations.
# - uv.lock contains the exact resolved dependency versions.
COPY pyproject.toml uv.lock ./

# Install dependencies only
# uv sync may update lock file --frozen prevents that
# --no-install-project (only install dependencies not the project(files))
RUN uv sync --frozen --no-install-project

# 5. Copy all files (exclude mentioned in dockerignore)
COPY . .

# 6. Expose Django's port
EXPOSE 8000

# 7. Start Django
CMD ["uv", "run", "python", "manage.py", "runserver", "0.0.0.0:8000"]
