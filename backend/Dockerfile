FROM condaforge/mambaforge:latest

WORKDIR /

COPY environment.yml /environment.yml
RUN mamba env create -f /environment.yml

# Make RUN commands use the new environment:
SHELL ["conda", "run", "-n", "paper-review-backend", "/bin/bash", "-c"]

# Download NLTK data if necessary (punkt is commonly used for tokenization)
RUN python -c "import nltk; nltk.download('punkt'); nltk.download('punkt_tab')"

WORKDIR /app
COPY ./app /app

EXPOSE 8000

CMD ["conda", "run", "--no-capture-output", "-n", "paper-review-backend", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
