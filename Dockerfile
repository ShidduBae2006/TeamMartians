# 1. Use a Python-optimized base image for faster deployment
FROM python:3.11-slim

# 2. Prevent Python from generating .pyc files and enable unbuffered logging
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# 3. Set the working directory
WORKDIR /app

# 4. Install system dependencies (including curl for healthchecks)
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 5. Copy and install Python libraries
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copy all project code
COPY . .

# 7. Expose ports (8000 for FastAPI, 8501 for Streamlit)
EXPOSE 8000
EXPOSE 8501

# 8. Create the combined startup script
# This ensures the backend starts first, seeds the data, then starts the UI
RUN echo '#!/bin/bash\n\
uvicorn main:app --host 0.0.0.0 --port 8000 & \n\
echo "Waiting for backend..."\n\
sleep 5\n\
python seed_project.py\n\
echo "Seeding complete. Starting UI..."\n\
streamlit run app.py --server.port 8501 --server.address 0.0.0.0' > start.sh

RUN chmod +x start.sh

# 9. Final Command
CMD ["./start.sh"]