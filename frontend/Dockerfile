FROM condaforge/mambaforge:latest

WORKDIR /

COPY environment.yml /environment.yml
RUN mamba env create -f /environment.yml

# Make RUN commands use the new environment:
SHELL ["conda", "run", "-n", "paper-review-frontend", "/bin/bash", "-c"]

WORKDIR /app
COPY ./app /app

EXPOSE 8501

CMD ["conda", "run", "--no-capture-output", "-n", "paper-review-frontend", "streamlit", "run", "Home.py", "--server.port=8501", "--server.address=0.0.0.0"]
